import os
from enum import Enum
import requests
from dotenv import load_dotenv
from typing import Optional, Dict, List
from loguru import logger

from app.models.movie.requests import MovieRequestModel

# Load environment variables from the .env file
load_dotenv()
LANGUAGE = os.getenv("TMDB_LANGUAGE")


class SearchType(Enum):
    TITLE = "query"
    GENRE = "with_genres"


def default_request(url: str, params: Dict[str, str]) -> Optional[Dict]:
    """
    default request method for TMDB API with timeout and exception handling.

    Args:
        url (str): The API endpoint URL.
        params (Dict[str, str]): The query parameters for the API request.

    Returns:
        dict | None: The JSON response from the API, or None if the request fails.
    """
    try:
        logger.info(f"Sending request to {url} with params: {params}")
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        logger.info(f"Request successful: {url}")
        return response.json()
    except requests.Timeout:
        logger.error(f"Request to {url} timed out.")
    except requests.RequestException as exception:
        logger.error(f"API request failed: {url}, {exception}")
    return None


class TMDBInterface:
    def __init__(self):
        self.api_key: str = os.getenv("TMDB_API_KEY")
        self.base_url: str = "https://api.themoviedb.org/3"

        if not self.api_key:
            logger.error("TMDB_API_KEY is not set in the environment variables.")
            raise ValueError("TMDB_API_KEY is required to initialize TMDBInterface.")

        logger.info("TMDBInterface initialized")

    def _fetch_movies(
        self, endpoint: str, params: Dict[str, str]
    ) -> List[MovieRequestModel]:
        """
        fetches a list of movies from the TMDB API based on the specified endpoint and parameters.

        Args:
            endpoint (str): The API endpoint to fetch data from (e.g., "discover/movie").
            params (Dict[str, str]): The query parameters to include in the API request.

        Returns:
            List[MovieRequestModel]: A list of MovieRequestModel objects representing the movies retrieved from the API.
                                     returns an empty list if no results are found or an error occurs.

        notes:
            - The method constructs the full API URL using the base URL and the provided endpoint.
            - It adds the API key and language to the query parameters automatically.
            - if the API response does not contain a "results" key, a warning is logged, and an empty list is returned.
            - Each movie in the response is converted into a MovieRequestModel object.
            - Errors during the processing of individual movies are logged, and the movie is skipped.

        Raises:
            KeyError: If a required key is missing in the movie data.
            Exception: For any other unexpected errors during movie data processing.
        """
        url = f"{self.base_url}/{endpoint}"
        params["api_key"] = self.api_key
        params["language"] = LANGUAGE
        logger.info(f"Fetching movies from endpoint: {endpoint}")
        response = default_request(url, params)

        if not response or "results" not in response:
            logger.warning(f"No results found for endpoint: {endpoint}")
            return []

        movies = []
        for movie in response["results"]:
            try:
                movies.append(
                    MovieRequestModel(
                        movie_id=movie.get("id"),
                        title=movie.get("title"),
                        description=movie.get(
                            "description", "No description available"
                        ),
                        overview=movie.get("overview", "No overview available"),
                        searches=0,
                        release_date=movie.get("release_date", "0000-00-00"),
                        runtime=movie.get("runtime", 0),
                        poster_path=movie.get("poster_path", ""),
                        genres=[genre["name"] for genre in movie.get("genres", [])],
                        vote_average=movie.get("vote_average", 0.0),
                        streaming_availability=self.streaming_availability(
                            movie.get("id")
                        ),
                    )
                )
            except KeyError as error:
                logger.error(f"Missing key in movie data: {error}")
            except Exception as exception:
                logger.error(f"Error processing movie data: {movie}, {exception}")
        logger.info(f"Fetched {len(movies)} movies from endpoint: {endpoint}")
        return movies

    def get_movie_by_id(self, movie_id: int) -> Optional[MovieRequestModel]:
        """
        Fetches the details of a movie by its ID.

        Args:
            movie_id (int): The TMDB ID of the movie.

        Returns:
            MovieRequestModel | None: The movie details as a MovieRequestModel, or None if not found.
        """
        logger.info(f"Fetching movie details for ID: {movie_id}")
        url = f"{self.base_url}/movie/{movie_id}"
        params = {"api_key": self.api_key, "language": LANGUAGE}
        movie_details = default_request(url, params)

        if not movie_details:
            logger.warning(f"No details found for movie ID: {movie_id}")
            return None

        try:
            return MovieRequestModel(
                movie_id=movie_details.get("id"),
                title=movie_details.get("title"),
                description=movie_details.get("overview", "No description available"),
                overview=movie_details.get("overview", "No overview available"),
                searches=0,
                release_date=movie_details.get("release_date", "0000-00-00"),
                runtime=movie_details.get("runtime", 0),
                poster_path=movie_details.get("poster_path", ""),
                genres=[genre["name"] for genre in movie_details.get("genres", [])],
                vote_average=movie_details.get("vote_average", 0.0),
                streaming_availability=self.streaming_availability(movie_id),
            )
        except Exception as exception:
            logger.error(
                f"Error creating MovieRequestModel for ID {movie_id}: {exception}"
            )
            return None

    def search_movies(
        self, search_type: SearchType, value: str
    ) -> List[MovieRequestModel]:
        """
        searches for movies based on a search type (e.g., title or genre).

        Args:
            search_type (SearchType): The type of search (e.g., title or genre).
            value (str): The value to search for.

        Returns:
            list[MovieRequestModel]: A list of movies matching the search criteria.
        """
        logger.info(f"Searching movies by {search_type.name} with value: {value}")
        endpoint = (
            "discover/movie" if search_type == SearchType.GENRE else "search/movie"
        )
        params = {str(search_type.value): value}
        return self._fetch_movies(endpoint, params)

    def streaming_availability(self, movie_id: int) -> list[dict]:
        """
        Fetches the streaming availability for a specific movie by its ID.

        Args:
            movie_id (int): The TMDB ID of the movie.

        Returns:
            list[dict]: A list of streaming providers where the movie is available.
                        Returns an empty list if no providers are found or an error occurs.

        Notes:
            - The method constructs the API URL for fetching watch providers for the given movie ID.
            - If the API response does not contain a "results" key, a warning is logged, and an empty list is returned.
            - The method extracts "flatrate" providers from the response for all available countries.
            - Errors during the processing of the response are logged, and the method returns an empty list.

        Raises:
            KeyError: If a required key is missing in the streaming availability data.
        """
        url: str = f"{self.base_url}/movie/{movie_id}/watch/providers"
        params: Dict[str, str] = {"api_key": self.api_key}
        response = default_request(url, params)

        if not response or "results" not in response:
            logger.warning(f"No streaming availability found for movie ID: {movie_id}")
            return []

        providers = []
        try:
            for country_data in response["results"].values():
                if "flatrate" in country_data:
                    providers.extend(country_data["flatrate"])
        except KeyError as error:
            logger.error(f"Missing key in streaming availability data: {error}")
        return providers
