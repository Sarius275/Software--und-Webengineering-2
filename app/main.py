import time

from app.models.requests.user_create_request_model import UserCreateRequestModel
from app.repository.database_connection import default_connection
from app.repository.database_connector import DatabaseConnector
from app.repository.user_repository import UserRepository

# Temporary main method for testing
if __name__ == "__main__":
    connector = DatabaseConnector(connection=default_connection())
    connector.connect()
    connector.create_tables()

    user_repository = UserRepository(database=connector)
    user_repository.create_user(
        request_model=UserCreateRequestModel(
            username="test", email="test@gmail.com", password="test123"
        )
    )

    print("Server is running...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Server will be stopped...")
