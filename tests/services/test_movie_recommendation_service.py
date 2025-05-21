import pytest
from unittest.mock import MagicMock, patch
from app.models.movie.responses.movie_recommendation_response_model import (
    MovieRecommendationResponseModel,
)
from app.repositories.movie_repository import MovieRepository
from app.repositories.movie_rating_repository import MovieRatingRepository
from app.services.movie.movie_recommendation_services import MovieRecommendationService


class TestMovieRecommendationService:
    @pytest.fixture(autouse=True)
    def reset_singleton(self):
        """Reset the singleton instance before each test"""
        MovieRecommendationService._instance = None

    @pytest.fixture
    def mock_movie_repository(self) -> MagicMock:
        """Mocks the MovieRepository."""
        return MagicMock(spec=MovieRepository)

    @pytest.fixture
    def mock_rating_repository(self) -> MagicMock:
        """Mocks the MovieRatingRepository."""
        return MagicMock(spec=MovieRatingRepository)

    @pytest.fixture
    def recommendation_service(
        self, mock_movie_repository: MagicMock, mock_rating_repository: MagicMock
    ) -> MovieRecommendationService:
        """
        Initializes the MovieRecommendationService with mocked repositories.

        Args:
            mock_movie_repository: Mocked MovieRepository instance.
            mock_rating_repository: Mocked MovieRatingRepository instance.

        Returns:
            MovieRecommendationService: Service instance with mocked dependencies.
        """
        return MovieRecommendationService(mock_movie_repository, mock_rating_repository)

    def test_recommendations_by_genres_success(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
    ):
        """Tests successful recommendations based on genres."""
        mock_movie_repository.movies_by_genres.return_value = [
            MovieRecommendationResponseModel(
                movie_id=1, title="Test Movie 1", genres=["Action"], vote_average=8.0
            ),
            MovieRecommendationResponseModel(
                movie_id=2,
                title="Test Movie 2",
                genres=["Action", "Drama"],
                vote_average=7.5,
            ),
        ]

        result = recommendation_service._by_genres([1, 2])

        assert len(result) == 2
        assert result[0].title == "Test Movie 1"
        assert result[1].title == "Test Movie 2"
        mock_movie_repository.movies_by_genres.assert_called_once_with([1, 2])

    def test_recommendations_popular_movies_success(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
    ):
        """Tests successful recommendations for popular movies."""
        mock_movie_repository.popular_movies.return_value = [
            MovieRecommendationResponseModel(
                movie_id=3, title="Popular Movie 1", genres=["Comedy"], vote_average=9.0
            ),
            MovieRecommendationResponseModel(
                movie_id=4, title="Popular Movie 2", genres=["Family"], vote_average=8.5
            ),
        ]

        result = recommendation_service._popular_movies()

        assert len(result) == 2
        assert result[0].title == "Popular Movie 1"
        assert result[1].title == "Popular Movie 2"
        mock_movie_repository.popular_movies.assert_called_once()

    def test_personalized_recommendations_success(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
        mock_rating_repository: MagicMock,
    ):
        """Tests successful personalized recommendations based on user ratings."""
        # Mock user and user's ratings
        mock_user = MagicMock()
        mock_user.user_id = "test-user-id"

        mock_ratings = [
            MagicMock(movie_id=1, rating=True),  # Like
            MagicMock(movie_id=2, rating=True),  # Like
            MagicMock(movie_id=3, rating=False),  # Dislike
        ]

        # Mock get_movie returning a movie with genres
        def mock_get_movie(movie_id):
            movie = MagicMock()
            if movie_id == 1:
                movie.genres = [MagicMock(id=10), MagicMock(id=11)]
            elif movie_id == 2:
                movie.genres = [MagicMock(id=11), MagicMock(id=12)]
            return movie

        mock_movie_repository.movie.side_effect = mock_get_movie

        # Mock the _by_genres call
        recommendation_service._by_genres = MagicMock()
        expected_genre_ids = [10, 11, 12]  # De-duplicated genre IDs

        # Call the method
        recommendation_service._personalized_recommendations(mock_user, mock_ratings)

        # Verify _by_genres was called with the correct genre IDs
        recommendation_service._by_genres.assert_called_once()
        called_genre_ids = recommendation_service._by_genres.call_args[0][0]
        assert set(called_genre_ids) == set(expected_genre_ids)

    def test_recommendations_by_genres_exception(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
    ):
        """Tests error handling when fetching recommendations by genres."""
        mock_movie_repository.movies_by_genres.side_effect = Exception("Test exception")

        with patch(
            "app.services.movie.movie_recommendation_services.logger.error"
        ) as mock_logger:
            result = recommendation_service._by_genres([1, 2])

            assert result is None
            mock_logger.assert_called_once_with(
                "Error while fetching movies by genres: Test exception"
            )

    def test_recommendations_popular_movies_exception(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
    ):
        """Tests error handling when fetching popular movie recommendations."""
        mock_movie_repository.popular_movies.side_effect = Exception("Test exception")

        with patch(
            "app.services.movie.movie_recommendation_services.logger.error"
        ) as mock_logger:
            result = recommendation_service._popular_movies()

            assert result is None
            mock_logger.assert_called_once_with(
                "Error while fetching popular movies: Test exception"
            )

    def test_personalized_recommendations_empty_likes(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
    ):
        """Tests personalized recommendations when user has no likes."""
        # Mock user without likes but with genre preferences
        mock_user = MagicMock()
        mock_user.user_id = "test-user-id"
        mock_user.genre_preferences = [1, 2, 3]

        # Mock ratings with only dislikes
        mock_ratings = [
            MagicMock(movie_id=1, rating=False),  # Dislike
            MagicMock(movie_id=2, rating=False),  # Dislike
        ]

        # Mock the _by_genres call that should be used instead
        recommendation_service._by_genres = MagicMock()

        # Call the method
        recommendation_service._personalized_recommendations(mock_user, mock_ratings)

        # Verify _by_genres was called with user's genre preferences
        recommendation_service._by_genres.assert_called_once_with(
            mock_user.genre_preferences
        )

    def test_recommendations_with_user_ratings(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
        mock_rating_repository: MagicMock,
    ):
        """Tests recommendations method with a user who has ratings."""
        # Mock user
        mock_user = MagicMock()
        mock_user.user_id = "test-user-id"

        # Mock ratings
        mock_ratings = [MagicMock()]
        mock_rating_repository.get_user_ratings.return_value = mock_ratings

        # Mock _personalized_recommendations
        recommendation_service._personalized_recommendations = MagicMock()

        # Call the method
        recommendation_service.recommendations(mock_user)

        # Verify the flow
        mock_rating_repository.get_user_ratings.assert_called_once_with(
            mock_user.user_id
        )
        recommendation_service._personalized_recommendations.assert_called_once_with(
            mock_user, mock_ratings
        )
