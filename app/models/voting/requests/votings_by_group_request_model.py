import uuid


class VotingsByGroupRequestModel:
    def __init__(self, group_id: uuid.UUID):
        self.group_id = group_id
