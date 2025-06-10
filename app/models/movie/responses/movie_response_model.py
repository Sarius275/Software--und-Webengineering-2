from app.models import Movie, Genre, StreamingProvider
from sqlalchemy import Date


class MovieResponseModel:
    def __init__(
        self,
        movie_id: int,
        title: str,
        description: str,
        genres: list[Genre],
        streaming_availability: list[StreamingProvider],
        release_date: Date,
        poster_path: str,
        runtime: int,
        vote_average: float,
    ):
        self.movie_id = movie_id
        self.title = title
        self.description = description
        self.genres = genres
        self.streaming_availability = streaming_availability
        self.release_date = release_date
        self.poster_path = poster_path
        self.runtime = runtime
        self.vote_average = vote_average

    @staticmethod
    def convert(movie: Movie) -> "MovieResponseModel":
        return MovieResponseModel(
            movie_id=movie.id,
            title=movie.title,
            description=movie.description,
            genres=movie.genres,
            streaming_availability=movie.streaming_availability,
            release_date=movie.release_date,
            poster_path=movie.poster_path,
            runtime=movie.runtime,
            vote_average=movie.vote_average,
        )

    def __str__(self):
        genres = [genre.name for genre in self.genres]
        streaming_availability = [
            service.provider_name for service in self.streaming_availability
        ]
        return f"MovieResponseModel(movie_id={self.movie_id}, title={self.title}, genres={genres}, streaming_availability={streaming_availability}, release_date={self.release_date}, poster_path={self.poster_path}, runtime={self.runtime}, vote_average={self.vote_average})"
