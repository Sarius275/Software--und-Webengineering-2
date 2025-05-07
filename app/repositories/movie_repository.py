from datetime import datetime
from sqlalchemy.orm import Session

from app.models.movie import Genre, StreamingServices
from app.models.movie.movie import Movie
from app.models.movie.requests import MovieRequestModel
from app.models.movie.requests.movie_request_model import random_movie_from_mock_data
from app.models.movie.responses import MovieResponseModel
from app.models.movie.responses.movie_recommendation_response_model import (
    MovieRecommendationResponseModel,
)
from app.repositories import DatabaseConnector

from loguru import logger


class MovieRepository:
    """Class to manage the movies in the database"""

    def __init__(self, database: DatabaseConnector):
        self.database = database

    def create_movie(
        self, request_model: MovieRequestModel
    ) -> MovieResponseModel | None:
        """
        Create a new movie

        Args:
            request_model (MovieRequestModel):
        Returns:
            MovieResponseModel: The movie as MovieResponseModel, or None when an error occurs
        """
        try:
            with Session(self.database.engine) as session:
                movie = Movie(
                    id=request_model.movie_id,
                    title=request_model.title,
                    searches=request_model.searches,
                    description=request_model.description,
                    release_date=datetime.strptime(
                        request_model.release_date, "%Y-%m-%d"
                    ).date(),
                    overview=request_model.overview,
                    poster_path=request_model.poster_path,
                    runtime=request_model.runtime,
                    vote_average=request_model.vote_average,
                )

                session.add(movie)

                for genre_data in request_model.genres:
                    genre = session.query(Genre).filter_by(name=genre_data).first()
                    if not genre:
                        genre = Genre(name=genre_data)
                    movie.genres.append(genre)

                for streaming_service in request_model.streaming_availability:
                    service = (
                        session.query(StreamingServices)
                        .filter_by(name=streaming_service)
                        .first()
                    )
                    if not service:
                        service = StreamingServices(name=streaming_service)
                    movie.streaming_availability.append(service)

                session.commit()

                return MovieResponseModel(
                    movie_id=movie.id,
                    title=movie.title,
                    description=movie.description,
                    streaming_availability=movie.streaming_availability,
                )
        except Exception as exception:
            logger.error(f"An error occurred when creating a new movie!\n\n{exception}")
            return None

    def mock_movies_by_genres(
        self, genre_ids: list[int]
    ) -> list[MovieRecommendationResponseModel]:
        """
        Get movies by genre IDs from the database.
        Args:
            genre_ids (list[int]): List of genre IDs to filter movies by.

        Returns:
            list[MovieRecommendationResponseModel]: List of movies matching the genre IDs.
        """
        return [
            MovieRecommendationResponseModel(
                movie_id=1,
                title="Dummy Movie 1",
                genres=["Action", "Adventure"],
                vote_average=8.5,
            ),
            MovieRecommendationResponseModel(
                movie_id=2,
                title="Dummy Movie 2",
                genres=["Drama", "Romance"],
                vote_average=7.2,
            ),
        ]

    def mock_popular_movies(self) -> list[MovieRecommendationResponseModel]:
        """
        Get popular movies from the database.
        Returns:
            list[MovieRecommendationResponseModel]: List of popular movies.
        """
        return [
            MovieRecommendationResponseModel(
                movie_id=3,
                title="Popular Movie 1",
                genres=["Action", "Thriller"],
                vote_average=9.0,
            ),
            MovieRecommendationResponseModel(
                movie_id=4,
                title="Popular Movie 2",
                genres=["Comedy", "Family"],
                vote_average=8.0,
            ),
        ]


# Not ready for productive use, only for testing (remove later)!
def request_model_from_random_json() -> MovieRequestModel | None:
    movie_data = random_movie_from_mock_data()
    if not movie_data:
        logger.error(
            "An error occurred when selecting a random film from the mock data"
        )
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
        logger.error(
            f"No MovieCreateRequestModel could be created from the movie data!\n\n{exception}"
        )
        return None
