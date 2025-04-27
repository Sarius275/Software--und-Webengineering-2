from app.models.movie.requests import MovieRequestModel
from app.models.movie.requests.movie_request_model import random_movie_from_mock_data
from app.models.movie.responses import MovieResponseModel
from app.repository import DatabaseConnector


class MovieRepository:
    """Class to manage the movies in the database"""

    def __init__(self, database: DatabaseConnector):
        self.database = database

    # Not ready for productive use!


def request_model_from_random_json() -> MovieRequestModel | None:
    movie_data = random_movie_from_mock_data()
    if not movie_data:
        print("An error occurred when selecting a random film from the mock data")
        return None

    try:
        movie_request = MovieRequestModel(
            movie_id=movie_data.get("id"),
            title=movie_data.get("title"),
            searches=movie_data.get("searches"),
            description=movie_data.get("description"),
            release_date=movie_data.get("release_date"),
            overview=movie_data.get("overview"),
            poster_path=movie_data.get("poster_path"),
            genres=movie_data.get("genres", []),
            runtime=movie_data.get("runtime"),
            vote_average=movie_data.get("vote_average"),
            streaming_availability=movie_data.get("streaming_availability", []),
        )

        return movie_request
    except Exception as exception:
        print(
            f"No MovieCreateRequestModel could be created from the movie data!\n\n{exception}"
        )
        return None


def create_movie(request_model: MovieRequestModel) -> MovieResponseModel | None:
    return None
