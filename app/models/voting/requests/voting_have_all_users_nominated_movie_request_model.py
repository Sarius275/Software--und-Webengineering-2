import uuid


class HaveAllUsersNominatedRequestModel:
    """Request model for checking if all users have nominated"""

    def __init__(self, voting_id: uuid):
        self.voting_id = voting_id
