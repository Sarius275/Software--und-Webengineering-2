import uuid


class GroupDeleteRequestModel:
    def __init__(self, group_id: uuid, user_id: uuid):
        self.group_id = group_id
        self.user_id = user_id
