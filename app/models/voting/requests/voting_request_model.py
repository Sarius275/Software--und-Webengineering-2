class VotingRequestModel:
    """Request model to retrieve a voting"""

    def __init__(self, voting_id: int):
        self.voting_id = voting_id
