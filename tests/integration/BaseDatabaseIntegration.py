import pytest
from sqlalchemy.orm import sessionmaker

from app.models import Base
from app.repositories import db_connector


class BaseDatabaseIntegration:
    connector = None
    SessionLocal = None

    @pytest.fixture(scope="class", autouse=True)
    def setup_database(self, request):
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
        cls = request.cls
        session = cls.SessionLocal()
        yield session
        session.close()

    @pytest.fixture(scope="class")
    def user_repository(self):
        from app.repositories import user_repo

        return user_repo()
