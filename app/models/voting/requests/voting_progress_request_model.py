import uuid


class VotingProgressRequestModel:
    def __init__(self, voting_id: uuid):
        self.voting_id = voting_id
