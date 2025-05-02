from app.repositories.base import Base
from app.repositories.database_connection import DatabaseConnection
import sqlalchemy as alc
from loguru import logger


class DatabaseConnector:
    """Class to handle the connection to mariadb"""

    # Define the engine connector
    engine = None

    def __init__(self, connection: DatabaseConnection):
        self.connection = connection

    # engine = sqlalchemy.create_engine("mariadb+mariadbconnector://app_user:Password123!@127.0.0.1:3306/company")
    def connect(self):
        """
        Begin the mariadb connection
        """
        try:
            self.engine = alc.create_engine(
                f"mariadb+mariadbconnector"
                f"://{self.connection.user}"
                f":{self.connection.password}"
                f"@{self.connection.host}"
                f"/{self.connection.database}"
            )
            self.engine.connect()
            logger.info("Connection to database established")
        except Exception as exception:
            logger.error(
                f"Please check your .env configuration and that the database is running"
                f"\n\n{exception}"
            )

    def create_tables(self):
        """
        Create all tables in the database
        """

        try:
            Base.metadata.create_all(self.engine)
        except Exception as exception:
            logger.error(f"An error has occurred while creating the tables!{exception}")
