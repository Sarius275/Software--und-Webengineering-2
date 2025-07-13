import uuid

from flask_bcrypt import check_password_hash
from sqlalchemy.orm import Session, selectinload

from app.models import User, Group
from app.models.user.requests import (
    UserCreateRequestModel,
    UserRequestModel,
    UserChangePasswordRequestModel,
    UserDeleteRequestModel,
    UserChangeUsernameRequestModel,
    UserLoginRequestModel,
    UserChangeProfilePictureRequestModel,
)
from app.models.user.responses import UserResponseModel
from app.repositories import DatabaseConnector, Repository
from app.utils.enums import ProfilePicture

from loguru import logger


def __default_error_message__(message: str, exception: Exception):
    logger.error(f"{message}\n\n{exception}")


class UserRepository(Repository):
    """Class to manage the users in the database"""

    _instance = None

    def __new__(cls, database: DatabaseConnector):
        if cls._instance is None:
            cls._instance = super(UserRepository, cls).__new__(cls)
            cls._instance.__init__(database=database)
        return cls._instance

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

        logger.info(f"Create user request with email {request_model.email}")

        user = User(
            username=request_model.username,
            email=request_model.email,
            password=request_model.password,
        )

        session.add(user)
        session.commit()
        logger.info(f"Create user with email {request_model.email} successful")

        return UserResponseModel(user.user_id, user.username, user.profile_picture)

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
            User: The user model, or None if an error occurs.
        """
        return (
            session.query(User)
            .options(
                selectinload(User.member_of_groups).joinedload(Group.creator),
                selectinload(User.creator_of_groups).joinedload(Group.creator),
                selectinload(User.member_of_groups).selectinload(Group.members),
                selectinload(User.creator_of_groups).selectinload(Group.members),
            )
            .filter(User.user_id == str(user_id))
            .first()
        )

    def user_with_request_model(
        self, request_model: UserRequestModel
    ) -> UserResponseModel | None:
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

        logger.info(f"Delete user request for user {request_model.user_id}")
        user = self.user(request_model.user_id)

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

        logger.info(
            f"Delete user request for user {request_model.user_id} successful, User deleted!"
        )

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

        logger.info(f"Change password request for user {request_model.user_id}")
        user = self.user(request_model.user_id)
        if user is None:
            logger.warning(
                f"Attention! Change the password of the user {request_model.user_id} failed due to a data inconsistency"
            )
            return False

        if not check_password_hash(user.password, request_model.old_password):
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

        logger.info(
            f"Change password request for user {request_model.user_id} successful, new password set!"
        )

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

        logger.info(f"Change username request for user {request_model.user_id}")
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

        logger.info(
            f"Change username request for user {request_model.user_id} successful, new username set!"
        )

        return True

    @Repository.with_session("An error occurred when the user logged in")
    def login(
        self, request_model: UserLoginRequestModel, session: Session
    ) -> UserResponseModel | None:
        """
        Method to login in the user

        Args:
            request_model (UserLoginRequestModel): Request model containing the login data
            session (Session): Database session injected by the decorator (not relevant)

        Returns:
            UserResponseModel: The user response model if the login was successful, None otherwise
        """
        logger.info(f"Login try with email {request_model.email}")
        user = session.query(User).filter_by(email=request_model.email).first()

        if user is None:
            logger.error(
                f"No user was found during login attempts. Entered email: {request_model.email}"
            )
            return None

        if check_password_hash(user.password, request_model.password):
            logger.info(f"Login for email: {request_model.email} successful")
            return UserResponseModel.convert(user)
        logger.error(
            f"Wrong password during login attempts. Entered email: {request_model.email}"
        )
        return None

    @Repository.with_session(
        "An error occurred while changing the profile picture",
        exception_return_value=False,
    )
    def change_profile_picture(
        self, request_model: UserChangeProfilePictureRequestModel, session: Session
    ) -> bool:
        """
        Change the profile picture of a user

        Args:
            request_model (UserChangeProfilePictureRequestModel): Request model containing the profile picture data
            session (Session): Database session injected by the decorator (not relevant)
        Returns:
            bool: True when the profile picture was successfully changed
        """

        logger.info(f"Change profile picture request for user {request_model.user_id}")
        user = self.user(request_model.user_id)

        if user is None:
            logger.warning(
                f"Attention! Change the profile picture of the user {request_model.user_id} failed due to a data inconsistency"
            )
            return False

        if not ProfilePicture.is_valid_picture(request_model.profile_picture):
            logger.warning(
                f"Attention! Change the profile picture of the user {request_model.user_id} failed because the provided picture '{request_model.profile_picture}' is not valid"
            )
            return False

        user.profile_picture = request_model.profile_picture
        session.add(user)
        session.commit()

        logger.info(
            f"Change profile picture request for user {request_model.user_id} successful, new profile picture set!"
        )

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
