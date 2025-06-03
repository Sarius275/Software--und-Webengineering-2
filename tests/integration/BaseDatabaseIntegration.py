import pytest
from sqlalchemy.orm import sessionmaker

from app.models import Base
from app.repositories import db_connector


class BaseDatabaseIntegration:
    def __init__(self):
        self.connector = None
        self.SessionLocal = None

    @pytest.fixture(scope="function", autouse=True)
    def manage_database_state(self):
        self.connector = db_connector()

        if not self.connector.engine:
            self.connector.connect()

        self.connector.create_tables()

        self.SessionLocal = sessionmaker(
            autoflush=False, autocommit=False, bind=self.connector.engine
        )

        yield

        Base.metadata.drop_all(self.connector.engine)

    @pytest.fixture
    def db_session(self):
        session = self.SessionLocal()
        try:
            yield session
        finally:
            session.close()

    @pytest.fixture
    def user_repository(self):
        from app.repositories import user_repo

        return user_repo()
