from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.movie import Genre, StreamingServices
from app.models.movie.movie import Movie
from app.models.movie.requests import (
    MovieCreateRequestModel,
    MovieRequestModel,
    MovieSearchRequestModel,
    MovieDeleteRequestModel,
    MovieUpdateRequestModel,
)
from app.models.movie.requests.movie_create_request_model import (
    random_movie_from_mock_data,
)
from app.models.movie.responses import MovieResponseModel
from app.repositories import DatabaseConnector, Repository

from loguru import logger


class MovieRepository(Repository):
    """Class to manage the movies in the database"""

    def __init__(self, database: DatabaseConnector):
        super().__init__(database)
        self.database = database

    @Repository.with_session(
        error_message="An error occurred when creating a new movie!"
    )
    def create_movie(
        self, request_model: MovieCreateRequestModel, session: Session
    ) -> MovieResponseModel | None:
        """
        Create a new movie

        Args:
            request_model (MovieCreateRequestModel):
            session (Session): Database session injected by the decorator (not relevant)
        Returns:
            MovieResponseModel: The movie as MovieResponseModel, or None when an error occurs
        """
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

    @Repository.with_session(
        error_message="An error occurred when try to get the movie!"
    )
    def movie(self, movie_id: int, session: Session) -> Movie | None:
        """
        Search for a movie with the id

        Args:
            movie_id (int): The id of the movie
            session (Session): Database session injected by the decorator (not relevant):

        Returns:
            Movie:
        """
        return session.get(Movie, movie_id)

    @Repository.with_session(
        error_message="An error occurred when searching for the movie via the ID"
    )
    def search_movie_by_id(
        self, request_model: MovieRequestModel
    ) -> MovieResponseModel | None:
        """
        Search for a movie with the id

        Args:
            request_model (MovieRequestModel): RequestModel to get information on a movie

        Returns:
            MovieResponseModel:
        """
        if self.is_movie_in_database(request_model.movie_id):
            # Check last update time
            db_movie = self.movie(request_model.movie_id)

            # Check for update and maybe update the movie
            if (db_movie.last_update - datetime.now()) > timedelta(hours=1):
                # Check hashes
                return None
            return MovieResponseModel.convert(db_movie)

        # Try to fetch via api
        return None

    @Repository.with_session(
        error_message="An error occurred while searching for movies"
    )
    def search_movie(
        self, request_model: MovieSearchRequestModel, session: Session
    ) -> list[MovieResponseModel] | None:
        """
        Search for a movie with the id

        Args:
            request_model (MovieSearchRequestModel): The request model to search for a movie
            session (Session): Database session injected by the decorator (not relevant):

        Returns:
            list[MovieResponseModel]:
        """

        search_pattern = f"%{request_model.title}%"
        movies = (
            session.query(Movie)
            .filter(Movie.title.ilike(search_pattern))
            .offset(request_model.offset)
            .limit(request_model.limit)
            .all()
        )

        if not movies:
            # search via api
            return None
        return [MovieResponseModel.convert(movie) for movie in movies]

    @Repository.with_session(
        error_message="An error occurred when deleting the film from the database.",
        exception_return_value=False,
    )
    def delete_movie(
        self, request_model: MovieDeleteRequestModel, session: Session
    ) -> bool:
        """
        Search for a movie with the id

        Args:
            request_model (MovieDeleteRequestModel): The request model to delete a user
            session (Session): Database session injected by the decorator (not relevant):

        Returns:
            bool
        """

        movie = self.movie(request_model.movie_id)

        if movie is None:
            logger.warning(
                f"Attention! Deletion of the movie {request_model.movie_id} failed due to a data inconsistency"
            )
            return False

        session.delete(movie)
        session.commit()
        return True

    def update_movie(
        self, request_model: MovieUpdateRequestModel, session: Session
    ) -> bool:
        pass

    # Need to safe in the database to save
    def popular_movies(self):
        pass

    @Repository.with_session(
        error_message="An error occurred when checking whether the movie exists in the database based on the ID",
        exception_return_value=False,
    )
    def is_movie_in_database(self, movie_id: int, session: Session) -> bool:
        """
        Search for a movie with the id

        Args:
            movie_id (int): The id of the movie that should be checked if it exists or not
            session (Session): Database session injected by the decorator (not relevant):

        Returns:
            bool
        """

        return session.query(Movie).filter_by(id=movie_id).first() is not None


# Not ready for productive use, only for testing (remBeim suchen nach Filmen ist ein Fehler aufgetretenove later)!
def request_model_from_random_json() -> MovieCreateRequestModel | None:
    movie_data = random_movie_from_mock_data()
    if not movie_data:
        logger.error(
            "An error occurred when selecting a random film from the mock data"
        )
        return None

    try:
        movie_request = MovieCreateRequestModel(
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
