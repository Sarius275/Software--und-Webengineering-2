import uuid


class UserHasNominatedRequestModel:
    """Request model for checking if user has nominated"""

    def __init__(self, voting_id: uuid, user_id: uuid):
        self.voting_id = voting_id
        self.user_id = user_id
