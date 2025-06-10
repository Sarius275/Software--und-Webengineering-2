import uuid


class VotingUpdateEndTimeRequestModel:
    """Request model to update an existing voting"""

    def __init__(self, voting_id: uuid, end_date: str):
        self.voting_id = voting_id

        self.end_date = end_date
