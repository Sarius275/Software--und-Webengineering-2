import pytest

from app.models import Movie
from app.repositories.movie_repository import request_model_from_random_json
from tests.integration.base_database_integration import BaseDatabaseIntegration


@pytest.mark.integration
class TestMovieRepoIntegration(BaseDatabaseIntegration):
    @pytest.fixture(scope="class")
    def created_movie(self, db_session, movie_repository):
        """Create a test movie"""
        request_model = request_model_from_random_json()
        response_model = movie_repository.create_movie(request_model=request_model)
        db_session.commit()
        return response_model

    def test_verify_movie(self, db_session, movie_repository, created_movie):
        """Test if the raw data are the same as the response model"""

        persisted_movie = (
            db_session.query(Movie).filter_by(id=created_movie.movie_id).first()
        )

        assert persisted_movie is not None
        assert persisted_movie.title == created_movie.title
        assert persisted_movie.release_date == created_movie.release_date
        assert persisted_movie.movie_id == created_movie.movie_id
