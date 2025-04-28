import uuid


class UserResponseModel:
    """The class with the most important user data"""

    def __init__(self, userId: uuid, username: str):
        self.userId = userId
        self.username = username
