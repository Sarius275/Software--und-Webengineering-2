import uuid


class GroupMemberLeaveRequestModel:
    def __init__(self, user_id: uuid, group_id: uuid):
        self.user_id = user_id
        self.group_id = group_id
