from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.models.movie import Movie
from app.models.movie.requests import MovieCreateRequestModel
from app.models.movie.responses import MovieResponseModel
from app.repositories import DatabaseConnector
from app.repositories.movie_repository import (
    MovieRepository,
    request_model_from_random_json,
)


class TestMovieRepository:
    @pytest.fixture
    def mock_db(self) -> MagicMock:
        """Mock the database connector"""
        mock_db = MagicMock(spec=DatabaseConnector)
        mock_db.engine = MagicMock()
        return mock_db

    @pytest.fixture
    def mock_movie_api(self) -> MagicMock:
        return MagicMock()

    @pytest.fixture
    def movie_repository(
        self, mock_db: MagicMock, mock_movie_api: MagicMock
    ) -> MovieRepository:
        """
        Mock the movie repositories

        Args:
            mock_db: MagicMock
            mock_movie_api: MagicMock
        Returns:
            MovieRepository
        """
        return MovieRepository(mock_db, mock_movie_api)

    @pytest.fixture
    def movie_create_request(self) -> MovieCreateRequestModel:
        return request_model_from_random_json()

    def test_create_movie_success(
        self,
        movie_repository: MovieRepository,
        movie_create_request: MovieCreateRequestModel,
    ):
        """Test if a movie can be successful created"""
        mock_session = MagicMock()

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch("app.repositories.movie_repository.Movie") as mock_movie_class:
                mock_movie = MagicMock(spec=Movie)
                mock_movie.id = movie_create_request.movie_id
                mock_movie.title = movie_create_request.title
                mock_movie.description = movie_create_request.description
                mock_movie.streaming_availability = []
                mock_movie_class.return_value = mock_movie

                result = movie_repository.create_movie(movie_create_request)

                mock_movie_class.assert_called_once_with(
                    id=movie_create_request.movie_id,
                    title=movie_create_request.title,
                    description=movie_create_request.description,
                    release_date=datetime.strptime(
                        movie_create_request.release_date, "%Y-%m-%d"
                    ).date(),
                    poster_path=movie_create_request.poster_path,
                    runtime=movie_create_request.runtime,
                    vote_average=movie_create_request.vote_average,
                )

                mock_session.add.assert_called_once_with(mock_movie)
                mock_session.commit.assert_called_once()

                assert isinstance(result, MovieResponseModel)
                assert result.movie_id == movie_create_request.movie_id
                assert result.title == movie_create_request.title
                assert result.description == movie_create_request.description

    def test_create_movie_exception(
        self,
        movie_repository: MovieRepository,
        movie_create_request: MovieCreateRequestModel,
    ):
        """Test if the exception in the movie creates function works"""
        mock_session = MagicMock()

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.commit.side_effect = SQLAlchemyError("Test exception")

            with patch("app.repositories.movie_repository.Movie") as mock_movie_class:
                mock_movie = MagicMock(spec=Movie)
                mock_movie_class.return_value = mock_movie

                with patch(
                    "app.repositories.repository.__default_error_message__"
                ) as mock_error_log:
                    result = movie_repository.create_movie(movie_create_request)

                    mock_session.add.assert_called_once_with(mock_movie)
                    mock_error_log.assert_called_once()
                    assert result is None
