import uuid

from app.models.user import User


class UserResponseModel:
    """The class with the most important user data"""

    def __init__(self, user_id: uuid, username: str, profile_picture: str = None):
        self.user_id = user_id
        self.username = username
        self.profile_picture = profile_picture

    @staticmethod
    def convert(user: User) -> "UserResponseModel":
        if user is None:
            return None
        return UserResponseModel(user.user_id, user.username, user.profile_picture)
