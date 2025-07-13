import uuid

from app.models.movie.responses import MovieResponseModel


class MovieSuggestionResponseModel:
    def __init__(
        self, group_id: uuid, user_id: uuid, movie_response_model: MovieResponseModel
    ):
        self.group_id = group_id
        self.user_id = user_id
        self.movie_response_model = movie_response_model
