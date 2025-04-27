import os

from app.services.tmdb_service import TMDBInterface

tmdb = TMDBInterface


class MovieRecommendationService:
    def __init__(self):
        self.api_key = os.getenv("TMDB_API_KEY")
        self.base_url = "https://api.themoviedb.org/3"
        self.language = os.getenv("TMDB_LANGUAGE")

    def recommendations(self, user=None) -> list[dict] | dict | None:
        """
        Fetches movie recommendations based on the user's watch history.
        If no user is provided, fetches popular movies.

        Args:
            user (User): The user object (optional).

        Returns:
            list: A list of recommended movies.
        """
        if user and getattr(user, "genre_preferences", None):
            return self._by_genres(user.genre_preferences)
        return self._popular()

    def _by_genres(self, genre_ids) -> dict | None:
        """
        Fetches movies based on genre preferences.
        Args:
            genre_ids (list): List of genre IDs.

        Returns:
            list: A list of movies matching the genre preferences.
        """
        params = {
            "api_key": self.api_key,
            "language": self.language,
            "with_genres": ",".join(map(str, genre_ids)),
            "sort_by": "popularity.desc",
            "page": 1,
        }
        url = f"{self.base_url}/discover/movie"
        return tmdb.default_request(url=url, params=params)

    def _popular(self) -> list[dict] | None:
        """
        Fetches popular movies from TMDB.
        Args:


        Returns:
            list: A list of popular movies.
        """
        params = {"api_key": self.api_key, "language": self.language, "page": 1}
        url = f"{self.base_url}/movie/popular"
        return tmdb.default_request(url=url, params=params)
