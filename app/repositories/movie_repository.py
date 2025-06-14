from datetime import datetime, timedelta

from sqlalchemy.orm import Session, joinedload

from app.models import Genre, StreamingProvider, PopularMovie
from app.models.genre.requests import GenreRequestModel
from app.models.movie.movie import Movie, build_movie_hash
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
from app.models.streaming_services.requests.streaming_provider_request_model import (
    StreamingProviderRequestModel,
)
from app.repositories import DatabaseConnector, Repository

from loguru import logger

from app.services.movie.tmdb_service import TMDBInterface
from app.utils.enums import SearchType

from difflib import SequenceMatcher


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
        error_message="An error occurred when initializing the genre"
    )
    def init_genres(self, session: Session):
        """
        Initialize all genres to the database

        Args:
            session (Session): Database session injected by the decorator (not relevant)
        """

        logger.info(
            "An attempt is made to initialize the genre from the tmdb api into the database"
        )

        for genre_id, genre_name in self.movie_api.genre_id_to_name.items():
            logger.info(
                f"The genre {genre_name} ({genre_id}) is currently being initialized in the database"
            )

            genre = session.query(Genre).filter_by(id=genre_id).first()

            if not genre:
                logger.info(
                    f"The genre {genre_name} ({genre_id}) was not found in the database and will now be added"
                )
                session.add(Genre(id=genre_id, name=genre_name))
                session.commit()
            else:
                logger.info(
                    f"The genre {genre_name} ({genre_id}) is already in the database, it is checked whether the name has changed"
                )
                if genre.name != genre_name:
                    logger.info(
                        f"The genre {genre_name} ({genre_id}) has been successfully updated"
                    )

                    genre.name = genre_name
                    session.add(genre)
                    session.commit()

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

        logger.info(
            f"Try to create the movie {request_model.title} ({request_model.movie_id})"
        )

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

        logger.info(
            f"Movie {request_model.title} ({request_model.movie_id}) was successfully created"
        )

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
        logger.info(f"Try to search for movie with the id {request_model.movie_id}")

        if self.is_movie_in_database(request_model.movie_id):
            logger.info(
                f"Search for the movie id {request_model.movie_id} was successful"
            )

            db_movie = self._movie(request_model.movie_id)
            check_and_update = self.check_and_update(movie_id=db_movie.id)
            if check_and_update is not None:
                return check_and_update

            logger.info(
                f"Search process completed the movie {db_movie.title} ({request_model.movie_id}) is now returned"
            )
            return MovieResponseModel.convert(db_movie)

        logger.warning(
            f"The searching failed, the movie {request_model.movie_id} was not found"
        )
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
        logger.info(
            f"The search with the type {request_model.search_type} and the value {request_model.value} is now started"
        )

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
        search_range = min(
            request_model.limit - request_model.offset, request_model.limit
        )
        for movie in movies:
            movies_as_response_models.append(MovieResponseModel.convert(movie))

        if len(movies_as_response_models) < request_model.limit:
            movies_from_api = []
            pages = (request_model.limit // 20) + 1

            if request_model.search_type == SearchType.TITLE:
                movies_from_api = self.movie_api.search_movies(
                    search_type=request_model.search_type,
                    query_value=request_model.value,
                    total_pages=pages,
                )
            elif request_model.search_type == SearchType.GENRE:
                genre = (
                    session.query(Genre)
                    .filter(Genre.name.ilike(search_pattern))
                    .first()
                )

                movies_from_api = self.movie_api.search_movies(
                    search_type=request_model.search_type,
                    query_value=genre.id,
                    total_pages=pages,
                )

            if not movies_from_api:
                logger.info(
                    f"No further films were found by the api {len(movies_as_response_models)} films are returned"
                )
                return movies_as_response_models

            movie_ids = {movie.id for movie in movies}
            for movie_from_api in movies_from_api:
                if len(movies_as_response_models) >= search_range:
                    break

                if movie_from_api.movie_id not in movie_ids:
                    if not self.is_movie_in_database(movie_id=movie_from_api.movie_id):
                        movies_as_response_models.append(
                            self.create_movie(request_model=movie_from_api)
                        )
                        continue

                    # movies_as_response_models.append(
                    #    self.search_movie_by_id(
                    #        request_model=MovieRequestModel(
                    #            movie_id=movie_from_api.movie_id
                    #        )
                    #    )
                    # )
                    movie_ids.add(movie_from_api.movie_id)

        for movie in movies_as_response_models:
            self.check_and_update(movie.movie_id)

        logger.info(
            f"The search was successfully completed including the API search, {len(movies_as_response_models)} films were found"
        )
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
        logger.info(f"An attempt is made to delete the movie {request_model.movie_id}")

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
        logger.info(
            f"The system checks whether the movie {movie_id} needs to be updated in the database"
        )

        if self.is_movie_in_database(movie_id):
            db_movie = self._movie(movie_id)
            if (datetime.now() - db_movie.last_update) > timedelta(hours=6):
                logger.info(f"The movie {movie_id} in the database needs an update")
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
                    streaming_availability=[
                        StreamingProvider(
                            provider_id=provider.provider_id,
                            provider_name=provider.provider_name,
                            logo_path=provider.logo_path,
                            display_priority=provider.display_priority,
                        )
                        for provider in movie_from_api.streaming_availability
                    ],
                    genres=[
                        Genre(id=genre.genre_id, name=genre.name)
                        for genre in movie_from_api.genres
                    ],
                )

                if movie_from_api_hash != db_movie.hash:
                    logger.info(
                        f"Differences were found in the hash value, the movie {movie_id} will be updated"
                    )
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

    @Repository.with_session(
        error_message="Error when trying to get the popular movies"
    )
    def _fetch_or_update_popular_movies(
        self, session: Session
    ) -> list[MovieResponseModel] | None:
        logger.info("Check api for popular movies")
        popular_movies_from_api = self.movie_api.popular_movies()

        if not popular_movies_from_api:
            logger.warning("No popular movie found in api!")
            return None

        response_models = []
        for movie in popular_movies_from_api:
            logger.info(
                f"Popular Movie {movie.title} ({movie.movie_id} found that is not in the database"
            )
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
        logger.info(
            f"An attempt is made to create the movie relations for {movie.title} ({movie.id})"
        )

        if movie not in session:
            session.add(movie)

        movie.genres.clear()
        movie.streaming_availability.clear()
        session.flush()

        for genre_request in request_model.genres:
            genre = session.query(Genre).filter_by(id=genre_request.genre_id).first()
            if not genre:
                genre = Genre(id=genre_request.genre_id, name=genre_request.name)
            movie.genres.append(genre)

        for streaming_service in request_model.streaming_availability:
            provider = (
                session.query(StreamingProvider)
                .filter_by(provider_id=streaming_service.provider_id)
                .first()
            )
            if not provider:
                provider = StreamingProvider(
                    provider_id=streaming_service.provider_id,
                    provider_name=streaming_service.provider_name,
                    logo_path=streaming_service.logo_path,
                    display_priority=streaming_service.display_priority,
                )
            movie.streaming_availability.append(provider)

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

    # Similarity helpers algo

    def _jaccard(self, set_a: set[int], set_b: set[int]) -> float:
        """Return Jaccard similarity between two genre-id sets (0.0-1.0)."""
        if not set_a or not set_b:
            return 0.0
        intersection = set_a & set_b
        union = set_a | set_b
        return len(intersection) / len(union)

    def _year_proximity(self, year_a: int, year_b: int) -> float:
        """Return year proximity score (1.0 for same year, decays with distance)."""
        if not year_a or not year_b:
            return 0.0
        diff = abs(year_a - year_b)
        if diff == 0:
            return 1.0
        elif diff <= 2:
            return 0.8
        elif diff <= 5:
            return 0.5
        elif diff <= 10:
            return 0.2
        else:
            return 0.0

    def _quality_boost(self, vote_avg: float) -> float:
        """Boost score for higher-rated movies (6.5+ gets bonus)."""
        if vote_avg >= 7.5:
            return 1.2
        elif vote_avg >= 6.5:
            return 1.1
        else:
            return 1.0

    @Repository.with_session(
        error_message="An error occurred while retrieving similar movies",
    )
    def similar_movies(
        self, movie_id: int, session: Session, limit: int = 5
    ) -> list[MovieResponseModel] | None:
        """Return *limit* movies most similar to *movie_id* based on genres & title.

        Similarity score:
            base_score = 0.7 * Jaccard(genres) + 0.2 * year_proximity + 0.1 * title_sim
            final_score = base_score * quality_boost(vote_average)

        The candidate set is restricted to movies sharing at least one genre
        to keep evaluation fast even on large tables.
        """

        target = self._movie(movie_id)
        if target is None:
            logger.warning("Target movie %s not found for similarity search", movie_id)
            return None

        target_genres = {g.id for g in target.genres}
        target_year = target.release_date.year if target.release_date else 0

        if not target_genres:
            logger.info("Movie %s has no genres – returning popular fallback", movie_id)
            return self.popular_movies()[:limit]

        candidates = (
            session.query(Movie)
            .join(Movie.genres)
            .filter(Genre.id.in_(target_genres), Movie.id != target.id)
            .options(joinedload(Movie.genres))
            .distinct()
            .limit(200)
            .all()
        )

        if len(candidates) < limit * 2:
            keywords = [w.lower() for w in target.title.split() if len(w) >= 4]
            for kw in keywords[:3]:
                extra = (
                    session.query(Movie)
                    .filter(Movie.title.ilike(f"%{kw}%"), Movie.id != target.id)
                    .options(joinedload(Movie.genres))
                    .limit(100)
                    .all()
                )
                candidates.extend(extra)

        seen_ids = set()
        unique_candidates: list[Movie] = []
        for cand in candidates:
            if cand.id not in seen_ids:
                unique_candidates.append(cand)
                seen_ids.add(cand.id)

        scored: list[tuple[float, Movie]] = []
        for cand in unique_candidates:
            cand_genres = {g.id for g in cand.genres}
            cand_year = cand.release_date.year if cand.release_date else 0

            jaccard = self._jaccard(target_genres, cand_genres)
            year_sim = self._year_proximity(target_year, cand_year)
            title_sim = SequenceMatcher(
                None, target.title.lower(), cand.title.lower()
            ).quick_ratio()

            base_score = 0.7 * jaccard + 0.2 * year_sim + 0.1 * title_sim
            final_score = base_score * self._quality_boost(cand.vote_average)

            if final_score <= 0:
                continue
            scored.append((final_score, cand))

        if not scored:
            logger.info("No similar movies found for %s", movie_id)
            return []

        scored.sort(reverse=True, key=lambda t: t[0])

        top_movies = [MovieResponseModel.convert(m) for _, m in scored[:limit]]
        logger.info(
            "Similarity search for %s returned %d titles", movie_id, len(top_movies)
        )
        return top_movies


