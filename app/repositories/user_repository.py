import uuid
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.user.requests import (
    UserCreateRequestModel,
    UserRequestModel,
    UserChangePasswordRequestModel,
)
from app.models.user.responses.user_response_model import UserResponseModel
from app.repositories import DatabaseConnector

from loguru import logger


class UserRepository:
    """Class to manage the users in the database"""

    def __init__(self, database: DatabaseConnector):
        self.database = database

    def create_user(
        self, request_model: UserCreateRequestModel
    ) -> UserResponseModel | None:
        """
        Create a new user

        Args:
             request_model (UserCreateRequestModel):
        Returns:
             UserResponseModel: The created user as a response model, or None if an error occurs.
        """

        try:
            with Session(self.database.engine) as session:
                user = User(
                    username=request_model.username,
                    email=request_model.email,
                    password=request_model.password,
                )

                session.add(user)
                session.commit()

                return UserResponseModel(user.user_id, user.username)
        except Exception as exception:
            logger.error(f"An error occurred when creating a new user!\n\n{exception}")
            return None

    def user(self, user_id: uuid) -> User | None:
        pass

    def user_with_request_model(
        self, request_model: UserRequestModel
    ) -> UserResponseModel | None:
        pass

    def change_password(self, request_model: UserChangePasswordRequestModel) -> bool:
        pass

    def change_username(self, request_model: UserChangePasswordRequestModel) -> bool:
        pass

    def is_username_already_used(self, username: str) -> bool:
        pass

    def is_email_already_used(self, email: str) -> bool:
        pass
