import pytest

from app.models.user.requests import UserCreateRequestModel
from app.repositories import movie_repo, user_repo
from app.models.movie.movie_rating import MovieRating
from app.models.movie.requests import MovieCreateRequestModel
from app.models.movie.requests.movie_rating_request_model import MovieRatingRequestModel
from tests.integration.base_database_integration import BaseDatabaseIntegration
from app.models.genre.requests import GenreRequestModel
from app.models.streaming_services.requests.streaming_provider_request_model import (
    StreamingProviderRequestModel,
)


@pytest.mark.integration
class TestMovieRatingRepoIntegration(BaseDatabaseIntegration):
    test_movie_id = 42

    @pytest.fixture(scope="class")
    def test_user_id(self):
        """Holds the user ID across tests"""
        return ""

    @pytest.fixture(scope="class")
    def movie_rating_repository(self):
        """Define the movie rating repository"""
        from app.repositories import movie_rating_repo

        return movie_rating_repo()

    @pytest.fixture(scope="class")
    def setup_test_data(self, db_session, test_user_id, request):
        """Create a test user and movie for the tests"""

        user_repository = user_repo()
        movie_repository = movie_repo()

        user_request = UserCreateRequestModel(
            username="test_username",
            email="test@example.com",
            password="password123",
        )
        user = user_repository.create_user(user_request)
        request.cls.test_user_id = user.user_id
        db_session.commit()

        genres = [
            GenreRequestModel(genre_id=11, name="Drama"),
            GenreRequestModel(genre_id=3, name="Action"),
        ]
        streaming_availability = [
            StreamingProviderRequestModel(
                provider_id=4, provider_name="Netflix", logo_path="", display_priority=0
            )
        ]
        movie_request = MovieCreateRequestModel(
            movie_id=self.test_movie_id,
            title="Test Movie",
            description="A movie for testing",
            release_date="01.01.2023",
            runtime=120,
            vote_average=7.5,
            genres=genres,
            poster_path="http://example.com/poster.jpg",
            streaming_availability=streaming_availability,
        )
        movie = movie_repository.create_movie(movie_request)
        db_session.commit()
        return {"user": user, "movie": movie}

    @pytest.fixture(scope="class")
    def initial_rating(self, db_session, movie_rating_repository, setup_test_data):
        """Create an initial rating to test with"""
        request_model = MovieRatingRequestModel(
            user_id=self.test_user_id, movie_id=self.test_movie_id, rating=True
        )
        response = movie_rating_repository.add_rating(request_model)
        db_session.commit()
        return response

    def test_add_rating_and_verify(
        self, db_session, movie_rating_repository, setup_test_data, initial_rating
    ):
        """Test that a rating has been created correctly"""
        assert initial_rating is not None
        assert initial_rating.user_id == self.test_user_id
        assert initial_rating.movie_id == self.test_movie_id
        assert initial_rating.rating is True
        persisted_rating = (
            db_session.query(MovieRating)
            .filter_by(user_id=self.test_user_id, movie_id=self.test_movie_id)
            .first()
        )

        assert persisted_rating is not None
        assert persisted_rating.user_id == self.test_user_id
        assert persisted_rating.movie_id == self.test_movie_id
        assert persisted_rating.rating is True

    def test_update_existing_rating(
        self, db_session, movie_rating_repository, setup_test_data, initial_rating
    ):
        """Test updating an existing rating"""
        request_model = MovieRatingRequestModel(
            user_id=self.test_user_id, movie_id=self.test_movie_id, rating=False
        )

        response = movie_rating_repository.update_rating(request_model)
        db_session.commit()
        assert response is not None
        assert response.user_id == self.test_user_id
        assert response.movie_id == self.test_movie_id
        assert response.rating is False
        persisted_rating = (
            db_session.query(MovieRating)
            .filter_by(user_id=self.test_user_id, movie_id=self.test_movie_id)
            .first()
        )

        assert persisted_rating is not None
        assert persisted_rating.rating is False

    def test_update_nonexistent_rating(self, movie_rating_repository):
        """Test updating a rating that does not exist"""
        request_model = MovieRatingRequestModel(
            user_id="nonexistent_user", movie_id=999, rating=True
        )

        response = movie_rating_repository.update_rating(request_model)
        assert response is None

    def test_get_user_ratings(
        self, movie_rating_repository, setup_test_data, initial_rating
    ):
        """Test retrieving all ratings for a user"""
        ratings = movie_rating_repository.user_ratings(self.test_user_id)
        assert ratings is not None
        assert len(ratings) >= 1
        test_rating = next(
            (r for r in ratings if r.movie_id == self.test_movie_id), None
        )
        assert test_rating is not None
        assert test_rating.user_id == self.test_user_id

    def test_get_movie_ratings(
        self, movie_rating_repository, setup_test_data, initial_rating
    ):
        """Test retrieving all ratings for a movie"""
        ratings = movie_rating_repository.movie_ratings(self.test_movie_id)
        assert ratings is not None
        assert len(ratings) >= 1
        test_rating = next((r for r in ratings if r.user_id == self.test_user_id), None)
        assert test_rating is not None
        assert test_rating.movie_id == self.test_movie_id

    def test_get_specific_rating(
        self, movie_rating_repository, setup_test_data, initial_rating
    ):
        """Test retrieving a specific user's rating for a movie"""
        rating = movie_rating_repository.user_rating_for_movie(
            self.test_user_id, self.test_movie_id
        )
        assert rating is not None
        assert rating.user_id == self.test_user_id
        assert rating.movie_id == self.test_movie_id

    def test_multiple_ratings(
        self, db_session, movie_rating_repository, setup_test_data
    ):
        """Test adding multiple ratings for different movies"""
        movie_repository = movie_repo()

        second_movie_id = 43

        genres = [
            GenreRequestModel(genre_id=5, name="Comedy"),
            GenreRequestModel(genre_id=6, name="Adventure"),
        ]
        streaming_availability = [
            StreamingProviderRequestModel(
                provider_id=2,
                provider_name="Amazon Prime",
                logo_path="",
                display_priority=0,
            )
        ]
        second_movie_request = MovieCreateRequestModel(
            movie_id=second_movie_id,
            title="Another Test Movie",
            description="A second movie for testing",
            release_date="02.01.2023",
            runtime=110,
            vote_average=8.0,
            genres=genres,
            poster_path="http://example.com/another_poster.jpg",
            streaming_availability=streaming_availability,
        )
        movie_repository.create_movie(second_movie_request)
        db_session.commit()
        request_model = MovieRatingRequestModel(
            user_id=self.test_user_id, movie_id=second_movie_id, rating=False
        )

        response = movie_rating_repository.add_rating(request_model)
        assert response is not None
        assert response.user_id == self.test_user_id
        assert response.movie_id == second_movie_id
        assert response.rating is False
        user_ratings = movie_rating_repository.user_ratings(self.test_user_id)
        assert len(user_ratings) >= 2
        first_movie_rating = next(
            (r for r in user_ratings if r.movie_id == self.test_movie_id), None
        )
        second_movie_rating = next(
            (r for r in user_ratings if r.movie_id == second_movie_id), None
        )
        assert first_movie_rating is not None
        assert second_movie_rating is not None
        assert second_movie_rating.rating is False

    def test_add_rating_by_nonexistent_user(self, movie_rating_repository):
        """Test adding a rating by a user that does not exist"""
        request_model = MovieRatingRequestModel(
            user_id="nonexistent_user", movie_id=self.test_movie_id, rating=True
        )

        response = movie_rating_repository.add_rating(request_model)
        assert response is None

    def test_add_rating_for_nonexistent_movie(
        self, movie_rating_repository, setup_test_data
    ):
        """Test adding a rating for a movie that does not exist"""
        request_model = MovieRatingRequestModel(
            user_id=self.test_user_id, movie_id=999, rating=True
        )

        response = movie_rating_repository.add_rating(request_model)
        assert response is None
