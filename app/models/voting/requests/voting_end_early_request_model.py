import uuid


class EndEarlyMovieRequestModel:
    """Request model for ending a movie voting early"""

    def __init__(self, voting_id: uuid):
        self.voting_id = voting_id
