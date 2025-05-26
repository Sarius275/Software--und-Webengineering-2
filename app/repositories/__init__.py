from app.repositories.database_connection import DatabaseConnection, default_connection
from app.repositories.database_connector import DatabaseConnector, Base
from app.repositories.repository import Repository

# Export only the essential base classes and functions
__all__ = [
    "Base",
    "Repository",
    "DatabaseConnection",
    "DatabaseConnector",
    "db_connector",
    "user_repo",
    "movie_repo",
    "movie_rating_repo",
    "voting_repo",
]

# Global variables for singleton instances
_db_connector = None
_user_repository = None
_movie_repository = None
_movie_rating_repository = None
_voting_repository = None


# Lazy functions for initializing repositories as needed
def db_connector() -> DatabaseConnector:
    """Get the database connector singleton instance"""
    global _db_connector
    if _db_connector is None:
        _db_connector = DatabaseConnector(default_connection())
    return _db_connector


def user_repo():
    """Get the user repository singleton instance"""
    global _user_repository
    if _user_repository is None:
        # Lazy import to avoid circular dependency
        from app.repositories.user_repository import UserRepository

        _user_repository = UserRepository(db_connector())
    return _user_repository


def movie_repo():
    """Get the movie repository singleton instance"""
    global _movie_repository
    if _movie_repository is None:
        # Lazy import to avoid circular dependency
        from app.repositories.movie_repository import MovieRepository
        from app.services.movie import tmdb_interface

        _movie_repository = MovieRepository(db_connector(), tmdb_interface())
    return _movie_repository


def movie_rating_repo():
    """Get the movie rating repository singleton instance"""
    global _movie_rating_repository
    if _movie_rating_repository is None:
        # Lazy import to avoid circular dependency
        from app.repositories.movie_rating_repository import MovieRatingRepository

        _movie_rating_repository = MovieRatingRepository(db_connector())
    return _movie_rating_repository


def voting_repo():
    """Get the voting repository singleton instance"""
    global _voting_repository
    if _voting_repository is None:
        # Lazy import to avoid circular dependency
        from app.repositories.voting_repository import VotingRepository

        _voting_repository = VotingRepository(db_connector())
    return _voting_repository
