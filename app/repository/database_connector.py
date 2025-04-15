from app.repository.database_connection import DatabaseConnection
import sqlalchemy as alc

engine:alc.engine.Engine | None = None

class DatabaseConnector:
    def __init__(self, connection: DatabaseConnection):
        self.connection = connection

#engine = sqlalchemy.create_engine("mariadb+mariadbconnector://app_user:Password123!@127.0.0.1:3306/company")

    def connect(self):
        engine = alc.create_engine(f"mariadb+mariadbconnector"
                          f"://{self.connection.user}"
                          f":{self.connection.password}"
                          f"@{self.connection.host}"
                          f":{self.connection.port}"
                          f"/{self.connection.database}")