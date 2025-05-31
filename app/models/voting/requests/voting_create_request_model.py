import uuid


class VotingCreateRequestModel:
    """Request model to create a new voting"""

    def __init__(self, voting_id: uuid, start_date: str, end_date: str):
        self.voting_id = voting_id
        self.start_date = start_date
        self.end_date = end_date
