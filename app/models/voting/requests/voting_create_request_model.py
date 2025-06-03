class VotingCreateRequestModel:
    """Request model to create a new voting"""

    def __init__(self, start_date: str, end_date: str):
        self.start_date = start_date
        self.end_date = end_date
