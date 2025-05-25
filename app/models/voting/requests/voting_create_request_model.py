class VotingCreateRequestModel:
    """Request model to create a new voting"""

    def __init__(self, voting_id: int, start_date: str, end_date: str, status: str):
        self.voting_id = voting_id
        self.start_date = start_date
        self.end_date = end_date
        self.status = status
