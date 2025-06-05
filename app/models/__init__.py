from app.repositories import Base

from app.models.user.user import User
from app.models.genre.genre import Genre
from app.models.streaming_services.streaming_services import StreamingServices
from app.models.movie.movie import Movie
from app.models.popular_movie.popular_movie import PopularMovie
from app.models.group.group import Group
from app.models.movie.movie_rating import MovieRating


__all__ = [
    "Base",
    "User",
    "Group",
    "Movie",
    "StreamingServices",
    "Genre",
    "PopularMovie",
    "MovieRating",
]
