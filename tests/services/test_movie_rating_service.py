import pytest
from unittest.mock import MagicMock

from app.models.movie.responses.movie_rating_response_model import (
    MovieRatingResponseModel,
)
from app.repositories.movie_rating_repository import MovieRatingRepository
from app.services.movie.movie_rating_service import MovieRatingService


class TestMovieRatingService:
    """Test case for MovieRatingService"""

    @pytest.fixture(autouse=True)
    def reset_singleton(self):
        """Reset the singleton instance before each test"""
        MovieRatingService._instance = None

    @pytest.fixture
    def mock_repository(self) -> MagicMock:
        """Mocks the MovieRatingRepository"""
        return MagicMock(spec=MovieRatingRepository)

    @pytest.fixture
    def rating_service(self, mock_repository: MagicMock) -> MovieRatingService:
        """
        Initializes the MovieRatingService with a mocked repository

        Args:
            mock_repository: Mocked MovieRatingRepository instance

        Returns:
            MovieRatingService: Service instance with mocked dependencies
        """
        return MovieRatingService(mock_repository)

    def test_rate_movie(
        self, rating_service: MovieRatingService, mock_repository: MagicMock
    ):
        """Tests rating a movie"""
        # Arrange
        user_id = "test-user-id"
        movie_id = 123
        rating = True  # Like
        mock_response = MovieRatingResponseModel(user_id, movie_id, rating)
        mock_repository.add_rating.return_value = mock_response

        # Act
        result = rating_service.rate_movie(user_id, movie_id, rating)

        # Assert
        mock_repository.add_rating.assert_called_once()
        request_model = mock_repository.add_rating.call_args[0][0]
        assert request_model.user_id == user_id
        assert request_model.movie_id == movie_id
        assert request_model.rating == rating
        assert result == mock_response

    def test_get_user_ratings(
        self, rating_service: MovieRatingService, mock_repository: MagicMock
    ):
        """Tests getting all ratings for a user"""
        # Arrange
        user_id = "test-user-id"
        mock_ratings = [
            MovieRatingResponseModel("test-user-id", 123, True),
            MovieRatingResponseModel("test-user-id", 456, False),
        ]
        mock_repository.get_user_ratings.return_value = mock_ratings

        # Act
        result = rating_service.get_user_ratings(user_id)

        # Assert
        mock_repository.get_user_ratings.assert_called_once_with(user_id)
        assert result == mock_ratings

    def test_get_movie_ratings(
        self, rating_service: MovieRatingService, mock_repository: MagicMock
    ):
        """Tests getting all ratings for a movie"""
        # Arrange
        movie_id = 123
        mock_ratings = [
            MovieRatingResponseModel("user1", 123, True),
            MovieRatingResponseModel("user2", 123, False),
        ]
        mock_repository.get_movie_ratings.return_value = mock_ratings

        # Act
        result = rating_service.get_movie_ratings(movie_id)

        # Assert
        mock_repository.get_movie_ratings.assert_called_once_with(movie_id)
        assert result == mock_ratings

    def test_get_user_rating_for_movie(
        self, rating_service: MovieRatingService, mock_repository: MagicMock
    ):
        """Tests getting a specific user's rating for a movie"""
        # Arrange
        user_id = "test-user-id"
        movie_id = 123
        mock_rating = MovieRatingResponseModel(user_id, movie_id, True)
        mock_repository.get_user_rating_for_movie.return_value = mock_rating

        # Act
        result = rating_service.get_user_rating_for_movie(user_id, movie_id)

        # Assert
        mock_repository.get_user_rating_for_movie.assert_called_once_with(
            user_id, movie_id
        )
        assert result == mock_rating

    def test_get_user_rating_for_movie_not_found(
        self, rating_service: MovieRatingService, mock_repository: MagicMock
    ):
        """Tests getting a user's rating for a movie that hasn't been rated"""
        # Arrange
        user_id = "test-user-id"
        movie_id = 123
        mock_repository.get_user_rating_for_movie.return_value = None

        # Act
        result = rating_service.get_user_rating_for_movie(user_id, movie_id)

        # Assert
        mock_repository.get_user_rating_for_movie.assert_called_once_with(
            user_id, movie_id
        )
        assert result is None

    def test_rate_movie_exception(
        self, rating_service: MovieRatingService, mock_repository: MagicMock
    ):
        """Tests error handling when rating a movie"""
        # Arrange
        user_id = "test-user-id"
        movie_id = 123
        rating = True
        mock_repository.add_rating.side_effect = Exception("Database error")

        # Act & Assert
        with pytest.raises(Exception):
            rating_service.rate_movie(user_id, movie_id, rating)
