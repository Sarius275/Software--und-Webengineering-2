from datetime import datetime, timedelta
from unittest.mock import patch

import pytest

from app.models import Movie
from app.models.genre.requests import GenreRequestModel
from app.models.movie.requests import (
    MovieRequestModel,
    MovieSearchRequestModel,
    MovieDeleteRequestModel,
    MovieUpdateRequestModel,
)
from app.models.streaming_services.requests.streaming_provider_request_model import (
    StreamingProviderRequestModel,
)
from app.repositories.movie_repository import request_model_from_random_json
from app.utils import SearchType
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
        assert persisted_movie.id == created_movie.movie_id

    def test_movie_by_id(self, db_session, movie_repository, created_movie):
        """Test to get a movie via his id"""
        request_model = MovieRequestModel(movie_id=created_movie.movie_id)
        response_model = movie_repository.search_movie_by_id(
            request_model=request_model
        )

        assert response_model is not None
        assert response_model.title == created_movie.title
        assert response_model.release_date == created_movie.release_date
        assert response_model.movie_id == created_movie.movie_id

    def test_search_by_title(self, movie_repository, created_movie):
        """Test the search function by title"""
        request_model = MovieSearchRequestModel(
            search_type=SearchType.TITLE, value=created_movie.title
        )
        response_model = movie_repository.search_movies(request_model=request_model)

        assert response_model is not None
        assert len(response_model) > 0
        assert response_model[0].movie_id == created_movie.movie_id

    def test_search_by_genre(self, movie_repository, created_movie):
        """Test the search function by title"""
        request_model = MovieSearchRequestModel(
            search_type=SearchType.GENRE, value=created_movie.genres[0].name
        )
        response_model = movie_repository.search_movies(request_model=request_model)

        assert response_model is not None
        assert len(response_model) > 0
        assert response_model[0].movie_id == created_movie.movie_id

    def test_delete_movie(self, movie_repository, db_session):
        """Test the delete function"""
        request_model = request_model_from_random_json()
        response_model = movie_repository.create_movie(request_model=request_model)
        db_session.commit()

        persisted_movie = (
            db_session.query(Movie).filter_by(id=response_model.movie_id).first()
        )

        assert persisted_movie is not None

        delete_request_model = MovieDeleteRequestModel(movie_id=response_model.movie_id)
        delete_response_model = movie_repository.delete_movie(
            request_model=delete_request_model
        )
        db_session.commit()

        persisted_movie = (
            db_session.query(Movie).filter_by(id=response_model.movie_id).first()
        )

        assert delete_response_model is True
        assert persisted_movie is None

    def test_check_and_update(self, db_session, movie_repository, created_movie):
        """Test the check and update function"""
        movie_in_db = (
            db_session.query(Movie).filter_by(id=created_movie.movie_id).first()
        )
        old_update_time = datetime.now() - timedelta(hours=7)
        movie_in_db.last_update = old_update_time
        old_hash = movie_in_db.hash
        db_session.commit()

        genres = [
            GenreRequestModel(genre_id=genre.id, name=genre.name)
            for genre in created_movie.genres
        ]
        streaming_names = [
            (
                StreamingProviderRequestModel(
                    provider_id=service.provider_id,
                    provider_name=service.provider_name,
                    logo_path=service.logo_path,
                    display_priority=service.display_priority,
                )
                for service in created_movie.streaming_availability
            )
        ]

        updated_title = "New title"
        updated_movie = MovieUpdateRequestModel(
            movie_id=created_movie.movie_id,
            title=updated_title,
            description=created_movie.description,
            release_date=created_movie.release_date.strftime("%Y-%m-%d")
            if hasattr(created_movie.release_date, "strftime")
            else created_movie.release_date,
            poster_path=created_movie.poster_path,
            genres=genres,
            runtime=created_movie.runtime,
            vote_average=created_movie.vote_average,
            streaming_availability=streaming_names,
        )

        with patch.object(
            movie_repository.movie_api, "movie_details", return_value=updated_movie
        ):
            result = movie_repository.check_and_update(movie_id=created_movie.movie_id)

            movie_repository.movie_api.movie_details.assert_called_once_with(
                movie_id=created_movie.movie_id
            )

            assert result is not None
            assert result.title == updated_title

            updated_db_movie = (
                db_session.query(Movie).filter_by(id=created_movie.movie_id).first()
            )
            assert updated_db_movie.title == updated_title
            assert updated_db_movie.hash != old_hash
            assert updated_db_movie.last_update > old_update_time
