import os
import requests
from dotenv import load_dotenv
from typing import Optional, Dict, List
from loguru import logger

# Load environment variables from the .env file
load_dotenv()
LANGUAGE = os.getenv("TMDB_LANGUAGE")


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
            logger.success(f"API request successful: {response.json()}")
            return response.json()
        except requests.RequestException as e:
            logger.error(f"API request failed: {url}, {e}")
            return None

    def search_movie(self, query: str) -> Optional[Dict]:
        """
        Searches for a movie using a given query string.

        Args:
            query (str): The search query to look up movies.

        Returns:
            dict | None: The JSON response containing search results,
                         or None if the request fails.
        """
        url: str = f"{self.base_url}/search/movie"
        params: Dict[str, str] = {
            "api_key": self.api_key,
            "query": query,
            "language": LANGUAGE,
        }
        return self.default_request(url, params)

    def movie_details(self, movie_id: int) -> Optional[Dict]:
        """
        Fetches detailed information about a movie by its TMDb movie ID.

        Args:
            movie_id (int): The TMDb ID of the movie.

        Returns:
            dict | None: The JSON response with movie details,
                         or None if the request fails.
        """
        url: str = f"{self.base_url}/movie/{movie_id}"
        params: Dict[str, str] = {"api_key": self.api_key, "language": LANGUAGE}
        return self.default_request(url, params)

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

    def movie_cover(self, movie_id: int) -> Optional[str]:
        """
        Returns the URL of the movie poster.

        Args:
            movie_id (int): The TMDb ID of the movie.

        Returns:
            str | None: The full URL to the movie poster,
                        or None if not available.
        """
        movie_details: Optional[Dict] = self.movie_details(movie_id)
        if movie_details:
            poster_path: str = movie_details.get("poster_path", "")
            return f"https://image.tmdb.org/t/p/w500{poster_path}"
        return None

    def movie_genre(self, movie_id: int) -> Optional[List[str]]:
        """
        Returns a list of genre names for a movie.

        Args:
            movie_id (int): The TMDb ID of the movie.

        Returns:
            list[str] | None: A list of genre names, or None if not found.
        """
        movie_details: Optional[Dict] = self.movie_details(movie_id)
        if movie_details:
            return [genre["name"] for genre in movie_details.get("genres", [])]
        return []
