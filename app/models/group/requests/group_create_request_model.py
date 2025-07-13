import uuid


class GroupCreateRequestModel:
    def __init__(self, title: str, user_id: uuid):
        self.title = title
        self.user_id = user_id
