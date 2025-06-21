import uuid


class IsMovieAlreadyInVotingRequestModel:
    """Request model for checking if a movie is already in a voting"""

    def __init__(self, voting_id: uuid, movie_id: uuid):
        self.voting_id = voting_id
        self.movie_id = movie_id
