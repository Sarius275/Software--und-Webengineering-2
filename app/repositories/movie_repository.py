from datetime import datetime, timedelta

from sqlalchemy.orm import Session, joinedload

from app.models import Genre, StreamingServices
from app.models.movie.movie import Movie, build_movie_hash, PopularMovie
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

from app.services.movie.tmdb_service import TMDBInterface
from app.utils.enums import SearchType


class MovieRepository(Repository):
    """Class to manage the movies in the database"""

    _instance = None

    def __new__(cls, database: DatabaseConnector, movie_api: TMDBInterface):
        if cls._instance is None:
            cls._instance = super(MovieRepository, cls).__new__(cls)
            cls._instance.__init__(database=database, movie_api=movie_api)
        return cls._instance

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
        self._populate_movie_relations(movie, request_model, session)
        session.commit()

        return MovieResponseModel.convert(movie)

    @Repository.with_session(
        error_message="An error occurred when try to get the movie!"
    )
    def _movie(self, movie_id: int, session: Session) -> Movie | None:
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
            db_movie = self._movie(request_model.movie_id)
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

        base_query = session.query(Movie)

        if request_model.search_type == SearchType.TITLE:
            query = base_query.filter(Movie.title.ilike(search_pattern))
        elif request_model.search_type == SearchType.GENRE:
            query = base_query.join(Movie.genres).filter(
                Genre.name.ilike(search_pattern)
            )

        movies: list[Movie] = (
            query.options(
                joinedload(Movie.streaming_availability), joinedload(Movie.genres)
            )
            .offset(request_model.offset)
            .limit(request_model.limit)
            .all()
        )

        movies_as_response_models = []
        for movie in movies:
            movies_as_response_models.append(MovieResponseModel.convert(movie))

        if (
            not movies_as_response_models
            or len(movies_as_response_models) + 1 != request_model.limit
        ):
            movies_from_api = self.movie_api.search_movies(
                search_type=request_model.search_type, query_value=request_model.value
            )
            if not movies_from_api:
                return movies_as_response_models

            movie_ids = {movie.id for movie in movies}
            for movie_from_api in movies_from_api:
                if len(movies_as_response_models) >= request_model.limit:
                    break

                if movie_from_api.movie_id not in movie_ids:
                    if not self.is_movie_in_database(movie_id=movie_from_api.movie_id):
                        movies_as_response_models.append(
                            self.create_movie(request_model=movie_from_api)
                        )
                        continue

                    movies_as_response_models.append(
                        self.search_movie_by_id(
                            request_model=MovieRequestModel(
                                movie_id=movie_from_api.movie_id
                            )
                        )
                    )
                    movie_ids.add(movie_from_api.movie_id)

        for movie in movies_as_response_models:
            self.check_and_update(movie.movie_id)

        return movies_as_response_models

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

        movie = self._movie(request_model.movie_id)

        if movie is None:
            logger.warning(
                f"Attention! Deletion of the movie {request_model.movie_id} failed due to a data inconsistency"
            )
            return False

        session.delete(movie)
        session.commit()
        logger.info(
            f"The movie {request_model.movie_id} was successfully deleted from the database"
        )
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
            db_movie = self._movie(movie_id)
            if (datetime.now() - db_movie.last_update) > timedelta(hours=6):
                movie_from_api = self.movie_api.movie_details(movie_id=movie_id)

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
                    self._update_movie(request_model=movie_from_api)
                try:
                    release = datetime.strptime(
                        movie_from_api.release_date, "%Y-%m-%d"
                    ).date()
                except ValueError:
                    release = datetime.now().date()
                return MovieResponseModel(
                    movie_id=movie_from_api.movie_id,
                    title=movie_from_api.title,
                    description=movie_from_api.description,
                    genres=movie_from_api.genres,
                    streaming_availability=movie_from_api.streaming_availability,
                    release_date=release,
                    poster_path=movie_from_api.poster_path,
                    runtime=movie_from_api.runtime,
                    vote_average=movie_from_api.vote_average,
                )
        return None

    @Repository.with_session(
        error_message="An error occurred when trying to update a film",
        exception_return_value=False,
    )
    def _update_movie(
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

        movie = self._movie(movie_id=request_model.movie_id)
        if not movie:
            logger.warning(
                f"The film with the ID {request_model.movie_id} could not be found when trying to update this film"
            )
            return False

        try:
            release_date = (
                datetime.strptime(request_model.release_date, "%Y-%m-%d").date()
                if request_model.release_date
                else datetime.now().date()
            )
        except ValueError:
            release_date = datetime.now().date()

        movie.title = request_model.title
        movie.description = request_model.description
        movie.poster_path = request_model.poster_path
        movie.runtime = request_model.runtime
        movie.vote_average = request_model.vote_average
        movie.last_update = datetime.now()
        movie.release_date = release_date
        self._populate_movie_relations(movie, request_model, session)

        session.commit()
        return True

    @Repository.with_session(
        error_message="An error occurred while trying to retrieve the popular movies"
    )
    def popular_movies(self, session: Session) -> list[MovieResponseModel] | None:
        """
        Get the current popular movies

        Args:
            session (Session): Database session injected by the decorator (not relevant)

        Returns:
            list[MovieResponseModel]:
        """

        logger.info("Try to get popular movies")

        any_records = session.query(PopularMovie).all()
        if not any_records:
            logger.info("No popular movies recorded try to fetch from api")
            return self._fetch_or_update_popular_movies()
        else:
            if (datetime.now() - any_records[0].last_updated) > timedelta(hours=24):
                logger.info(
                    "Popular movies are older then 24 hours, start update from api!"
                )
                session.query(PopularMovie).delete()
                session.commit()
                return self._fetch_or_update_popular_movies()
            else:
                logger.info("Popular movies from database will be returned!")
                return [
                    self.search_movie_by_id(
                        request_model=MovieRequestModel(movie_id=movie.movie_id)
                    )
                    for movie in any_records
                ]
        return None

    @Repository.with_session(
        error_message="An error occurred while searching for movies by genres"
    )
    def movies_by_genres(
        self, genre_ids: list[int], session: Session, limit: int = 20
    ) -> list:
        """
        Search for movies by genre_preferences from a user
        Args:
            genre_ids (list[int]): List of genre IDs to search for movies
            session (Session): Database session injected by the decorator (not relevant)
            limit (int): Maximum number of movies to return

        Returns:
            list[MovieRecommendationResponseModel]: A list of movies matching the genre preferences
        """
        try:
            logger.info(f"Searching for movies with genre IDs: {genre_ids}")
            from app.models.movie.responses import MovieRecommendationResponseModel

            movies = (
                session.query(Movie)
                .join(Movie.genres)
                .filter(Genre.id.in_(genre_ids))
                .options(joinedload(Movie.genres))
                .distinct()
                .limit(limit)
                .all()
            )

            logger.info(f"Found {len(movies)} movies matching requested genres")

            recommendations = []
            if movies:
                for movie in movies:
                    genre_names = [genre.name for genre in movie.genres]
                    recommendations.append(
                        MovieRecommendationResponseModel(
                            movie_id=movie.id,
                            title=movie.title,
                            vote_average=movie.vote_average,
                            genres=genre_names,
                        )
                    )
                return recommendations

            logger.info("No movies found in database, fetching from TMDB API")

            movies_from_api = []
            for genre_id in genre_ids:
                genre = session.query(Genre).get(genre_id)
                if genre and genre.name:
                    api_results = self.movie_api.search_movies(
                        search_type=SearchType.GENRE, query_value=genre.name
                    )
                    if api_results:
                        movies_from_api.extend(api_results)

            if movies_from_api:
                logger.info(f"Found {len(movies_from_api)} movies from TMDB API")
                unique_movie_ids = set()

                for movie_request in movies_from_api:
                    if movie_request.movie_id in unique_movie_ids:
                        continue

                    unique_movie_ids.add(movie_request.movie_id)

                    if not self.is_movie_in_database(movie_id=movie_request.movie_id):
                        self.create_movie(request_model=movie_request)

                    recommendations.append(
                        MovieRecommendationResponseModel(
                            movie_id=movie_request.movie_id,
                            title=movie_request.title,
                            vote_average=movie_request.vote_average,
                            genres=movie_request.genres,
                        )
                    )

                    if len(recommendations) >= limit:
                        break

            return recommendations
        except Exception as e:
            logger.error(f"Error searching for movies by genres: {e}")
            return []

    @Repository.with_session(error_message="")
    def _fetch_or_update_popular_movies(
        self, session: Session
    ) -> list[MovieResponseModel] | None:
        popular_movies_from_api = self.movie_api.popular_movies()

        if not popular_movies_from_api:
            logger.warning("No popular movie found in api!")
            return None

        response_models = []
        for movie in popular_movies_from_api:
            if not self.is_movie_in_database(movie_id=movie.movie_id):
                movie_response = self.create_movie(request_model=movie)
            else:
                movie_response = self.check_and_update(movie_id=movie.movie_id)
                if not movie_response:
                    movie_response = MovieResponseModel.convert(
                        self._movie(movie.movie_id)
                    )

            if movie_response:
                response_models.append(movie_response)

            popular_movie = PopularMovie(movie_id=movie.movie_id)
            session.add(popular_movie)
        logger.info("Fetching of popular movies is completed and will be added now")
        session.commit()
        return response_models

    @Repository.with_session(
        error_message="An error occurred when checking whether the movie exists in the database based on the ID",
        exception_return_value=False,
    )
    def is_movie_in_database(self, movie_id: int, session: Session) -> bool:
        """
        Search for a movie with the id

        Args:
            movie_id (int): The id of the movie that should be checked if it exists or not
            session (Session): Database session injected by the decorator (not relevant)

        Returns:
            bool
        """

        return session.query(Movie).filter_by(id=movie_id).first() is not None

    @classmethod
    def _populate_movie_relations(
        cls, movie: Movie, request_model, session: Session
    ) -> None:
        """
        Adds genres and streaming services to a film.

        Args:
            movie (Movie): The film object to which the relationships are to be added
            request_model: The request model with the data (must have genres and streaming_availability attributes)
            session (Session): The database session
        """

        if movie not in session:
            session.add(movie)

        movie.genres.clear()
        movie.streaming_availability.clear()
        session.flush()

        # print(request_model.genres)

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

        session.flush()

    @Repository.with_session(
        error_message="An error occurred while searching for movies by ids!"
    )
    def search_movies_by_ids(
        self, movie_ids: list[int], session: Session
    ) -> list[MovieResponseModel]:
        """
        Search for multiple movies by their ids in a single query.
        Args:
            movie_ids (list[int]): List of movie ids
            session (Session): Database session injected by the decorator
        Returns:
            list[MovieResponseModel]: List of found movies as response models
        """
        if not movie_ids:
            return []
        movies = (
            session.query(Movie)
            .options(joinedload(Movie.streaming_availability), joinedload(Movie.genres))
            .filter(Movie.id.in_(movie_ids))
            .all()
        )
        return [MovieResponseModel.convert(movie) for movie in movies]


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
