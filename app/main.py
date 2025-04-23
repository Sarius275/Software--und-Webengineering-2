import time

from app.repository.database_connection import default_connection
from app.repository.database_connector import DatabaseConnector
from app.utils import setup_logging

# Temporary main method for testing
if __name__ == "__main__":
    logger = setup_logging(app_name="movie-matcher")
    connector = DatabaseConnector(connection=default_connection())
    connector.connect()

    logger.info("Server is running...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Server will be stopped")