def request_model_from_random_json() -> MovieCreateRequestModel | None:
    movie_data = random_movie_from_mock_data()
    if not movie_data:
        logger.error(
            "An error occurred when selecting a random film from the mock data"
        )
        return None

    try:
        genres = []
        streaming_provider = []

        for genre_dict in movie_data.get("genres", []):
            genre = GenreRequestModel(
                genre_id=genre_dict.get("genre_id"), name=genre_dict.get("name")
            )
            genres.append(genre)

        for provider_dict in movie_data.get("streaming_availability", []):
            provider = StreamingProviderRequestModel(
                provider_id=provider_dict.get("provider_id"),
                provider_name=provider_dict.get("provider_name"),
                logo_path=provider_dict.get("logo_path"),
                display_priority=provider_dict.get("display_priority"),
            )
            streaming_provider.append(provider)

        movie_request = MovieCreateRequestModel(
            movie_id=movie_data.get("movie_id"),
            title=movie_data.get("title"),
            description=movie_data.get("description"),
            release_date=movie_data.get("release_date"),
            poster_path=movie_data.get("poster_path"),
            genres=genres,
            runtime=movie_data.get("runtime"),
            vote_average=movie_data.get("vote_average"),
            streaming_availability=streaming_provider,
        )

        return movie_request
    except Exception as exception:
        logger.error(
            f"No MovieCreateRequestModel could be created from the movie data!\n\n{exception}"
        )
        return None
