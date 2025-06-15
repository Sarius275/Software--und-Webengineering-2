import uuid


class VoteUserMovieRequestModel:
    """Request model for voting for a movie"""

    def __init__(self, voting_id: uuid, user_id: uuid, movie_id: int, vote: int):
        self.voting_id = voting_id
        self.user_id = user_id
        self.movie_id = movie_id
        self.vote = vote
