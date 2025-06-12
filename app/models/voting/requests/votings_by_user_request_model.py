import uuid


class VotingsByUserRequestModel:
    def __init__(self, user_id: uuid.UUID):
        self.user_id = user_id
