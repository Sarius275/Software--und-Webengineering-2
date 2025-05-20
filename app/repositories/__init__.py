from app.repositories.database_connection import DatabaseConnection, default_connection
from app.repositories.database_connector import DatabaseConnector, Base
from app.repositories.repository import Repository

__all__ = [
    "Base",
    "Repository",
    "DatabaseConnection",
    "DatabaseConnector",
    "db_connector",
    "user_repo",
    "movie_repo",
]

from app.repositories.user_repository import UserRepository
from app.repositories.movie_repository import MovieRepository
from app.services.movie import tmdb_interface

_db_connector = None
_user_repository = None
_movie_repository = None


def db_connector() -> DatabaseConnector | None:
    global _db_connector
    if _db_connector is None:
        _db_connector = DatabaseConnector(default_connection())
    return _db_connector


def user_repo() -> UserRepository | None:
    global _user_repository
    if _user_repository is None:
        _user_repository = UserRepository(db_connector())
    return _user_repository


def movie_repo() -> MovieRepository | None:
    global _movie_repository
    if _movie_repository is None:
        _movie_repository = MovieRepository(db_connector(), tmdb_interface())
    return _movie_repository
