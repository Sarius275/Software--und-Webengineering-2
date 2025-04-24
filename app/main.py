import time

from app import create_app
from app.models.requests.user_create_request_model import UserCreateRequestModel
from app.repository import UserRepository, DatabaseConnector
from app.repository.database_connection import default_connection
from app.utils import setup_logging

app = create_app()

# Temporary main method for testing
if __name__ == "__main__":
    logger = setup_logging(app_name="movie-matcher")
    connector = DatabaseConnector(connection=default_connection())
    connector.connect()
    connector.create_tables()

    user_repository = UserRepository(database=connector)
    user_repository.create_user(
        request_model=UserCreateRequestModel(
            username="test", email="test@gmail.com", password="test123"
        )
    )

    app.run(host="0.0.0.0", debug=True)
    logger.info("Server is running...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Server will be stopped")
