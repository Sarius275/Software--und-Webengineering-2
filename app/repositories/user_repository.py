import uuid
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.user.requests import (
    UserCreateRequestModel,
    UserRequestModel,
    UserChangePasswordRequestModel,
    UserDeleteRequestModel,
)
from app.models.user.responses.user_response_model import UserResponseModel
from app.repositories import DatabaseConnector, Repository

from loguru import logger


def __default_error_message__(message: str, exception: Exception):
    logger.error(f"{message}\n\n{exception}")


class UserRepository(Repository):
    """Class to manage the users in the database"""

    def __init__(self, database: DatabaseConnector):
        super().__init__(database)

    @Repository.with_session(
        error_message="An error occurred when creating a new user!"
    )
    def create_user(
        self, request_model: UserCreateRequestModel, session: Session
    ) -> UserResponseModel | None:
        """
        Create a new user

        Args:
             request_model (UserCreateRequestModel): Request model containing user data
             session (Session): Database session injected by the decorator
        Returns:
             UserResponseModel: The created user as a response model, or None if an error occurs.
        """

        user = User(
            username=request_model.username,
            email=request_model.email,
            password=request_model.password,
        )

        session.add(user)
        session.commit()

        return UserResponseModel(user.user_id, user.username)

    @Repository.with_session(
        error_message="An error occurred when try to get the user!"
    )
    def user(self, user_id: uuid, session: Session) -> User | None:
        """
        Get a user by his uuid

        Args:
            user_id (uuid): uuid from the user
            session (Session): Database session injected by the decorator
        Returns:
            UserResponseModel: The created user as a response model, or None if an error occurs.
        """
        return session.get(User, user_id)

    def user_with_request_model(
        self, request_model: UserRequestModel
    ) -> UserResponseModel | None:
        pass

    @Repository.with_session(
        "An error occurred when deleting a user!", exception_return_value=False
    )
    def delete_user(
        self, request_model: UserDeleteRequestModel, session: Session
    ) -> bool:
        """
        Delete a user

        Args:
             request_model (UserCreateRequestModel): Request model containing user data
             session (Session): Database session injected by the decorator
        Returns:
            bool: True when the user is successfully deleted
        """

        user = self.user(
            request_model.user_id
        )  # replace maybe later with the user_with_request_model
        if user is not User or user.email != request_model.email:
            logger.warning(
                f"Attention! Deletion of the user {request_model.user_id} failed due to a data inconsistency"
                f"\n\nExcepted Value: {request_model.email} | Value: {user.email}"
            )
            return False

        session.delete(user)
        session.commit()
        return True

    def change_password(self, request_model: UserChangePasswordRequestModel) -> bool:
        pass

    def change_username(self, request_model: UserChangePasswordRequestModel) -> bool:
        pass

    def is_username_already_used(self, username: str) -> bool:
        pass

    def is_email_already_used(self, email: str) -> bool:
        pass
