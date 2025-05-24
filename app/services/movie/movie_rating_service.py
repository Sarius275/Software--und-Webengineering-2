from typing import List, Optional

from loguru import logger

from app.models.movie.requests import MovieRatingRequestModel
from app.models.movie.responses import MovieRatingResponseModel
from app.repositories import movie_rating_repo


class MovieRatingService:
    """Service for handling movie ratings"""

    _instance = None

    def __init__(self, repository=None):
        """
        Initialize the Movie Rating Service

        Args:
            repository: Optional repository for testing purposes
        """
        if not MovieRatingService._instance or repository is not None:
            try:
                self.movie_rating_repository = (
                    repository if repository is not None else movie_rating_repo()
                )
                logger.info("MovieRatingService initialized successfully.")
                if repository is None:  # Only set as instance if not a test instance
                    MovieRatingService._instance = self
            except Exception as exception:
                logger.error(f"Failed to initialize MovieRatingService: {exception}")
                raise

    def rate_movie(
        self, user_id: str, movie_id: int, rating: bool
    ) -> MovieRatingResponseModel:
        """
        Rate a movie (like or dislike)

        Args:
            user_id (str): ID of the user
            movie_id (int): ID of the movie
            rating (bool): True for like, False for dislike

        Returns:
            MovieRatingResponseModel: The created or updated rating
        """
        try:
            logger.info(
                f"Rating movie {movie_id} by user {user_id}: {'Like' if rating else 'Dislike'}"
            )

            request_model = MovieRatingRequestModel(
                user_id=user_id, movie_id=movie_id, rating=rating
            )

            return self.movie_rating_repository.add_rating(request_model)
        except Exception as exception:
            logger.error(
                f"Error while rating movie {movie_id} by user {user_id}: {exception}"
            )
            raise

    def user_ratings(self, user_id: str) -> List[MovieRatingResponseModel]:
        """
        Get all ratings from a specific user

        Args:
            user_id (str): ID of the user

        Returns:
            List[MovieRatingResponseModel]: List of the user's ratings
        """
        try:
            logger.info(f"Getting all ratings for user {user_id}")
            return self.movie_rating_repository.user_ratings(user_id)
        except Exception as exception:
            logger.error(f"Error while getting ratings for user {user_id}: {exception}")
            return []

    def movie_ratings(self, movie_id: int) -> List[MovieRatingResponseModel]:
        """
        Get all ratings for a specific movie

        Args:
            movie_id (int): ID of the movie

        Returns:
            List[MovieRatingResponseModel]: List of ratings for the movie
        """
        try:
            logger.info(f"Getting all ratings for movie {movie_id}")
            return self.movie_rating_repository.movie_ratings(movie_id)
        except Exception as exception:
            logger.error(
                f"Error while getting ratings for movie {movie_id}: {exception}"
            )
            return []

    def user_rating_for_movie(
        self, user_id: str, movie_id: int
    ) -> Optional[MovieRatingResponseModel]:
        """
        Get a specific user's rating for a specific movie

        Args:
            user_id (str): ID of the user
            movie_id (int): ID of the movie

        Returns:
            Optional[MovieRatingResponseModel]: The user's rating for the movie, or None if not found
        """
        try:
            logger.info(f"Getting rating for user {user_id} on movie {movie_id}")
            return self.movie_rating_repository.user_rating_for_movie(user_id, movie_id)
        except Exception as exception:
            logger.error(
                f"Error while getting rating for user {user_id} on movie {movie_id}: {exception}"
            )
            return None
