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
    TITLE = "query"
    GENRE = "with_genres"


def default_request(url: str, params: Dict[str, str]) -> Optional[Dict]:
    """
    Default request method for TMDB API with timeout and error handling.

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
    except requests.RequestException as e:
        logger.error(f"API request failed: {url}, {e}")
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
            except KeyError as e:
                logger.error(f"Missing key in movie data: {e}")
            except Exception as e:
                logger.error(f"Error processing movie data: {movie}, {e}")
        logger.info(f"Fetched {len(movies)} movies from endpoint: {endpoint}")
        return movies

    def streaming_availability(self, movie_id: int) -> list[dict]:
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
        except KeyError as e:
            logger.error(f"Missing key in streaming availability data: {e}")
        return providers
