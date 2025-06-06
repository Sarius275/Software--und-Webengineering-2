from app.repositories.base import Base
from app.config import settings
import sqlalchemy as alc
from loguru import logger


class DatabaseConnector:
    """Class to handle the connection to the database"""

    _instance = None
    _engine = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnector, cls).__new__(cls)
            cls._instance.__init__()
        return cls._instance

    def __init__(self):
        pass

    @property
    def engine(self):
        if self._engine is None:
            self.connect()
        return self._engine

    def connect(self):
        """
        Begin the database connection using settings.
        """
        try:
            engine_url = settings.SQLALCHEMY_DATABASE_URI
            self._engine = alc.create_engine(engine_url)
            with self._engine.connect():
                logger.info(
                    f"Connection to database established: {self._engine.url.drivername}"
                )
                if settings.DEV_MODE:
                    logger.info(
                        f"Running in development mode with SQLite at {engine_url}."
                    )
                    Base.metadata.create_all(self._engine)
                    logger.info("Tables created for SQLite.")
                else:
                    logger.info("Running in production mode with MariaDB.")
        except Exception as exception:
            logger.error(
                "Failed to connect to the database. Please check your .env configuration and ensure the database is running."
                f"\n\n{exception}"
            )
            self._engine = None

    def create_tables(self):
        """
        Create all tables in the database.
        """
        try:
            if self.engine:
                logger.info("Creating database tables...")
                Base.metadata.create_all(self.engine)
                logger.info("Database tables created successfully.")
        except Exception as exception:
            logger.error(
                f"An error has occurred while creating the tables! {exception}"
            )
