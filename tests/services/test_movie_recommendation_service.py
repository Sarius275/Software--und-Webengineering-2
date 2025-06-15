import pytest
from unittest.mock import MagicMock, patch

from app.models import Genre, Movie
from app.models.movie.responses import MovieRecommendationResponseModel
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
        MovieRecommendationService._instance = None
        return MovieRecommendationService(mock_movie_repository, mock_rating_repository)

    def test_popular_movies_success(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
    ):
        """Test successful request for popular movies."""
        mock_popular_movies = [
            MovieRecommendationResponseModel(
                movie_id=1, title="Popular Movie 1", genres=[1, 2], vote_average=8.5
            ),
            MovieRecommendationResponseModel(
                movie_id=2, title="Popular Movie 2", genres=[1, 3], vote_average=8.0
            ),
        ]
        mock_movie_repository.popular_movies.return_value = mock_popular_movies
        result = recommendation_service._popular_movies()

        assert result == mock_popular_movies
        mock_movie_repository.popular_movies.assert_called_once()

    def test_popular_movies_exception(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
    ):
        """Test error handling when repository throws an exception."""
        mock_movie_repository.popular_movies.side_effect = Exception("DB Error")

        with patch(
            "app.services.movie.movie_recommendation_services.logger.error"
        ) as mock_logger:
            result = recommendation_service._popular_movies()

            assert result is None
            mock_logger.assert_called_once_with(
                "Error while fetching popular movies: DB Error"
            )

    def test_personalized_recommendations_with_likes(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
        mock_rating_repository: MagicMock,
    ):
        """Test personalized recommendations for users with likes."""
        mock_user = MagicMock()
        mock_user.user_id = "user-123"

        mock_ratings = [
            MagicMock(movie_id=1, rating=True),
            MagicMock(movie_id=2, rating=True),
            MagicMock(movie_id=3, rating=False),
        ]

        # Genre objects for Movie mocks
        genre10 = MagicMock(spec=Genre)
        genre10.id = 10
        genre10.name = "Action"

        genre11 = MagicMock(spec=Genre)
        genre11.id = 11
        genre11.name = "Adventure"

        genre12 = MagicMock(spec=Genre)
        genre12.id = 12
        genre12.name = "Comedy"

        # Create Movie objects for the repository's _movie() method
        liked_movie1 = MagicMock(spec=Movie)
        liked_movie1.id = 1
        liked_movie1.title = "Liked Movie 1"
        liked_movie1.genres = [genre10, genre11]
        liked_movie1.vote_average = 8.0

        liked_movie2 = MagicMock(spec=Movie)
        liked_movie2.id = 2
        liked_movie2.title = "Liked Movie 2"
        liked_movie2.genres = [genre11, genre12]
        liked_movie2.vote_average = 7.5

        # Create MovieRecommendationResponseModel objects for similar_movies() method
        similar_movie1 = MovieRecommendationResponseModel(
            movie_id=4, title="Similar Movie 1", genres=[10, 12], vote_average=7.0
        )
        similar_movie2 = MovieRecommendationResponseModel(
            movie_id=5, title="Similar Movie 2", genres=[11], vote_average=8.2
        )
        disliked_movie = MovieRecommendationResponseModel(
            movie_id=3, title="Disliked Movie", genres=[10], vote_average=6.5
        )

        mock_movie_repository._movie.side_effect = lambda movie_id, session=None: {
            1: liked_movie1,
            2: liked_movie2,
        }.get(movie_id)

        mock_movie_repository.similar_movies.side_effect = lambda movie_id: {
            1: [similar_movie1, disliked_movie],
            2: [similar_movie2],
        }.get(movie_id, [])

        result = recommendation_service._personalized_recommendations(
            mock_user, mock_ratings
        )

        assert result is not None
        assert len(result) > 0

        mock_movie_repository._movie.assert_any_call(1)
        mock_movie_repository._movie.assert_any_call(2)
        mock_movie_repository.similar_movies.assert_any_call(1)
        mock_movie_repository.similar_movies.assert_any_call(2)

    def test_personalized_recommendations_no_likes(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
    ):
        """Test personalized recommendations for users without likes but with dislikes."""
        mock_user = MagicMock()
        mock_user.user_id = "user-123"

        # Mock ratings with only dislikes
        mock_ratings = [
            MagicMock(movie_id=1, rating=False),
            MagicMock(movie_id=2, rating=False),
        ]

        popular_movies = [
            MovieRecommendationResponseModel(
                movie_id=1, title="Disliked Movie 1", genres=[1, 2], vote_average=7.0
            ),
            MovieRecommendationResponseModel(
                movie_id=3, title="Popular Movie 1", genres=[2, 3], vote_average=8.5
            ),
            MovieRecommendationResponseModel(
                movie_id=4, title="Popular Movie 2", genres=[1, 3], vote_average=7.5
            ),
        ]
        mock_movie_repository.popular_movies.return_value = popular_movies

        result = recommendation_service._personalized_recommendations(
            mock_user, mock_ratings
        )

        assert len(result) == 2
        assert all(movie.movie_id != 1 for movie in result)
        assert all(movie.movie_id != 2 for movie in result)
        assert [movie.movie_id for movie in result] == [3, 4]

    def test_personalized_recommendations_exception(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
        mock_rating_repository: MagicMock,
    ):
        """Test error handling for personalized recommendations."""
        mock_user = MagicMock()
        mock_user.user_id = "user-123"
        mock_ratings = [MagicMock(movie_id=1, rating=True)]
        mock_movie_repository._movie.side_effect = Exception("Repository Error")

        with patch(
            "app.services.movie.movie_recommendation_services.logger.error"
        ) as mock_logger:
            result = recommendation_service._personalized_recommendations(
                mock_user, mock_ratings
            )

            assert result is None
            mock_logger.assert_called_once_with(
                "Error generating personalized recommendations: Repository Error"
            )

    def test_score_by_likes_dislikes(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
    ):
        """Test score calculation based on likes and dislikes."""
        movie1 = MovieRecommendationResponseModel(
            movie_id=1, title="Movie 1", genres=[10, 11], vote_average=8.0
        )
        movie2 = MovieRecommendationResponseModel(
            movie_id=2, title="Movie 2", genres=[11, 12], vote_average=7.0
        )
        movie3 = MovieRecommendationResponseModel(
            movie_id=3, title="Movie 3", genres=[10, 13], vote_average=9.0
        )
        movie4 = MovieRecommendationResponseModel(
            movie_id=4, title="Movie 4", genres=[12], vote_average=6.5
        )
        liked_movie1 = MovieRecommendationResponseModel(
            movie_id=5, title="Liked 1", genres=[10, 11], vote_average=8.5
        )
        liked_movie2 = MovieRecommendationResponseModel(
            movie_id=6, title="Liked 2", genres=[11, 12], vote_average=7.5
        )
        mock_movie_repository._movie.side_effect = lambda movie_id, session=None: {
            5: liked_movie1,
            6: liked_movie2,
        }.get(movie_id)

        result = recommendation_service._score_by_likes_dislikes(
            movies=[movie1, movie2, movie3, movie4],
            liked_movie_ids=[5, 6],
            disliked_movie_ids=[7],
        )

        assert len(result) > 0
        first_two_ids = {result[0].movie_id, result[1].movie_id}
        assert first_two_ids == {1, 3}

    def test_score_by_likes_dislikes_exception(
        self,
        recommendation_service: MovieRecommendationService,
        mock_movie_repository: MagicMock,
    ):
        """Test error handling in the score calculation method."""
        mock_movie_repository._movie.side_effect = Exception("DB Connection Error")

        test_movies = [
            MovieRecommendationResponseModel(
                movie_id=1, title="Test Movie", genres=[1], vote_average=7.0
            )
        ]

        with patch(
            "app.services.movie.movie_recommendation_services.logger.error"
        ) as mock_logger:
            result = recommendation_service._score_by_likes_dislikes(
                test_movies, liked_movie_ids=[5], disliked_movie_ids=[7]
            )

            assert result == test_movies
            mock_logger.assert_called_once_with(
                "Error while scoring movies: DB Connection Error"
            )

    def test_recommendations_with_user(
        self,
        recommendation_service: MovieRecommendationService,
        mock_rating_repository: MagicMock,
    ):
        """Test the main recommendations() method with a user."""
        mock_user = MagicMock()
        mock_user.user_id = "user-123"

        mock_ratings = [MagicMock()]
        mock_rating_repository.user_ratings.return_value = mock_ratings

        # Mock _personalized_recommendations
        recommendation_service._personalized_recommendations = MagicMock()

        # Call the method
        recommendation_service.recommendations(mock_user)

        mock_rating_repository.user_ratings.assert_called_once_with("user-123")
        recommendation_service._personalized_recommendations.assert_called_once_with(
            mock_user, mock_ratings
        )

    def test_recommendations_no_user(
        self,
        recommendation_service: MovieRecommendationService,
    ):
        """Test the main recommendations() method without a user."""
        recommendation_service._popular_movies = MagicMock()
        recommendation_service.recommendations(None)
        recommendation_service._popular_movies.assert_called_once()

    def test_recommendations_exception(
        self,
        recommendation_service: MovieRecommendationService,
        mock_rating_repository: MagicMock,
    ):
        """Test error handling in the recommendations() method."""
        mock_user = MagicMock()
        mock_user.user_id = "user-123"
        mock_rating_repository.user_ratings.side_effect = Exception("Connection Error")

        with patch(
            "app.services.movie.movie_recommendation_services.logger.error"
        ) as mock_logger:
            result = recommendation_service.recommendations(mock_user)

            assert result is None
            mock_logger.assert_called_once_with(
                "Error while fetching recommendations: Connection Error"
            )
