from app.repositories.database_connection import DatabaseConnection, default_connection
from app.repositories.database_connector import DatabaseConnector, Base
from app.repositories.repository import Repository

# Export only the essential base classes and functions
__all__ = [
    "Base",
    "Repository",
    "DatabaseConnection",
    "DatabaseConnector",
]

# Global variables for singleton instances
_db_connector = None
_user_repository = None
_movie_repository = None


# Lazy functions for initializing repositories as needed
def get_db_connector():
    """Get the database connector singleton instance"""
    global _db_connector
    if _db_connector is None:
        _db_connector = DatabaseConnector(default_connection())
    return _db_connector


def get_user_repository():
    """Get the user repository singleton instance"""
    global _user_repository
    if _user_repository is None:
        # Import here to avoid circular imports
        from app.repositories.user_repository import UserRepository

        _user_repository = UserRepository(database=get_db_connector())
    return _user_repository


def get_movie_repository():
    """Get the movie repository singleton instance"""
    global _movie_repository
    if _movie_repository is None:
        # Import here to avoid circular imports
        from app.repositories.movie_repository import MovieRepository
        from app.services.movie import TMDBInterface

        _movie_repository = MovieRepository(
            database=get_db_connector(), movie_api=TMDBInterface()
        )
    return _movie_repository
