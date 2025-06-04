import pytest
from unittest.mock import MagicMock, patch

from sqlalchemy.exc import SQLAlchemyError

from app.models.movie.movie_rating import MovieRating
from app.models.movie.requests.movie_rating_request_model import MovieRatingRequestModel
from app.models.movie.responses.movie_rating_response_model import (
    MovieRatingResponseModel,
)
from app.repositories.database_connector import DatabaseConnector
from app.repositories.movie_rating_repository import MovieRatingRepository


class TestMovieRatingRepository:
    @pytest.fixture
    def mock_db(self) -> MagicMock:
        """Mock the database connector"""
        mock_db = MagicMock(spec=DatabaseConnector)
        mock_db.engine = MagicMock()
        return mock_db

    @pytest.fixture
    def rating_repository(self, mock_db: MagicMock) -> MovieRatingRepository:
        """
        Setup the repository with a mock database

        Args:
            mock_db: MagicMock
        Returns:
            MovieRatingRepository
        """
        # Reset singleton for tests isolation
        MovieRatingRepository._instance = None
        return MovieRatingRepository(mock_db)

    @pytest.fixture
    def rating_request(self) -> MovieRatingRequestModel:
        """Returns a rating request model for tests"""
        return MovieRatingRequestModel(user_id="user1", movie_id=42, rating=True)

    def test_add_rating_new(
        self,
        rating_repository: MovieRatingRepository,
        rating_request: MovieRatingRequestModel,
    ):
        """Test adding a new rating when one doesn't exist"""
        # Setup mock session
        mock_session = MagicMock()
        mock_session.query.return_value.filter_by.return_value.first.return_value = None

        # Create mock movie rating and response
        mock_movie_rating = MagicMock(spec=MovieRating)
        mock_response = MagicMock(spec=MovieRatingResponseModel)

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with (
                patch(
                    "app.repositories.movie_rating_repository.MovieRating"
                ) as MockMovieRating,
                patch(
                    "app.repositories.movie_rating_repository.MovieRatingResponseModel.convert",
                    return_value=mock_response,
                ),
            ):
                MockMovieRating.return_value = mock_movie_rating

                # Call the method
                result = rating_repository.add_rating(rating_request)

                # Assertions
                assert result == mock_response
                MockMovieRating.assert_called_once_with(
                    user_id=rating_request.user_id,
                    movie_id=rating_request.movie_id,
                    rating=rating_request.rating,
                )
                mock_session.add.assert_called_once_with(mock_movie_rating)
                mock_session.commit.assert_called_once()

    def test_add_rating_existing(
        self,
        rating_repository: MovieRatingRepository,
        rating_request: MovieRatingRequestModel,
    ):
        """Test updating an existing rating"""
        # Setup mock session and existing rating
        mock_session = MagicMock()
        existing_rating = MagicMock(spec=MovieRating)
        mock_session.query.return_value.filter_by.return_value.first.return_value = (
            existing_rating
        )

        # Create mock response
        mock_response = MagicMock(spec=MovieRatingResponseModel)

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.movie_rating_repository.MovieRatingResponseModel.convert",
                return_value=mock_response,
            ):
                # Call the method
                result = rating_repository.add_rating(rating_request)

                # Assertions
                assert result == mock_response
                assert existing_rating.rating == rating_request.rating
                mock_session.add.assert_called_once_with(existing_rating)
                mock_session.commit.assert_called_once()

    def test_add_rating_exception(
        self,
        rating_repository: MovieRatingRepository,
        rating_request: MovieRatingRequestModel,
    ):
        """Test handling exceptions when adding a rating"""
        mock_session = MagicMock()
        mock_session.commit.side_effect = SQLAlchemyError("Database error")

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_log:
                result = rating_repository.add_rating(rating_request)

                mock_error_log.assert_called_once()
                assert result is None

    def test_update_rating_existing(
        self,
        rating_repository: MovieRatingRepository,
        rating_request: MovieRatingRequestModel,
    ):
        """Test updating an existing rating"""
        # Setup mock session and existing rating
        mock_session = MagicMock()
        existing_rating = MagicMock(spec=MovieRating)
        mock_session.query.return_value.filter_by.return_value.first.return_value = (
            existing_rating
        )

        # Create mock response
        mock_response = MagicMock(spec=MovieRatingResponseModel)

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.movie_rating_repository.MovieRatingResponseModel.convert",
                return_value=mock_response,
            ):
                # Call the method
                result = rating_repository.update_rating(rating_request)

                # Assertions
                assert result == mock_response
                assert existing_rating.rating == rating_request.rating
                mock_session.add.assert_called_once_with(existing_rating)
                mock_session.commit.assert_called_once()

    def test_update_rating_not_found(
        self,
        rating_repository: MovieRatingRepository,
        rating_request: MovieRatingRequestModel,
    ):
        """Test updating a rating that doesn't exist"""
        mock_session = MagicMock()
        mock_session.query.return_value.filter_by.return_value.first.return_value = None

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            # Call the method
            result = rating_repository.update_rating(rating_request)

            # Assertions
            assert result is None
            mock_session.add.assert_not_called()
            mock_session.commit.assert_not_called()

    def test_update_rating_exception(
        self,
        rating_repository: MovieRatingRepository,
        rating_request: MovieRatingRequestModel,
    ):
        """Test handling exceptions when updating a rating"""
        mock_session = MagicMock()
        existing_rating = MagicMock(spec=MovieRating)
        mock_session.query.return_value.filter_by.return_value.first.return_value = (
            existing_rating
        )
        mock_session.commit.side_effect = SQLAlchemyError("Database error")

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_log:
                result = rating_repository.update_rating(rating_request)

                mock_error_log.assert_called_once()
                assert result is None

    def test_user_ratings(self, rating_repository: MovieRatingRepository):
        """Test retrieving all ratings for a user"""
        user_id = "user1"
        mock_session = MagicMock()

        # Create mock ratings
        mock_rating1 = MagicMock(spec=MovieRating)
        mock_rating2 = MagicMock(spec=MovieRating)
        mock_session.query.return_value.filter_by.return_value.all.return_value = [
            mock_rating1,
            mock_rating2,
        ]

        # Create mock responses
        mock_response1 = MagicMock(spec=MovieRatingResponseModel)
        mock_response2 = MagicMock(spec=MovieRatingResponseModel)

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.movie_rating_repository.MovieRatingResponseModel.convert",
                side_effect=[mock_response1, mock_response2],
            ):
                # Call the method
                results = rating_repository.user_ratings(user_id)

                # Assertions
                assert len(results) == 2
                assert results[0] == mock_response1
                assert results[1] == mock_response2
                mock_session.query.assert_called_once()
                mock_session.query.return_value.filter_by.assert_called_once_with(
                    user_id=user_id
                )

    def test_user_ratings_empty(self, rating_repository: MovieRatingRepository):
        """Test retrieving ratings for a user with no ratings"""
        user_id = "user1"
        mock_session = MagicMock()
        mock_session.query.return_value.filter_by.return_value.all.return_value = []

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            # Call the method
            results = rating_repository.user_ratings(user_id)

            # Assertions
            assert isinstance(results, list)
            assert len(results) == 0
            mock_session.query.assert_called_once()

    def test_user_ratings_exception(self, rating_repository: MovieRatingRepository):
        """Test handling exceptions when retrieving user ratings"""
        user_id = "user1"
        mock_session = MagicMock()
        mock_session.query.side_effect = SQLAlchemyError("Database error")

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_log:
                result = rating_repository.user_ratings(user_id)

                mock_error_log.assert_called_once()
                assert result is None

    def test_movie_ratings(self, rating_repository: MovieRatingRepository):
        """Test retrieving all ratings for a movie"""
        movie_id = 42
        mock_session = MagicMock()

        # Create mock ratings
        mock_rating1 = MagicMock(spec=MovieRating)
        mock_rating2 = MagicMock(spec=MovieRating)
        mock_session.query.return_value.filter_by.return_value.all.return_value = [
            mock_rating1,
            mock_rating2,
        ]

        # Create mock responses
        mock_response1 = MagicMock(spec=MovieRatingResponseModel)
        mock_response2 = MagicMock(spec=MovieRatingResponseModel)

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.movie_rating_repository.MovieRatingResponseModel.convert",
                side_effect=[mock_response1, mock_response2],
            ):
                # Call the method
                results = rating_repository.movie_ratings(movie_id)

                # Assertions
                assert len(results) == 2
                assert results[0] == mock_response1
                assert results[1] == mock_response2
                mock_session.query.assert_called_once()
                mock_session.query.return_value.filter_by.assert_called_once_with(
                    movie_id=movie_id
                )

    def test_movie_ratings_empty(self, rating_repository: MovieRatingRepository):
        """Test retrieving ratings for a movie with no ratings"""
        movie_id = 42
        mock_session = MagicMock()
        mock_session.query.return_value.filter_by.return_value.all.return_value = []

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            # Call the method
            results = rating_repository.movie_ratings(movie_id)

            # Assertions
            assert isinstance(results, list)
            assert len(results) == 0
            mock_session.query.assert_called_once()

    def test_movie_ratings_exception(self, rating_repository: MovieRatingRepository):
        """Test handling exceptions when retrieving movie ratings"""
        movie_id = 42
        mock_session = MagicMock()
        mock_session.query.side_effect = SQLAlchemyError("Database error")

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_log:
                result = rating_repository.movie_ratings(movie_id)

                mock_error_log.assert_called_once()
                assert result is None

    def test_user_rating_for_movie_found(
        self, rating_repository: MovieRatingRepository
    ):
        """Test retrieving a specific user's rating for a movie when it exists"""
        user_id = "user1"
        movie_id = 42
        mock_session = MagicMock()

        # Create mock rating
        mock_rating = MagicMock(spec=MovieRating)
        mock_session.query.return_value.filter_by.return_value.first.return_value = (
            mock_rating
        )

        # Create mock response
        mock_response = MagicMock(spec=MovieRatingResponseModel)

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.movie_rating_repository.MovieRatingResponseModel.convert",
                return_value=mock_response,
            ):
                # Call the method
                result = rating_repository.user_rating_for_movie(user_id, movie_id)

                # Assertions
                assert result == mock_response
                mock_session.query.assert_called_once()
                mock_session.query.return_value.filter_by.assert_called_once_with(
                    user_id=user_id, movie_id=movie_id
                )

    def test_user_rating_for_movie_not_found(
        self, rating_repository: MovieRatingRepository
    ):
        """Test retrieving a specific user's rating for a movie when it doesn't exist"""
        user_id = "user1"
        movie_id = 42
        mock_session = MagicMock()
        mock_session.query.return_value.filter_by.return_value.first.return_value = None

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            # Call the method
            result = rating_repository.user_rating_for_movie(user_id, movie_id)

            # Assertions
            assert result is None
            mock_session.query.assert_called_once()
            mock_session.query.return_value.filter_by.assert_called_once_with(
                user_id=user_id, movie_id=movie_id
            )

    def test_user_rating_for_movie_exception(
        self, rating_repository: MovieRatingRepository
    ):
        """Test handling exceptions when retrieving a user's rating for a movie"""
        user_id = "user1"
        movie_id = 42
        mock_session = MagicMock()
        mock_session.query.side_effect = SQLAlchemyError("Database error")

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_log:
                result = rating_repository.user_rating_for_movie(user_id, movie_id)

                mock_error_log.assert_called_once()
                assert result is None
