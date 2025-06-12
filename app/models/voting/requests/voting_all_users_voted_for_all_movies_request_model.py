class AllUsersVotedForAllMoviesRequestModel:
    """Request model for checking if all users have voted for all movies in a group"""

    def __init__(self, group_id: str):
        self.group_id = group_id
