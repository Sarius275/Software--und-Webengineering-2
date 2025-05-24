class MovieRatingRequestModel:
    """Request model for movie ratings"""

    def __init__(self, user_id: str, movie_id: int, rating: bool):
        """
        Initializes a new MovieRatingRequestModel.

        Args:
            user_id (str): The ID of the user
            movie_id (int): The ID of the movie
            rating (bool): True for like, False for dislike
        """
        self.user_id = user_id
        self.movie_id = movie_id
        self.rating = rating
