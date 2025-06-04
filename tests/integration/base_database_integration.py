from unittest.mock import MagicMock

import pytest
from sqlalchemy.orm import sessionmaker

from app.models import Base
from app.repositories import db_connector
from app.services.movie.tmdb_service import TMDBInterface


class BaseDatabaseIntegration:
    connector = None
    SessionLocal = None

    @pytest.fixture(scope="class", autouse=True)
    def setup_database(self, request):
        """Define the database connector"""

        cls = request.cls
        cls.connector = db_connector()

        if not cls.connector.engine:
            cls.connector.connect()

        cls.connector.create_tables()
        cls.SessionLocal = sessionmaker(
            autoflush=False, autocommit=False, bind=cls.connector.engine
        )

        yield

        Base.metadata.drop_all(cls.connector.engine)

    @pytest.fixture(scope="class")
    def db_session(self, request):
        """Define the default database session"""

        cls = request.cls
        session = cls.SessionLocal()
        yield session
        session.close()

    @pytest.fixture(scope="class")
    def user_repository(self):
        """Define the default user repository"""

        from app.repositories import user_repo

        return user_repo()

    @pytest.fixture(scope="class")
    def movie_repository(self):
        """Define the default movie repository"""

        from app.repositories import movie_repo

        return movie_repo()

    @pytest.fixture(scope="function")
    def mock_movie_api(self):
        """"""
        mock_api = MagicMock(spec=TMDBInterface)
        mock_api.search_movies.return_value = []  # Leere Liste als Default-Rückgabewert
        mock_api.movie_details.return_value = None
        mock_api.popular_movies.return_value = []
        return mock_api

    @pytest.fixture(scope="function")
    def movie_repository_with_mock(self, mock_movie_api):
        """"""
        from app.repositories import movie_repo

        repo = movie_repo()
        repo.movie_api = mock_movie_api
        return repo
