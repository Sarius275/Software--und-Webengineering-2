import uuid
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.user.requests import (
    UserCreateRequestModel,
    UserRequestModel,
    UserChangePasswordRequestModel,
    UserDeleteRequestModel,
    UserChangeUsernameRequestModel,
)
from app.models.user.responses.user_response_model import UserResponseModel
from app.repositories import DatabaseConnector, Repository

from loguru import logger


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
             session (Session): Database session injected by the decorator (not relevant)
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
            session (Session): Database session injected by the decorator (not relevant)
        Returns:
            User: The created user as a user object, or None if an error occurs.
        """
        return session.get(User, user_id)

    def user_with_request_model(
        self, request_model: UserRequestModel
    ) -> UserResponseModel | None:
        """
        Get a user by his uuid

        Args:
            request_model (UserRequestModel): the request model for the user
        Returns:
            UserResponseModel: The created user as a response model, or None if an error occurs.
        """
        return UserResponseModel.convert(self.user(request_model.user_id))

    @Repository.with_session(
        "An error occurred when deleting a user!", exception_return_value=False
    )
    def delete_user(
        self, request_model: UserDeleteRequestModel, session: Session
    ) -> bool:
        """
        Delete a user

        Args:
             request_model (UserDeleteRequestModel): Request model containing user data
             session (Session): Database session injected by the decorator (not relevant)
        Returns:
            bool: True when the user is successfully deleted
        """

        user = self.user(
            request_model.user_id
        )  # replace maybe later with the user_with_request_model

        if user is None:
            logger.warning(
                f"Attention! Deletion of the user {request_model.user_id} failed due to a data inconsistency"
            )
            return False

        if user.email != request_model.email:
            logger.warning(
                f"Attention! Deletion of the user {request_model.user_id} failed due to a data inconsistency"
                f"\n\nExcepted Value: {request_model.email} | Value: {user.email}"
            )
            return False

        session.delete(user)
        session.commit()
        return True

    @Repository.with_session(
        "An error occurred while changing the password", exception_return_value=False
    )
    def change_password(
        self, request_model: UserChangePasswordRequestModel, session: Session
    ) -> bool:
        """
        Change the password of a user

        Args:
            request_model (UserChangePasswordRequestModel): Request model containing the change password data
            session (Session): Database session injected by the decorator (not relevant)
        Returns:
            bool: True when the password was successfully changed
        """

        user = self.user(request_model.user_id)
        if user is None:
            logger.warning(
                f"Attention! Change the password of the user {request_model.user_id} failed due to a data inconsistency"
            )
            return False

        if user.password != request_model.old_password:
            logger.warning(
                f"Attention! Change the password of the user {request_model.user_id} failed because the old password does not match"
            )
            return False

        if request_model.old_password == request_model.new_password:
            logger.warning(
                f"Attention! Change the password of the user {request_model.user_id} failed "
                f"because the old password and the new password are the same"
            )
            return False

        user.password = request_model.new_password
        session.add(user)
        session.commit()
        return True

    @Repository.with_session(
        "An error occurred while changing the username", exception_return_value=False
    )
    def change_username(
        self, request_model: UserChangeUsernameRequestModel, session: Session
    ) -> bool:
        """
        Change the username of a user

        Args:
            request_model (UserChangeUsernameRequestModel): Request model containing the change username data
            session (Session): Database session injected by the decorator (not relevant)
        Returns:
            bool: True when the username was successfully changed
        """

        user = self.user(request_model.user_id)
        if user is None:
            logger.warning(
                f"Attention! Change the username of the user {request_model.user_id} failed due to a data inconsistency"
            )
            return False

        if self.is_username_already_used(request_model.new_username):
            logger.warning(
                f"Attention! Change the username of the user {request_model.user_id} failed because the new username is already taken!"
            )
            return False

        user.username = request_model.new_username
        session.add(user)
        session.commit()
        return True

    @Repository.with_session(
        "An error occurred while checking whether the username already exists",
        exception_return_value=False,
    )
    def is_username_already_used(self, username: str, session: Session) -> bool:
        """
        Change the username of a user

        Args:
            username (str): The username to be checked
            session (Session): Database session injected by the decorator (not relevant)
        Returns:
            bool: True when the username is already taken
        """

        return session.query(User).filter_by(username=username).first() is not None

    @Repository.with_session(
        "An error occurred while checking whether the email already exists",
        exception_return_value=False,
    )
    def is_email_already_used(self, email: str, session: Session) -> bool:
        """
        Change the username of a user

        Args:
            email (str): The email to be checked
            session (Session): Database session injected by the decorator (not relevant)
        Returns:
            bool: True when the email is already taken
        """

        return session.query(User).filter_by(email=email).first() is not None
