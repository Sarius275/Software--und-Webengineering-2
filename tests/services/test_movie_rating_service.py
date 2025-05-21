import unittest
from unittest.mock import MagicMock

from app.models.movie.responses.movie_rating_response_model import (
    MovieRatingResponseModel,
)
from app.repositories.movie_rating_repository import MovieRatingRepository
from app.services.movie.movie_rating_service import MovieRatingService


class TestMovieRatingService(unittest.TestCase):
    """Test case for MovieRatingService"""

    def setUp(self):
        """Set up test fixtures"""
        self.mock_repository = MagicMock(spec=MovieRatingRepository)
        self.service = MovieRatingService(movie_rating_repository=self.mock_repository)

    def test_rate_movie(self):
        """Test rating a movie"""
        # Arrange
        user_id = "test-user-id"
        movie_id = 123
        rating = True  # Like
        mock_response = MovieRatingResponseModel(user_id, movie_id, rating)
        self.mock_repository.add_rating.return_value = mock_response

        # Act
        result = self.service.rate_movie(user_id, movie_id, rating)

        # Assert
        self.mock_repository.add_rating.assert_called_once()
        request_model = self.mock_repository.add_rating.call_args[0][0]
        self.assertEqual(request_model.user_id, user_id)
        self.assertEqual(request_model.movie_id, movie_id)
        self.assertEqual(request_model.rating, rating)
        self.assertEqual(result, mock_response)

    def test_get_user_ratings(self):
        """Test getting all ratings for a user"""
        # Arrange
        user_id = "test-user-id"
        mock_ratings = [
            MovieRatingResponseModel("test-user-id", 123, True),
            MovieRatingResponseModel("test-user-id", 456, False),
        ]
        self.mock_repository.get_user_ratings.return_value = mock_ratings

        # Act
        result = self.service.get_user_ratings(user_id)

        # Assert
        self.mock_repository.get_user_ratings.assert_called_once_with(user_id)
        self.assertEqual(result, mock_ratings)

    def test_get_movie_ratings(self):
        """Test getting all ratings for a movie"""
        # Arrange
        movie_id = 123
        mock_ratings = [
            MovieRatingResponseModel("user1", 123, True),
            MovieRatingResponseModel("user2", 123, False),
        ]
        self.mock_repository.get_movie_ratings.return_value = mock_ratings

        # Act
        result = self.service.get_movie_ratings(movie_id)

        # Assert
        self.mock_repository.get_movie_ratings.assert_called_once_with(movie_id)
        self.assertEqual(result, mock_ratings)

    def test_get_user_rating_for_movie(self):
        """Test getting a specific user's rating for a movie"""
        # Arrange
        user_id = "test-user-id"
        movie_id = 123
        mock_rating = MovieRatingResponseModel(user_id, movie_id, True)
        self.mock_repository.get_user_rating_for_movie.return_value = mock_rating

        # Act
        result = self.service.get_user_rating_for_movie(user_id, movie_id)

        # Assert
        self.mock_repository.get_user_rating_for_movie.assert_called_once_with(
            user_id, movie_id
        )
        self.assertEqual(result, mock_rating)

    def test_get_user_rating_for_movie_not_found(self):
        """Test getting a user's rating for a movie that hasn't been rated"""
        # Arrange
        user_id = "test-user-id"
        movie_id = 123
        self.mock_repository.get_user_rating_for_movie.return_value = None

        # Act
        result = self.service.get_user_rating_for_movie(user_id, movie_id)

        # Assert
        self.mock_repository.get_user_rating_for_movie.assert_called_once_with(
            user_id, movie_id
        )
        self.assertIsNone(result)

    def test_rate_movie_exception(self):
        """Test error handling when rating a movie"""
        # Arrange
        user_id = "test-user-id"
        movie_id = 123
        rating = True
        self.mock_repository.add_rating.side_effect = Exception("Database error")

        # Act & Assert
        with self.assertRaises(Exception):
            self.service.rate_movie(user_id, movie_id, rating)
