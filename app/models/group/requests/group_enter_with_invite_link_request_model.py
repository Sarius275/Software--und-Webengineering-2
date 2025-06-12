import uuid


class GroupEnterWithInviteRequestModel:
    def __init__(self, token: str, user_id: uuid):
        self.token = token
        self.user_id = user_id
