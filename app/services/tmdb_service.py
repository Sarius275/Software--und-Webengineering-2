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


class TMDBInterface:
    """
    Interface to interact with The Movie Database (TMDb) API.
    Provides methods to search for movies, fetch details, get streaming availability,
    movie cover URLs, and genres.
    """

    def __init__(self):
        """
        Initializes the TMDBInterface by retrieving the API key
        from environment variables and setting the base URL.
        """
        self.api_key: str = os.getenv("TMDB_API_KEY")
        self.base_url: str = "https://api.themoviedb.org/3"

    def default_request(self, url: str, params: Dict[str, str]) -> Optional[Dict]:
        """
        Default request method for TMDB API.
        """
        response = requests.get(url, params=params)
        logger.info(f"Request to {url} with params: {params}")
        try:
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"API request failed: {url}, {e}")
            return None

    def get_movie_by_id(self, movie_id: int) -> Optional[MovieRequestModel]:
        """
        Fetches a movie by its ID and converts it to a MovieRequestModel.

        Args:
            movie_id (int): The TMDb ID of the movie.

        Returns:
            MovieRequestModel | None: The movie as a MovieRequestModel, or None if not found.
        """
        url: str = f"{self.base_url}/movie/{movie_id}"
        params: Dict[str, str] = {"api_key": self.api_key, "language": LANGUAGE}
        movie_details = self.default_request(url, params)

        if not movie_details:
            return None

        return MovieRequestModel(
            movie_id=movie_details.get("id"),
            title=movie_details.get("title"),
            description=movie_details.get("description"),
            release_date=movie_details.get("release_date"),
            poster_path=movie_details.get("poster_path"),
            genres=[genre["name"] for genre in movie_details.get("genres", [])],
            vote_average=movie_details.get("vote_average"),
            streaming_availability=self.streaming_availability(movie_id),
        )

    def search_movies(
        self, search_type: SearchType, value: str
    ) -> List[MovieRequestModel]:
        """
        Searches for movies based on a search type (e.g., TITLE, GENRE) and returns a list of MovieRequestModel.

        Args:
            search_type (SearchType): The type of search (e.g., TITLE, GENRE).
            value (str): The value to search for (e.g., title name or genre ID).

        Returns:
            list[MovieRequestModel]: A list of movies as MovieRequestModel.
        """
        url: str = (
            f"{self.base_url}/discover/movie"
            if search_type == SearchType.GENRE
            else f"{self.base_url}/search/movie"
        )
        params: Dict[str, str] = {
            "api_key": self.api_key,
            "language": LANGUAGE,
            search_type.value: value,
        }
        response = self.default_request(url, params)

        if not response or "results" not in response:
            return []

        movies = []
        for movie in response["results"]:
            movies.append(
                MovieRequestModel(
                    movie_id=movie.get("id"),
                    title=movie.get("title"),
                    description=movie.get("description"),
                    release_date=movie.get("release_date"),
                    poster_path=movie.get("poster_path"),
                    genres=[genre["name"] for genre in movie.get("genres", [])],
                    vote_average=movie.get("vote_average"),
                    streaming_availability=self.streaming_availability(movie.get("id")),
                )
            )
        return movies

    def streaming_availability(self, movie_id: int) -> Optional[Dict]:
        """
        Retrieves streaming availability information for a movie.

        Args:
            movie_id (int): The TMDb ID of the movie.

        Returns:
            dict | None: The JSON response with streaming provider info,
                         or None if the request fails.
        """
        url: str = f"{self.base_url}/movie/{movie_id}/watch/providers"
        params: Dict[str, str] = {"api_key": self.api_key}
        return self.default_request(url, params)
