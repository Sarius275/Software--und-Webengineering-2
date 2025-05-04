from app.models.movie import Movie
from typing import Union, Any


class MovieResponseModel:
    def __init__(
        self, movie_id: int, title: str, description: str, streaming_availability: list
    ):
        self.streaming_availability = streaming_availability
        self.description = description
        self.title = title
        self.movie_id = movie_id

    @staticmethod
    def convert(movie: Union[Movie, Any]) -> "MovieResponseModel":
        return MovieResponseModel(
            movie.id, movie.title, movie.description, movie.streaming_availability
        )
