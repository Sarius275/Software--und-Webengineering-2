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
        port=int(os.getenv("DB_PORT")),
        database=os.getenv("DB_DATABASE")
    )


class DatabaseConnection:

    def __init__(self, user: str, password: str, host: str, port: int, database: str):
        self.user = user
        self.password = password
        self.host = host
        self.port = port
        self.database = database
