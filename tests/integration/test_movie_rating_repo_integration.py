import pytest

from app.models.user.requests import UserCreateRequestModel
from app.repositories import movie_repo, user_repo
from app.models.movie.movie_rating import MovieRating
from app.models.movie.requests import MovieCreateRequestModel
from app.models.movie.requests.movie_rating_request_model import MovieRatingRequestModel
from tests.integration.base_database_integration import BaseDatabaseIntegration


@pytest.mark.integration
class TestMovieRatingRepoIntegration(BaseDatabaseIntegration):
    test_movie_id = 42

    @pytest.fixture(scope="class")
    def test_user_id(self, request):
        """Holds the user ID across tests"""
        if hasattr(request.cls, "test_user_id"):
            return request.cls.test_user_id
        return None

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

        movie_request = MovieCreateRequestModel(
            movie_id=self.test_movie_id,
            title="Test Movie",
            description="A movie for testing",
            release_date="01.01.2023",
            runtime=120,
            vote_average=7.5,
            genres=["Drama", "Action"],
            poster_path="http://example.com/poster.jpg",
            streaming_availability=["Netflix"],
        )
        movie = movie_repository.create_movie(movie_request)
        db_session.commit()
        return {"user": user, "movie": movie}

    @pytest.fixture(scope="class")
    def initial_rating(
        self, db_session, movie_rating_repository, setup_test_data, test_user_id
    ):
        """Create an initial rating to test with"""
        request_model = MovieRatingRequestModel(
            user_id=test_user_id, movie_id=self.test_movie_id, rating=True
        )
        response = movie_rating_repository.add_rating(request_model)
        db_session.commit()
        return response

    def test_add_rating_and_verify(
        self,
        db_session,
        movie_rating_repository,
        setup_test_data,
        initial_rating,
        test_user_id,
    ):
        """Test that a rating has been created correctly"""
        assert initial_rating is not None
        assert initial_rating.user_id == test_user_id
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
        self,
        db_session,
        movie_rating_repository,
        setup_test_data,
        initial_rating,
        test_user_id,
    ):
        """Test updating an existing rating"""
        request_model = MovieRatingRequestModel(
            user_id=test_user_id, movie_id=self.test_movie_id, rating=False
        )

        response = movie_rating_repository.update_rating(request_model)
        db_session.commit()
        assert response is not None
        assert response.user_id == self.test_user_id
        assert response.movie_id == self.test_movie_id
        assert response.rating is False
        persisted_rating = (
            db_session.query(MovieRating)
            .filter_by(user_id=test_user_id, movie_id=self.test_movie_id)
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
        self, movie_rating_repository, setup_test_data, initial_rating, test_user_id
    ):
        """Test retrieving all ratings for a user"""
        ratings = movie_rating_repository.user_ratings(self.test_user_id)
        assert ratings is not None
        assert len(ratings) >= 1
        test_rating = next(
            (r for r in ratings if r.movie_id == self.test_movie_id), None
        )
        assert test_rating is not None
        assert test_rating.user_id == test_user_id

    def test_get_movie_ratings(
        self, movie_rating_repository, setup_test_data, initial_rating, test_user_id
    ):
        """Test retrieving all ratings for a movie"""
        ratings = movie_rating_repository.movie_ratings(self.test_movie_id)
        assert ratings is not None
        assert len(ratings) >= 1
        test_rating = next((r for r in ratings if r.user_id == test_user_id), None)
        assert test_rating is not None
        assert test_rating.movie_id == self.test_movie_id

    def test_get_specific_rating(
        self, movie_rating_repository, setup_test_data, initial_rating, test_user_id
    ):
        """Test retrieving a specific user's rating for a movie"""
        rating = movie_rating_repository.user_rating_for_movie(
            test_user_id, self.test_movie_id
        )
        assert rating is not None
        assert rating.user_id == test_user_id
        assert rating.movie_id == self.test_movie_id

    def test_multiple_ratings(
        self, db_session, movie_rating_repository, setup_test_data, test_user_id
    ):
        """Test adding multiple ratings for different movies"""
        movie_repository = movie_repo()

        second_movie_id = 43

        second_movie_request = MovieCreateRequestModel(
            movie_id=second_movie_id,
            title="Another Test Movie",
            description="A second movie for testing",
            release_date="02.01.2023",
            runtime=110,
            vote_average=8.0,
            genres=["Comedy", "Adventure"],
            poster_path="http://example.com/another_poster.jpg",
            streaming_availability=["Amazon Prime"],
        )
        movie_repository.create_movie(second_movie_request)
        db_session.commit()
        request_model = MovieRatingRequestModel(
            user_id=test_user_id, movie_id=second_movie_id, rating=False
        )

        response = movie_rating_repository.add_rating(request_model)
        assert response is not None
        assert response.user_id == self.test_user_id
        assert response.movie_id == second_movie_id
        assert response.rating is False
        user_ratings = movie_rating_repository.user_ratings(test_user_id)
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
        """Test adding a rating for a movie by a user that does not exist"""
        request_model = MovieRatingRequestModel(
            user_id="nonexistent_user_id", movie_id=self.test_movie_id, rating=True
        )

        response = movie_rating_repository.add_rating(request_model)
        assert response is None

    def test_add_rating_for_nonexistent_movie(
        self, movie_rating_repository, test_user_id
    ):
        """Test adding a rating for a movie that does not exist"""
        nonexistent_movie_id = 9999
        request_model = MovieRatingRequestModel(
            user_id=test_user_id, movie_id=nonexistent_movie_id, rating=True
        )

        response = movie_rating_repository.add_rating(request_model)
        assert response is None
