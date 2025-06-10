import json
import os.path
from random import randrange
from loguru import logger

from app.models.genre.requests import GenreRequestModel
from app.models.streaming_services.requests.streaming_provider_request_model import (
    StreamingProviderRequestModel,
)


class MovieCreateRequestModel:
    """The request class to create/add a movie to the database"""

    # release_date should be another type
    def __init__(
        self,
        movie_id: int,
        title: str,
        description: str,
        release_date: str,
        poster_path: str,
        genres: list[GenreRequestModel],
        runtime: int,
        vote_average: float,
        streaming_availability: list[StreamingProviderRequestModel],
    ):
        self.streaming_availability = streaming_availability
        self.vote_average = vote_average
        self.runtime = runtime
        self.genres = genres
        self.poster_path = poster_path
        self.release_date = release_date
        self.description = description
        self.title = title
        self.movie_id = movie_id


# Remove this method later
def random_movie_from_mock_data():
    file_path = os.path.join(
        os.path.dirname(__file__), "..", "..", "..", "services", "popular_movies.json"
    )

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            mock_data = json.load(file)
            random_data = mock_data[randrange(0, len(mock_data))]
            return random_data
    except Exception as exception:
        logger.error(exception)
        return None
