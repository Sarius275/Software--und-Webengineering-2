import time

from app.repository.database_connection import default_connection
from app.repository.database_connector import DatabaseConnector

# Temporary main method for testing
if __name__ == "__main__":
    connector = DatabaseConnector(connection=default_connection())
    connector.connect()
    connector.create_tables()

    print("Server is running...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Server will be stopped...")
