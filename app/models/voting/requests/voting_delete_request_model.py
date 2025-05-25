class VotingDeleteRequestModel:
    """Request model to delete a voting"""

    def __init__(self, voting_id: int):
        self.voting_id = voting_id
