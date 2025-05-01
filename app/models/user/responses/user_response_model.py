import uuid

from app.models.user import User


class UserResponseModel:
    """The class with the most important user data"""

    def __init__(self, user_id: uuid, username: str):
        self.user_id = user_id
        self.username = username

    @staticmethod
    def convert(user: User) -> "UserResponseModel":
        return UserResponseModel(user.user_id, user.username)
