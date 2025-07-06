class MovieRatingRequestModel:
    def __init__(self, user_id: str, movie_id: int, rating: bool):
        self.user_id = user_id
        self.movie_id = movie_id
        self.rating = rating
