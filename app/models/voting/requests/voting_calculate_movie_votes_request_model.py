class CalculateMovieVotesRequestModel:
    """Request model for calculating movie votes"""

    def __init__(self, movie_id: int):
        self.movie_id = movie_id
