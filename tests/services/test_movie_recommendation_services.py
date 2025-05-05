import pytest
from unittest.mock import MagicMock, patch
from app.models.movie.responses.movie_recommendation_response_model import (
    MovieRecommendationResponseModel,
)
from app.repositories.movie_repository import MovieRepository
from app.services.movie_recommendation_services import MovieRecommendationService


class TestMovieRecommendationService:
    @pytest.fixture(autouse=True)
    def reset_singleton(self):
        """Setzt den Singleton-Status von MovieRecommendationService zurück."""
        MovieRecommendationService._instance = None

    @pytest.fixture
    def mock_repository(self) -> MagicMock:
        """Mocks the MovieRepository."""
        return MagicMock(spec=MovieRepository)

    @pytest.fixture
    def recommendation_service(
        self, mock_repository: MagicMock
    ) -> MovieRecommendationService:
        """
        Initializes the MovieRecommendationService with a mocked repositories.

        Args:
            mock_repository: Mocked MovieRepository instance.

        Returns:
            MovieRecommendationService: Service instance with mocked dependencies.
        """
        return MovieRecommendationService(mock_repository)

    def test_recommendations_by_genres_success(
        self,
        recommendation_service: MovieRecommendationService,
        mock_repository: MagicMock,
    ):
        """Tests successful recommendations based on genres."""
        mock_repository.mock_movies_by_genres.return_value = [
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
        mock_repository.mock_movies_by_genres.assert_called_once_with([1, 2])

    def test_recommendations_popular_movies_success(
        self,
        recommendation_service: MovieRecommendationService,
        mock_repository: MagicMock,
    ):
        """Tests successful recommendations for popular movies."""
        mock_repository.mock_popular_movies.return_value = [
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
        mock_repository.mock_popular_movies.assert_called_once()

    def test_recommendations_by_genres_exception(
        self,
        recommendation_service: MovieRecommendationService,
        mock_repository: MagicMock,
    ):
        """Tests error handling when fetching recommendations by genres."""
        mock_repository.mock_movies_by_genres.side_effect = Exception("Test exception")

        with patch(
            "app.services.movie_recommendation_services.logger.error"
        ) as mock_logger:
            result = recommendation_service._by_genres([1, 2])

            assert result is None
            mock_logger.assert_called_once_with(
                "Error while fetching movies by genres: Test exception"
            )

    def test_recommendations_popular_movies_exception(
        self,
        recommendation_service: MovieRecommendationService,
        mock_repository: MagicMock,
    ):
        """Tests error handling when fetching popular movie recommendations."""
        mock_repository.mock_popular_movies.side_effect = Exception("Test exception")

        with patch(
            "app.services.movie_recommendation_services.logger.error"
        ) as mock_logger:
            result = recommendation_service._popular_movies()

            assert result is None
            mock_logger.assert_called_once_with(
                "Error while fetching random movies: Test exception"
            )
