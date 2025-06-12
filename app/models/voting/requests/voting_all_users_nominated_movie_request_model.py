class AllUsersNominatedMovieRequestModel:
    """Request model for checking if all users have nominated a movie"""

    def __init__(self, group_id: str):
        self.group_id = group_id
