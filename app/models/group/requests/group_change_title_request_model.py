import uuid


class GroupChangeTitleRequestModel:
    def __init__(self, title: str, user_id: uuid, group_id: uuid):
        self.group_id = group_id
        self.user_id = user_id
        self.title = title
