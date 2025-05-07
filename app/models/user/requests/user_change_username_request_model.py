import uuid


class UserChangeUsernameRequestModel:
    def __init__(self, user_id: uuid, new_username: str):
        self.user_id = user_id
        self.new_username = new_username
