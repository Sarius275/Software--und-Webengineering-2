import uuid


class NominateMovieRequestModel:
    """Request model for nominating a movie"""

    def __init__(self, voting_id: uuid, user_id: uuid, movie_id: int):
        self.voting_id = voting_id
        self.user_id = user_id
        self.movie_id = movie_id
