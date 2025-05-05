from datetime import datetime, timedelta

from sqlalchemy.orm import Session, joinedload

from app.models.movie import Genre, StreamingServices
from app.models.movie.movie import Movie, build_movie_hash, streaming_services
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

from app.services import TMDBInterface, SearchType


class MovieRepository(Repository):
    """Class to manage the movies in the database"""

    def __init__(self, database: DatabaseConnector, movie_api: TMDBInterface):
        super().__init__(database)
        self.database = database
        self.movie_api = movie_api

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

        try:
            release_date = (
                datetime.strptime(request_model.release_date, "%Y-%m-%d").date()
                if request_model.release_date
                else datetime.now().date()
            )
        except ValueError:
            release_date = datetime.now().date()

        movie = Movie(
            id=request_model.movie_id,
            title=request_model.title,
            description=request_model.description,
            release_date=release_date,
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
            # Prüfen, ob streaming_service ein Dictionary ist
            if isinstance(streaming_service, dict):
                service_name = streaming_service.get("provider_name")
                if not service_name:
                    continue  # Überspringe Einträge ohne Namen
            else:
                service_name = streaming_service  # Falls es bereits ein String ist

            service = (
                session.query(StreamingServices).filter_by(name=service_name).first()
            )
            if not service:
                service = StreamingServices(name=service_name)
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
        return (
            session.query(Movie)
            .options(joinedload(Movie.streaming_availability), joinedload(Movie.genres))
            .get(movie_id)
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
            check_and_update = self.check_and_update(movie_id=db_movie.id)
            if check_and_update is not None:
                return check_and_update
            return MovieResponseModel.convert(db_movie)
        return None

    @Repository.with_session(
        error_message="An error occurred while searching for movies"
    )
    def search_movies(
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

        search_pattern = f"%{request_model.value}%"
        movies: list[Movie] = []

        if request_model.search_type == SearchType.TITLE:
            # Eager Laden von streaming_availability und genres
            movies = (
                session.query(Movie)
                .filter(Movie.title.ilike(search_pattern))
                .options(
                    joinedload(Movie.streaming_availability), joinedload(Movie.genres)
                )
                .offset(request_model.offset)
                .limit(request_model.limit)
                .all()
            )
        elif request_model.search_type == SearchType.GENRE:
            # Eager Laden von streaming_availability und genres
            movies = (
                session.query(Movie)
                .join(Movie.genres)
                .filter(Genre.name.ilike(search_pattern))
                .options(
                    joinedload(Movie.streaming_availability), joinedload(Movie.genres)
                )
                .offset(request_model.offset)
                .limit(request_model.limit)
                .all()
            )

        # Konvertiere zu Response-Modellen innerhalb der Session
        movies_as_response_model = []
        for movie in movies:
            # Löse das lazy loading innerhalb der aktiven Session auf
            movies_as_response_model.append(MovieResponseModel.convert(movie))

        if (
            not movies_as_response_model
            or len(movies_as_response_model) + 1 != request_model.limit
        ):
            movies_from_api = self.movie_api.search_movies(
                search_type=request_model.search_type, value=request_model.value
            )
            if not movies_from_api:
                return movies_as_response_model

            movie_ids = {movie.id for movie in movies}
            for movie_from_api in movies_from_api:
                if len(movies_as_response_model) >= request_model.limit:
                    break

                if movie_from_api.movie_id not in movie_ids:
                    if not self.is_movie_in_database(movie_id=movie_from_api.movie_id):
                        movies_as_response_model.append(
                            self.create_movie(request_model=movie_from_api)
                        )
                        continue

                    movies_as_response_model.append(
                        self.search_movie_by_id(
                            request_model=MovieRequestModel(
                                movie_id=movie_from_api.movie_id
                            )
                        )
                    )
                    movie_ids.add(movie_from_api.movie_id)

        for movie in movies_as_response_model:
            self.check_and_update(movie.movie_id)

        return movies_as_response_model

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

    def check_and_update(self, movie_id: int) -> MovieResponseModel | None:
        """
        Check if the movie -> last update in the database is longer a go then 6 hours and when this is the case is updates the movie

        Args:
            movie_id:

        Returns:
            MovieResponseModel:
        """

        if self.is_movie_in_database(movie_id):
            db_movie = self.movie(movie_id)
            if (db_movie.last_update - datetime.now()) > timedelta(hours=6):
                movie_from_api = self.movie_api.movie_by_id(movie_id=movie_id)

                if movie_from_api is None:
                    logger.warning(
                        f"A movie was requested via the id {movie_id}, which could not be found via the API"
                    )
                    return None

                movie_from_api_hash = build_movie_hash(
                    movie_id=movie_from_api.movie_id,
                    title=movie_from_api.title,
                    description=movie_from_api.description,
                    poster_path=movie_from_api.poster_path,
                    vote_average=movie_from_api.vote_average,
                    streaming_availability=movie_from_api.streaming_availability,
                    genres=movie_from_api.genres,
                )

                if movie_from_api_hash != db_movie.hash:
                    # Update movie in the database
                    self.update_movie(request_model=movie_from_api)
                return MovieResponseModel(
                    movie_id=movie_from_api.movie_id,
                    title=movie_from_api.title,
                    description=movie_from_api.description,
                    streaming_availability=movie_from_api.streaming_availability,
                )
        return None

    @Repository.with_session(
        error_message="An error occurred when trying to update a film",
        exception_return_value=False,
    )
    def update_movie(
        self, request_model: MovieUpdateRequestModel, session: Session
    ) -> bool:
        """
        Updates the movie

        Args:
            request_model (MovieUpdateRequestModel):
            session (Session):

        Returns:
            bool:
        """

        movie = session.get(Movie, request_model.movie_id)
        if not movie:
            logger.warning(
                f"The film with the ID {request_model.movie_id} could not be found when trying to update this film"
            )
            return False

        movie.title = request_model.title
        movie.description = request_model.description
        movie.poster_path = request_model.poster_path
        movie.runtime = request_model.runtime
        movie.vote_average = request_model.vote_average
        movie.last_update = datetime.now()
        movie.release_date = datetime.strptime(
            request_model.release_date, "%Y-%m-%d"
        ).date()

        movie.genres.clear()
        streaming_services.clear()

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
        return True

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
            description=movie_data.get("description"),
            release_date=movie_data.get("release_date"),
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
