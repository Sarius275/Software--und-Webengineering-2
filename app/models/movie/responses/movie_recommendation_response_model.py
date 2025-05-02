class MovieRecommendationResponseModel:
    def __init__(
        self, movie_id: int, title: str, genres: list[str], vote_average: float
    ):
        self.vote_average = vote_average
        self.genres = genres
        self.title = title
        self.movie_id = movie_id
