from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.movie.movie_rating import MovieRating
from app.models.movie.requests.movie_rating_request_model import MovieRatingRequestModel
from app.models.movie.responses.movie_rating_response_model import (
    MovieRatingResponseModel,
)
from app.repositories import DatabaseConnector, Repository

from loguru import logger


class MovieRatingRepository(Repository):
    """Class to manage movie ratings in the database"""

    _instance = None

    def __new__(cls, database: DatabaseConnector):
        if cls._instance is None:
            cls._instance = super(MovieRatingRepository, cls).__new__(cls)
            cls._instance.__init__(database=database)
        return cls._instance

    def __init__(self, database: DatabaseConnector):
        super().__init__(database)

    @Repository.with_session(
        error_message="An error occurred when adding a new movie rating"
    )
    def add_rating(
        self, request_model: MovieRatingRequestModel, session: Session
    ) -> MovieRatingResponseModel:
        """
        Add a new rating for a movie or update existing one

        Args:
            request_model (MovieRatingRequestModel): Request model containing rating data
            session (Session): Database session injected by the decorator

        Returns:
            MovieRatingResponseModel: The created/updated rating as a response model
        """
        logger.info(
            f"Adding rating for user {request_model.user_id} on movie {request_model.movie_id}: "
            f"{'Like' if request_model.rating else 'Dislike'}"
        )

        # Check if rating already exists
        existing_rating = (
            session.query(MovieRating)
            .filter_by(user_id=request_model.user_id, movie_id=request_model.movie_id)
            .first()
        )

        if existing_rating:
            # Update existing rating
            existing_rating.rating = request_model.rating
            session.add(existing_rating)
            session.commit()
            logger.info(
                f"Updated existing rating for user {request_model.user_id} on movie {request_model.movie_id}"
            )
            return MovieRatingResponseModel.convert(existing_rating)

        # Create new rating
        movie_rating = MovieRating(
            user_id=request_model.user_id,
            movie_id=request_model.movie_id,
            rating=request_model.rating,
        )

        session.add(movie_rating)
        session.commit()

        logger.info(
            f"Created new rating for user {request_model.user_id} on movie {request_model.movie_id}"
        )

        return MovieRatingResponseModel.convert(movie_rating)

    @Repository.with_session(
        error_message="An error occurred when updating a movie rating"
    )
    def update_rating(
        self, request_model: MovieRatingRequestModel, session: Session
    ) -> Optional[MovieRatingResponseModel]:
        """
        Update an existing movie rating

        Args:
            request_model (MovieRatingRequestModel): Request model containing updated rating data
            session (Session): Database session injected by the decorator

        Returns:
            Optional[MovieRatingResponseModel]: The updated rating as a response model, or None if not found
        """
        logger.info(
            f"Updating rating for user {request_model.user_id} on movie {request_model.movie_id}: "
            f"{'Like' if request_model.rating else 'Dislike'}"
        )

        movie_rating = (
            session.query(MovieRating)
            .filter_by(user_id=request_model.user_id, movie_id=request_model.movie_id)
            .first()
        )

        if not movie_rating:
            logger.warning(
                f"No rating found for user {request_model.user_id} on movie {request_model.movie_id}"
            )
            return None

        movie_rating.rating = request_model.rating
        session.add(movie_rating)
        session.commit()

        logger.info(
            f"Rating updated for user {request_model.user_id} on movie {request_model.movie_id}"
        )

        return MovieRatingResponseModel.convert(movie_rating)

    @Repository.with_session(
        error_message="An error occurred when retrieving user ratings"
    )
    def get_user_ratings(
        self, user_id: str, session: Session
    ) -> List[MovieRatingResponseModel]:
        """
        Get all ratings from a specific user

        Args:
            user_id (str): ID of the user
            session (Session): Database session injected by the decorator

        Returns:
            List[MovieRatingResponseModel]: List of the user's ratings
        """
        logger.info(f"Getting all ratings for user {user_id}")

        ratings = session.query(MovieRating).filter_by(user_id=user_id).all()

        logger.info(f"Found {len(ratings)} ratings for user {user_id}")

        return [MovieRatingResponseModel.convert(rating) for rating in ratings]

    @Repository.with_session(
        error_message="An error occurred when retrieving movie ratings"
    )
    def get_movie_ratings(
        self, movie_id: int, session: Session
    ) -> List[MovieRatingResponseModel]:
        """
        Get all ratings for a specific movie

        Args:
            movie_id (int): ID of the movie
            session (Session): Database session injected by the decorator

        Returns:
            List[MovieRatingResponseModel]: List of ratings for the movie
        """
        logger.info(f"Getting all ratings for movie {movie_id}")

        ratings = session.query(MovieRating).filter_by(movie_id=movie_id).all()

        logger.info(f"Found {len(ratings)} ratings for movie {movie_id}")

        return [MovieRatingResponseModel.convert(rating) for rating in ratings]

    @Repository.with_session(
        error_message="An error occurred when retrieving the user rating for a movie"
    )
    def get_user_rating_for_movie(
        self, user_id: str, movie_id: int, session: Session
    ) -> Optional[MovieRatingResponseModel]:
        """
        Get a specific user's rating for a specific movie

        Args:
            user_id (str): ID of the user
            movie_id (int): ID of the movie
            session (Session): Database session injected by the decorator

        Returns:
            Optional[MovieRatingResponseModel]: The user's rating for the movie, or None if not found
        """
        logger.info(f"Getting rating for user {user_id} on movie {movie_id}")

        rating = (
            session.query(MovieRating)
            .filter_by(user_id=user_id, movie_id=movie_id)
            .first()
        )

        if not rating:
            logger.info(f"No rating found for user {user_id} on movie {movie_id}")
            return None

        logger.info(
            f"Found rating for user {user_id} on movie {movie_id}: {'Like' if rating.rating else 'Dislike'}"
        )

        return MovieRatingResponseModel.convert(rating)
