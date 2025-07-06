from app.models.movie.movie_rating import MovieRating


class MovieRatingResponseModel:
    def __init__(self, user_id: str, movie_id: int, rating: bool, timestamp=None):
        self.user_id = user_id
        self.movie_id = movie_id
        self.rating = rating
        self.timestamp = timestamp

    @staticmethod
    def convert(movie_rating: MovieRating) -> "MovieRatingResponseModel":
        return MovieRatingResponseModel(
            user_id=movie_rating.user_id,
            movie_id=movie_rating.movie_id,
            rating=movie_rating.rating,
            timestamp=movie_rating.timestamp,
        )
