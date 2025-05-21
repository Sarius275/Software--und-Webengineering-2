from typing import List, Optional

from loguru import logger

from app.models.movie.requests.movie_rating_request_model import MovieRatingRequestModel
from app.models.movie.responses.movie_rating_response_model import (
    MovieRatingResponseModel,
)
from app.repositories.movie_rating_repository import MovieRatingRepository


class MovieRatingService:
    """Service for handling movie ratings"""

    _instance = None

    def __new__(cls, movie_rating_repository: MovieRatingRepository):
        """
        Singleton pattern to ensure only one instance of MovieRatingService exists

        Args:
            movie_rating_repository (MovieRatingRepository): Repository for movie ratings
        """
        if cls._instance is None:
            cls._instance = super(MovieRatingService, cls).__new__(cls)
            cls._instance._initialize(movie_rating_repository)
        return cls._instance

    def _initialize(self, movie_rating_repository: MovieRatingRepository):
        """
        Initialize the service with the provided repository

        Args:
            movie_rating_repository (MovieRatingRepository): Repository for movie ratings
        """
        try:
            self.movie_rating_repository = movie_rating_repository
            logger.info("MovieRatingService initialized successfully.")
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

    def get_user_ratings(self, user_id: str) -> List[MovieRatingResponseModel]:
        """
        Get all ratings from a specific user

        Args:
            user_id (str): ID of the user

        Returns:
            List[MovieRatingResponseModel]: List of the user's ratings
        """
        try:
            logger.info(f"Getting all ratings for user {user_id}")
            return self.movie_rating_repository.get_user_ratings(user_id)
        except Exception as exception:
            logger.error(f"Error while getting ratings for user {user_id}: {exception}")
            return []

    def get_movie_ratings(self, movie_id: int) -> List[MovieRatingResponseModel]:
        """
        Get all ratings for a specific movie

        Args:
            movie_id (int): ID of the movie

        Returns:
            List[MovieRatingResponseModel]: List of ratings for the movie
        """
        try:
            logger.info(f"Getting all ratings for movie {movie_id}")
            return self.movie_rating_repository.get_movie_ratings(movie_id)
        except Exception as exception:
            logger.error(
                f"Error while getting ratings for movie {movie_id}: {exception}"
            )
            return []

    def get_user_rating_for_movie(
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
            return self.movie_rating_repository.get_user_rating_for_movie(
                user_id, movie_id
            )
        except Exception as exception:
            logger.error(
                f"Error while getting rating for user {user_id} on movie {movie_id}: {exception}"
            )
            return None
