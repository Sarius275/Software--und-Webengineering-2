import uuid


class DetermineWinningMovieRequestModel:
    """Request model for determining the winning movie"""

    def __init__(self, voting_id: uuid):
        self.voting_id = voting_id
