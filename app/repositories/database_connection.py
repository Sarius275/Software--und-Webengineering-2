from app.config import settings


class DatabaseConnection:
    """Class to define a connection for the mariadb (for general use the default_connection)"""

    def __init__(self, user: str, password: str, host: str, database: str):
        self.user = user
        self.password = password
        self.host = host
        self.database = database


def default_connection() -> DatabaseConnection:
    """
    Returns the default database connection
    values from the .env file

    Args:
        # None

    Returns:
        DatabaseConnection
    """

    return DatabaseConnection(
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        database=settings.DB_DATABASE,
    )
