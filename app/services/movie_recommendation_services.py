import os
import time
import requests

from app.services.tmdb_service import TMDBInterface

tmdb = TMDBInterface


class MovieRecommendationService:
    def __init__(self):
        self.api_key = os.getenv("TMDB_API_KEY")
        self.base_url = "https://api.themoviedb.org/3"
        self.language = os.getenv("TMDB_LANGUAGE")

    def recommendations(self, user=None, limit=20):
        """
        Fetches movie recommendations based on the user's watch history.
        If no user is provided, fetches popular movies.

        Args:
            user (User): The user object (optional).

        Returns:
            list: A list of recommended movies.
        """
        if user and getattr(user, "genre_preferences", None):
            return self._by_genres(user.genre_preferences, limit)
        return self._popular(limit)

    def _by_genres(self, genre_ids, limit):
        params = {
            "api_key": self.api_key,
            "language": self.language,
            "with_genres": ",".join(map(str, genre_ids)),
            "sort_by": "popularity.desc",
            "page": 1,
        }
        url = f"{self.base_url}/discover/movie"
        response = requests.get(url, params=params)
        if response.status_code == 200:
            return response.json().get("results", [])[:limit]
        return []

    def _popular(self, limit):
        now = time.time()
        params = {"api_key": self.api_key, "language": self.language, "page": 1}
        url = f"{self.base_url}/movie/popular"
        response = requests.get(url, params=params)
        if response.status_code == 200:
            results = response.json().get("results", [])[:limit]
            self._popular_cache = {"data": results, "timestamp": now}
            return results
        return []
