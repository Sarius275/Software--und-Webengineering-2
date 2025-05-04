import uuid


class UserDeleteRequestModel:
    def __init__(self, user_id: uuid, email: str):
        self.user_id = user_id
        self.email = email
