from functools import wraps
from typing import TypeVar, Callable

from sqlalchemy.orm import Session

from app.repositories import DatabaseConnector

from loguru import logger

T = TypeVar("T")


def __default_error_message__(message: str, exception: Exception):
    logger.error(f"{message}\n\n{exception}")


class Repository:
    """Default session callable"""

    def __init__(self, database: DatabaseConnector):
        self.database = database

    @staticmethod
    def with_session(error_message: str, exception_return_value=None) -> Callable:
        """
        Decorator that creates a session and handles errors

        Args:
            error_message: Exception message
            exception_return_value: Exception return value
        """

        def decorator(func: Callable[..., T]) -> Callable[..., T | None]:
            @wraps(func)
            def wrapper(self: "Repository", *args, **kwargs) -> T | None:
                try:
                    with Session(self.database.engine) as session:
                        kwargs["session"] = session
                        result = func(self, *args, **kwargs)
                        return result
                except Exception as exception:
                    session.rollback()
                    __default_error_message__(error_message, exception)
                    return exception_return_value

            return wrapper

        return decorator
