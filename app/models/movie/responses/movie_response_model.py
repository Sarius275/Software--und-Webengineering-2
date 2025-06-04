from app.models import Movie
from sqlalchemy import Date


class MovieResponseModel:
    def __init__(
        self,
        movie_id: int,
        title: str,
        description: str,
        streaming_availability: list,
        release_date: Date,
        poster_path: str,
        runtime: int,
        vote_average: float,
    ):
        self.streaming_availability = streaming_availability
        self.description = description
        self.title = title
        self.movie_id = movie_id
        self.release_date = release_date
        self.poster_path = poster_path
        self.runtime = runtime
        self.vote_average = vote_average

    @staticmethod
    def convert(movie: Movie) -> "MovieResponseModel":
        return MovieResponseModel(
            movie.id,
            movie.title,
            movie.description,
            movie.streaming_availability,
            movie.release_date,
            movie.poster_path,
            movie.runtime,
            movie.vote_average,
        )

    def __str__(self):
        return f"MovieResponseModel(movie_id={self.movie_id}, title={self.title}, description={self.description}, streaming_availability={self.streaming_availability}, release_date={self.release_date}, poster_path={self.poster_path}, runtime={self.runtime}, vote_average={self.vote_average})"
