class NominateMovieRequestModel:
    """Request model for nominating a movie"""

    def __init__(self, voting_id: str, user_id: str, movie_id: int):
        self.voting_id = voting_id
        self.user_id = user_id
        self.movie_id = movie_id
