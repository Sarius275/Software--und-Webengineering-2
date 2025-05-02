import os
import requests
from dotenv import load_dotenv
from typing import Optional, Dict, List
from loguru import logger
from enum import Enum

from app.models.movie.requests import MovieRequestModel

# Load environment variables from the .env file
load_dotenv()
LANGUAGE = os.getenv("TMDB_LANGUAGE")


class SearchType(Enum):
    """
    Enum to define the search types for TMDB API.
    """

    TITLE = "query"
    GENRE = "with_genres"


def default_request(url: str, params: Dict[str, str]) -> Optional[Dict]:
    """
    default request method for TMDB API.

    Args:
        url (str): The API endpoint URL.
        params (Dict[str, str]): The query parameters for the API request.

    Returns:
        dict | None: The JSON response from the API, or None if the request fails.
    """
    response = requests.get(url, params=params)
    logger.info(f"Request to {url} with params: {params}")
    try:
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        logger.error(f"API request failed: {url}, {e}")
        return None


class TMDBInterface:
    """
    Interface to interact with the TMDB API.
    """

    def __init__(self):
        """
        Initializes the TMDBInterface with the API key and base URL.
        """
        self.api_key: str = os.getenv("TMDB_API_KEY")
        self.base_url: str = "https://api.themoviedb.org/3"

    def _fetch_movies(
        self, endpoint: str, params: Dict[str, str]
    ) -> List[MovieRequestModel]:
        """
        fetches movies from a given endpoint and converts them to MovieRequestModel.

        Args:
            endpoint (str): The API endpoint to fetch data from.
            params (Dict[str, str]): The query parameters for the API request.

        Returns:
            list[MovieRequestModel]: A list of movies as MovieRequestModel.
        """
        url = f"{self.base_url}/{endpoint}"
        params["api_key"] = self.api_key
        params["language"] = LANGUAGE
        response = default_request(url, params)

        if not response or "results" not in response:
            return []

        movies = []
        for movie in response["results"]:
            movies.append(
                MovieRequestModel(
                    movie_id=movie.get("id"),
                    title=movie.get("title"),
                    description=movie.get("description"),
                    overview=movie.get("overview"),
                    searches=0,
                    release_date=movie.get("release_date"),
                    runtime=movie.get("runtime"),
                    poster_path=movie.get("poster_path"),
                    genres=[genre["name"] for genre in movie.get("genres", [])],
                    vote_average=movie.get("vote_average"),
                    streaming_availability=self.streaming_availability(movie.get("id")),
                )
            )
        return movies

    def get_movie_by_id(self, movie_id: int) -> Optional[MovieRequestModel]:
        """
        Fetches the details of a movie by its ID.

        Args:
            movie_id (int): The TMDB ID of the movie.

        Returns:
            MovieRequestModel | None: The movie details as a MovieRequestModel, or None if not found.
        """
        url = f"{self.base_url}/movie/{movie_id}"
        params = {"api_key": self.api_key, "language": LANGUAGE}
        movie_details = default_request(url, params)

        if not movie_details:
            return None

        return MovieRequestModel(
            movie_id=movie_details.get("id"),
            title=movie_details.get("title"),
            description=movie_details.get("overview"),
            overview=movie_details.get("overview"),
            searches=0,
            release_date=movie_details.get("release_date"),
            runtime=movie_details.get("runtime"),
            poster_path=movie_details.get("poster_path"),
            genres=[genre["name"] for genre in movie_details.get("genres", [])],
            vote_average=movie_details.get("vote_average"),
            streaming_availability=self.streaming_availability(movie_id),
        )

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
        endpoint = (
            "discover/movie" if search_type == SearchType.GENRE else "search/movie"
        )
        params = {"search_type.value": value} if search_type and value else {}
        return self._fetch_movies(endpoint, params)

    def get_popular_movies(self, page: int = 1) -> List[MovieRequestModel]:
        """
        Fetches the most popular movies from TMDB.

        Args:
            page (int): The page number for pagination (default is 1).

        Returns:
            list[MovieRequestModel]: A list of popular movies as MovieRequestModel.
        """
        params = {"page": str(page)}
        return self._fetch_movies("movie/popular", params)

    def streaming_availability(self, movie_id: int) -> list[dict]:
        """
        Retrieves streaming availability information for a movie.

        Args:
            movie_id (int): The TMDB ID of the movie.

        Returns:
            list[dict]: A list of streaming providers or an empty list if no data is available.
        """
        url: str = f"{self.base_url}/movie/{movie_id}/watch/providers"
        params: Dict[str, str] = {"api_key": self.api_key}
        response = default_request(url, params)

        if not response or "results" not in response:
            return []

        providers = []
        for country_data in response["results"].values():
            if "flatrate" in country_data:
                providers.extend(country_data["flatrate"])

        return providers
