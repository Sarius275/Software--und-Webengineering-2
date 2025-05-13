import os
import requests
from dotenv import load_dotenv
from typing import Optional, Dict, List
from loguru import logger

from app.models.movie.requests import MovieCreateRequestModel
from app.utils.enums import SearchType

# Load environment variables
load_dotenv()
LANGUAGE = os.getenv("TMDB_LANGUAGE")
REGION = os.getenv("TMDB_REGION")


def default_request(url: str, params: Dict[str, str]) -> Optional[Dict]:
    """
    Default request method for TMDB API with timeout and exception handling.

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
    """
    Interface to interact with the TMDB API v3.
    Provides methods to search, fetch by ID, and retrieve popular movies.
    Handles mapping of genre IDs to names and supports pagination.
    """

    def __init__(self):
        self.api_key: str = os.getenv("TMDB_API_KEY")
        self.base_url: str = "https://api.themoviedb.org/3"

        if not self.api_key:
            logger.error("TMDB_API_KEY is not set in the environment variables.")
            raise ValueError("TMDB_API_KEY is required to initialize TMDBInterface.")

        # Load genre mapping once
        self.genre_map: Dict[int, str] = self._load_genre_mapping()
        logger.info("TMDBInterface (v3) initialized with genre mapping")

    def _load_genre_mapping(self) -> Dict[int, str]:
        """
        Loads the movie genre mapping from TMDB and returns a dict {genre_id: genre_name}.
        """
        url = f"{self.base_url}/genre/movie/list"
        params = {"api_key": self.api_key, "language": LANGUAGE}
        response = default_request(url, params)
        if not response or "genres" not in response:
            logger.warning("Failed to load genre mapping; proceeding with empty map")
            return {}
        mapping = {g.get("id"): g.get("name") for g in response.get("genres", [])}
        logger.info(f"Loaded {len(mapping)} genres from TMDB")
        return mapping

    def _fetch_movies(
        self, endpoint: str, params: Dict[str, str], pages: int = 1
    ) -> List[MovieCreateRequestModel]:
        """
        Fetches a list of movies from the TMDB API based on the specified endpoint and parameters.
        Supports fetching multiple pages.

        Args:
            endpoint (str): API endpoint (e.g., "movie/popular").
            params (Dict[str, str]): Query parameters.
            pages (int): Number of pages to fetch (default 1).

        Returns:
            List[MovieCreateRequestModel]: Aggregated list of movies.
        """
        all_movies: List[MovieCreateRequestModel] = []
        for page in range(1, pages + 1):
            url = f"{self.base_url}/{endpoint}"
            params.update(
                {"api_key": self.api_key, "language": LANGUAGE, "page": str(page)}
            )
            logger.info(f"Fetching {endpoint}, page {page}")
            response = default_request(url, params)

            if not response or "results" not in response:
                logger.warning(f"No results on page {page} for endpoint: {endpoint}")
                break

            for movie in response["results"]:
                try:
                    # Map genre IDs to names
                    genre_ids = movie.get("genre_ids", [])
                    genres = [self.genre_map.get(gid, "Unknown") for gid in genre_ids]

                    all_movies.append(
                        MovieCreateRequestModel(
                            movie_id=movie.get("id"),
                            title=movie.get("title"),
                            description=movie.get(
                                "overview", "No description available"
                            ),
                            release_date=movie.get("release_date", "0000-00-00"),
                            runtime=movie.get("runtime", 0),
                            poster_path=movie.get("poster_path", ""),
                            genres=genres,
                            vote_average=movie.get("vote_average", 0.0),
                            streaming_availability=self.streaming_availability(
                                movie.get("id")
                            ),
                        )
                    )
                except Exception as exception:
                    logger.error(f"Error processing movie data: {movie}, {exception}")
        logger.info(
            f"Fetched total {len(all_movies)} movies from {endpoint} across {pages} pages"
        )
        return all_movies

    def movie_by_id(self, movie_id: int) -> Optional[MovieCreateRequestModel]:
        """
        Fetches the details of a movie by its ID.
        """
        logger.info(f"Fetching movie details for ID: {movie_id}")
        url = f"{self.base_url}/movie/{movie_id}"
        params = {"api_key": self.api_key, "language": LANGUAGE}
        movie_details = default_request(url, params)

        if not movie_details:
            logger.warning(f"No details found for movie ID: {movie_id}")
            return None

        try:
            genres = [g.get("name") for g in movie_details.get("genres", [])]
            return MovieCreateRequestModel(
                movie_id=movie_details.get("id"),
                title=movie_details.get("title"),
                description=movie_details.get("overview", "No description available"),
                release_date=movie_details.get("release_date", "0000-00-00"),
                runtime=movie_details.get("runtime", 0),
                poster_path=movie_details.get("poster_path", ""),
                genres=genres,
                vote_average=movie_details.get("vote_average", 0.0),
                streaming_availability=self.streaming_availability(movie_id),
            )
        except Exception as exception:
            logger.error(
                f"Error creating MovieCreateRequestModel for ID {movie_id}: {exception}"
            )
            return None

    def search_movies(
        self, search_type: SearchType, value: str, pages: int = 1
    ) -> List[MovieCreateRequestModel]:
        """
        Searches for movies based on a search type (e.g., title or genre) and supports pagination.

        Args:
            search_type (SearchType): Type of search.
            value (str): Search value.
            pages (int): Number of pages to fetch.

        Returns:
            List[MovieCreateRequestModel]
        """
        logger.info(
            f"Searching movies by {search_type.name} with value: {value} across {pages} pages"
        )
        endpoint = (
            "discover/movie" if search_type == SearchType.GENRE else "search/movie"
        )
        params = {str(search_type.value): value}
        return self._fetch_movies(endpoint, params, pages)

    def popular_movies(self, pages: int = 1) -> List[MovieCreateRequestModel]:
        """
        Fetches the most popular movies from TMDB, supporting multiple pages.

        Args:
            pages (int): Number of pages to fetch (default is 1).

        Returns:
            List[MovieCreateRequestModel]: A list of popular movies.
        """
        logger.info(f"Fetching popular movies across {pages} pages")
        return self._fetch_movies("movie/popular", {}, pages)

    def streaming_availability(self, movie_id: int) -> List[dict]:
        """
        Fetches the flatrate streaming providers for a given movie in the configured region.
        Returns a deduplicated list of:
          - provider_id
          - provider_name
          - logo_path
        """
        url = f"{self.base_url}/movie/{movie_id}/watch/providers"
        params = {
            "api_key": self.api_key,
            "language": LANGUAGE,
            "watch_region": REGION,
        }
        data = default_request(url, params)
        if not data or "results" not in data or REGION not in data["results"]:
            logger.warning(f"No providers for movie {movie_id} in region {REGION}")
            return []

        flatrate = data["results"][REGION].get("flatrate", [])
        providers: List[dict] = []
        seen_ids = set()

        for provider in flatrate:
            pid = provider.get("provider_id")
            if pid and pid not in seen_ids:
                seen_ids.add(pid)
                providers.append(
                    {
                        "provider_id": pid,
                        "provider_name": provider.get("provider_name", ""),
                        "logo_path": provider.get("logo_path", ""),
                    }
                )

        logger.info(
            f"Found {len(providers)} streaming providers for movie {movie_id} in {REGION}"
        )
        return providers
