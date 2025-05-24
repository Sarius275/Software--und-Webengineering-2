from typing import Optional, List
from loguru import logger

# Import for type hints only
from app.repositories import movie_repo, movie_rating_repo
from app.models.movie.responses import MovieRecommendationResponseModel
from app.models import User


class MovieRecommendationService:
    """Service for generating movie recommendations"""

    _instance = None

    def __new__(cls, movie_repository=None, rating_repository=None):
        """
        Singleton pattern implementation for MovieRecommendationService

        Args:
            movie_repository: Optional repository for testing
            rating_repository: Optional repository for testing
        """
        if (
            cls._instance is None
            or movie_repository is not None
            or rating_repository is not None
        ):
            instance = super(MovieRecommendationService, cls).__new__(cls)
            instance._initialize(movie_repository, rating_repository)

            # Only set as singleton if not for testing
            if movie_repository is None and rating_repository is None:
                cls._instance = instance
            return instance
        return cls._instance

    def _initialize(self, movie_repository=None, rating_repository=None):
        """
        Initializes the recommendation service

        Args:
            movie_repository: Optional repository for testing
            rating_repository: Optional repository for testing
        """
        try:
            self.movie_repository = (
                movie_repository if movie_repository is not None else movie_repo()
            )
            self.movie_rating_repository = (
                rating_repository
                if rating_repository is not None
                else movie_rating_repo()
            )
            logger.info("MovieRecommendationService initialized successfully.")
        except Exception as exception:
            logger.error(
                f"Failed to initialize MovieRecommendationService: {exception}"
            )
            raise

    def recommendations(
        self, user: Optional[User] = None
    ) -> list[MovieRecommendationResponseModel] | None:
        """
        Fetches movie recommendations based on the user's preferences and ratings.
        If no user is provided, fetch popular movies.

        Args:
            user (User): The user object (optional).

        Returns:
            list[MovieRecommendationResponseModel]: A list of recommended movies.
        """
        try:
            # If we have a user with ratings, use those to personalize recommendations
            if user and self.movie_rating_repository:
                logger.info(
                    f"Fetching personalized recommendations for user: {user.user_id}"
                )
                user_ratings = self.movie_rating_repository.user_ratings(user.user_id)

                if user_ratings:
                    logger.info(
                        f"Found {len(user_ratings)} ratings for user {user.user_id}"
                    )
                    return self._personalized_recommendations(user, user_ratings)

            # Use genre preferences if available
            if user and hasattr(user, "genre_preferences") and user.genre_preferences:
                logger.info(
                    f"Fetching recommendations for user with genre preferences: {user.genre_preferences}"
                )
                return self._by_genres(user.genre_preferences)

            # Default to popular movies
            logger.info("Fetching popular movie recommendations.")
            return self._popular_movies()
        except Exception as exception:
            logger.error(f"Error while fetching recommendations: {exception}")
            return None

    def _personalized_recommendations(
        self, user: "User", user_ratings: List
    ) -> list[MovieRecommendationResponseModel] | None:
        """
        Creates personalized recommendations based on user's past ratings

        Args:
            user (User): The user to get recommendations for
            user_ratings (List): The user's past ratings

        Returns:
            list[MovieRecommendationResponseModel]: Personalized movie recommendations
        """
        try:
            logger.info(
                f"Generating personalized recommendations for user {user.user_id}"
            )

            # Extract movies the user liked
            liked_movies = [
                rating.movie_id for rating in user_ratings if rating.rating is True
            ]

            if not liked_movies:
                logger.info(
                    f"User {user.user_id} has no liked movies, using genre preferences instead"
                )
                if hasattr(user, "genre_preferences") and user.genre_preferences:
                    return self._by_genres(user.genre_preferences)
                return self._popular_movies()

            # Get genres of liked movies
            genre_ids = []
            for movie_id in liked_movies:
                movie = self.movie_repository.movie(movie_id)
                if movie and movie.genres:
                    genre_ids.extend([genre.id for genre in movie.genres])

            # Remove duplicates
            genre_ids = list(set(genre_ids))

            logger.info(
                f"Found {len(genre_ids)} relevant genres from user's liked movies"
            )
            return self._by_genres(genre_ids)

        except Exception as exception:
            logger.error(f"Error generating personalized recommendations: {exception}")
            return None

    def _by_genres(
        self, genre_ids: list[int]
    ) -> list[MovieRecommendationResponseModel] | None:
        """
        Fetches and ranks movies based on genre preferences and additional criteria.

        Args:
            genre_ids (list): List of genre IDs.

        Returns:
            list[MovieRecommendationResponseModel]: A list of ranked movies matching the genre preferences.
        """
        try:
            logger.info(f"Fetching movies by genres: {genre_ids}")
            movies = self.movie_repository.movies_by_genres(genre_ids)

            def calculate_score(movie: MovieRecommendationResponseModel) -> float:
                """Add a scoring mechanism based on genre match and vote_average

                Args:
                    movie (MovieRecommendationResponseModel): The movie object.

                Returns:
                    float: The calculated score for the movie.
                """
                genre_match_count = len(set(genre_ids) & set(movie.genres))
                return (
                    genre_match_count * 2 + movie.vote_average
                )  # Weight genre matches 2 times higher

            ranked_movies = sorted(movies, key=calculate_score, reverse=True)
            logger.info(f"Successfully ranked {len(ranked_movies)} movies by genres.")
            return ranked_movies
        except Exception as exception:
            logger.error(f"Error while fetching movies by genres: {exception}")
            return None

    def _popular_movies(self) -> list[MovieRecommendationResponseModel] | None:
        """
        Fetches popular movies from the database.

        Returns:
            list[MovieRecommendationResponseModel]: A list of popular movies.
        """
        try:
            logger.info("Fetching popular movies from the database.")
            movies = self.movie_repository.popular_movies()
            logger.info(f"Successfully fetched {len(movies)} popular movies.")
            return movies
        except Exception as exception:
            logger.error(f"Error while fetching popular movies: {exception}")
            return None
