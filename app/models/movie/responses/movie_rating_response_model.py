from app.models.movie.movie_rating import MovieRating


class MovieRatingResponseModel:
    """Response model for movie ratings"""

    def __init__(self, user_id: str, movie_id: int, rating: bool, timestamp=None):
        """
        Initialize a new MovieRatingResponseModel.

        Args:
            user_id (str): The ID of the user
            movie_id (int): The ID of the movie
            rating (bool): True for like, False for dislike
            timestamp: The timestamp of the rating
        """
        self.user_id = user_id
        self.movie_id = movie_id
        self.rating = rating
        self.timestamp = timestamp

    @staticmethod
    def convert(movie_rating: MovieRating) -> "MovieRatingResponseModel":
        """
        Convert a MovieRating entity to a MovieRatingResponseModel.

        Args:
            movie_rating (MovieRating): The MovieRating entity to convert

        Returns:
            MovieRatingResponseModel: The converted response model
        """
        return MovieRatingResponseModel(
            user_id=movie_rating.user_id,
            movie_id=movie_rating.movie_id,
            rating=movie_rating.rating,
            timestamp=movie_rating.timestamp,
        )
