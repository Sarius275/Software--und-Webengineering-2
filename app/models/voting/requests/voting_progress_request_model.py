import uuid


class VotingProgressRequestModel:
    """Request model for getting voting progress"""

    def __init__(self, voting_id: uuid):
        self.voting_id = voting_id
