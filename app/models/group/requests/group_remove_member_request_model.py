import uuid


class GroupRemoveMemberRequestModel:
    def __init__(self, user_id: uuid, remover_id: uuid, group_id: uuid):
        self.user_id = user_id
        self.remover_id = remover_id
        self.group_id = group_id
