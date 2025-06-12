class DetermineWinningMovieRequestModel:
    """Request model for determining the winning movie"""

    def __init__(self, group_id: str):
        self.group_id = group_id
