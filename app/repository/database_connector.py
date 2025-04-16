from app.repository.database_connection import DatabaseConnection
import sqlalchemy as alc

class DatabaseConnector:
    """Class to handle the connection to mariadb"""

    def __init__(self, connection: DatabaseConnection):
        self.connection = connection

    #engine = sqlalchemy.create_engine("mariadb+mariadbconnector://app_user:Password123!@127.0.0.1:3306/company")
    def connect(self):
        """
        Begin the mariadb connection

        Args:
            # None

        Returns:
            None
        """
        db_connection = alc.create_engine(f"mariadb+mariadbconnector"
                          f"://{self.connection.user}"
                          f":{self.connection.password}"
                          f"@{self.connection.host}"
                          f"/{self.connection.database}")
        db_connection.connect()
        print("Connection to database established")