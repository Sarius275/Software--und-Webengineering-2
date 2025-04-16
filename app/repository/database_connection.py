import os


def default_connection() -> 'DatabaseConnection':
    """
    Returns the default database connection
    values from the .env file

    Args:
        # None

    Returns:
        DatabaseConnection
    """

    return DatabaseConnection(
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_DATABASE")
    )


class DatabaseConnection:
    """Class to define a connection for the mariadb (for general use the default_connection)"""

    def __init__(self, user: str, password: str, host: str, database: str):
        self.user = user
        self.password = password
        self.host = host
        self.database = database

