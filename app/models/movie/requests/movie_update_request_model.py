from app.models.movie.requests import MovieCreateRequestModel


class MovieUpdateRequestModel:
    def __init__(
        self,
        movie_id: int,
        title: str,
        description: str,
        poster_path: str,
        genres: list,
        runtime: int,
        release_date: str,
        vote_average: float,
        streaming_availability: list,
    ):
        self.movie_id = movie_id
        self.title = title
        self.description = description
        self.poster_path = poster_path
        self.genres = genres
        self.release_date = release_date
        self.runtime = runtime
        self.vote_average = vote_average
        self.streaming_availability = streaming_availability

    @staticmethod
    def convert(request_model: MovieCreateRequestModel) -> "MovieUpdateRequestModel":
        return MovieUpdateRequestModel(
            movie_id=request_model.movie_id,
            title=request_model.title,
            description=request_model.description,
            poster_path=request_model.poster_path,
            genres=request_model.genres,
            runtime=request_model.runtime,
            vote_average=request_model.vote_average,
            streaming_availability=request_model.streaming_availability,
            release_date=request_model.release_date,
        )
