from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.models import Movie
from app.models.movie.requests import (
    MovieCreateRequestModel,
    MovieRequestModel,
    MovieSearchRequestModel,
    MovieDeleteRequestModel,
)
from app.models.movie.responses import MovieResponseModel
from app.repositories import DatabaseConnector
from app.repositories.movie_repository import (
    MovieRepository,
    request_model_from_random_json,
)
from app.utils.enums import SearchType


class TestMovieRepository:
    @pytest.fixture
    def mock_db(self) -> MagicMock:
        """Mock the database connector"""
        mock_db = MagicMock(spec=DatabaseConnector)
        mock_db.engine = MagicMock()
        return mock_db

    @pytest.fixture
    def mock_movie_api(self) -> MagicMock:
        return MagicMock()

    @pytest.fixture
    def movie_repository(
        self, mock_db: MagicMock, mock_movie_api: MagicMock
    ) -> MovieRepository:
        """
        Mock the movie repositories

        Args:
            mock_db: MagicMock
            mock_movie_api: MagicMock
        Returns:
            MovieRepository
        """
        return MovieRepository(mock_db, mock_movie_api)

    @pytest.fixture
    def movie_create_request(self) -> MovieCreateRequestModel:
        return request_model_from_random_json()

    def test_create_movie_success(
        self,
        movie_repository: MovieRepository,
        movie_create_request: MovieCreateRequestModel,
    ):
        """Test if a movie can be successful created"""
        mock_session = MagicMock()

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch("app.repositories.movie_repository.Movie") as mock_movie_class:
                mock_movie = MagicMock(spec=Movie)
                mock_movie.id = movie_create_request.movie_id
                mock_movie.title = movie_create_request.title
                mock_movie.description = movie_create_request.description
                mock_movie.release_date = datetime.strptime(
                    movie_create_request.release_date, "%Y-%m-%d"
                ).date()
                mock_movie.poster_path = movie_create_request.poster_path
                mock_movie.runtime = movie_create_request.runtime
                mock_movie.vote_average = movie_create_request.vote_average
                mock_movie.genres = []
                mock_movie.streaming_availability = []
                mock_movie_class.return_value = mock_movie

                with patch.object(
                    movie_repository,
                    "movie",
                    return_value=mock_movie,
                ) as mock_internal_self_movie_call:
                    expected_response_model = MagicMock(spec=MovieResponseModel)
                    expected_response_model.movie_id = movie_create_request.movie_id
                    expected_response_model.title = movie_create_request.title

                    with patch(
                        "app.models.movie.responses.MovieResponseModel.convert",
                        return_value=expected_response_model,
                    ) as mock_convert_call:
                        result = movie_repository.create_movie(movie_create_request)

                        mock_movie_class.assert_called_once_with(
                            id=movie_create_request.movie_id,
                            title=movie_create_request.title,
                            description=movie_create_request.description,
                            release_date=datetime.strptime(
                                movie_create_request.release_date, "%Y-%m-%d"
                            ).date(),
                            poster_path=movie_create_request.poster_path,
                            runtime=movie_create_request.runtime,
                            vote_average=movie_create_request.vote_average,
                        )
                        mock_session.add.assert_called_with(mock_movie)
                        mock_session.commit.assert_called_once()

                        mock_internal_self_movie_call.assert_called_once_with(
                            movie_id=mock_movie.id,
                            session=mock_session,
                        )
                        mock_convert_call.assert_called_once_with(mock_movie)
                        assert result == expected_response_model

    def test_create_movie_exception(
        self,
        movie_repository: MovieRepository,
        movie_create_request: MovieCreateRequestModel,
    ):
        """Test if the exception in the movie creates function works"""
        mock_session = MagicMock()
        test_exception = SQLAlchemyError("Test exception")

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.commit.side_effect = test_exception

            with patch("app.repositories.movie_repository.Movie") as mock_movie_class:
                mock_movie = MagicMock(spec=Movie)
                mock_movie_class.return_value = mock_movie

                with patch.object(movie_repository, "movie", return_value=None):
                    with patch(
                        "app.repositories.repository.__default_error_message__"
                    ) as mock_error_log:
                        result = movie_repository.create_movie(movie_create_request)

                        mock_session.add.assert_called_with(mock_movie)
                        mock_error_log.assert_called_once_with(
                            "An error occurred when creating a new movie!",
                            test_exception,
                        )
                        assert result is None

    def test_movie_success(self, movie_repository: MovieRepository):
        """Test successful retrieval of a film using the ID"""
        mock_movie = MagicMock(spec=Movie)
        mock_movie.id = 12345
        mock_movie.title = "Test Movie"

        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_join_load = MagicMock()
        mock_session.query.return_value = mock_query
        mock_query.options.return_value = mock_join_load
        mock_join_load.get.return_value = mock_movie

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            result = movie_repository.movie(12345)

            mock_session.query.assert_called_once_with(Movie)
            mock_query.options.assert_called_once()
            mock_join_load.get.assert_called_once_with(12345)

            assert result == mock_movie
            assert result.id == 12345
            assert result.title == "Test Movie"

    def test_movie_not_found(self, movie_repository: MovieRepository):
        """Test if a film with the specified ID is not found"""
        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_join_load = MagicMock()
        mock_session.query.return_value = mock_query
        mock_query.options.return_value = mock_join_load
        mock_join_load.get.return_value = None

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            result = movie_repository.movie(99999)

            mock_session.query.assert_called_once_with(Movie)
            mock_query.options.assert_called_once()
            mock_join_load.get.assert_called_once_with(99999)

            assert result is None

    def test_movie_exception(self, movie_repository: MovieRepository):
        """Test Error handling when an exception occurs"""
        mock_session = MagicMock()
        mock_session.query.side_effect = SQLAlchemyError("Database Error")

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_log:
                result = movie_repository.movie(12345)

                mock_session.query.assert_called_once_with(Movie)
                mock_error_log.assert_called_once()
                assert result is None

    def test_search_movie_by_id_in_database(self, movie_repository: MovieRepository):
        """Test successful retrieval of a film with existing ID in the database"""

        with patch.object(movie_repository, "is_movie_in_database", return_value=True):
            mock_movie = MagicMock(spec=Movie)
            mock_movie.id = 12345
            mock_movie.title = "Test Movie"

            with patch.object(movie_repository, "movie", return_value=mock_movie):
                with patch.object(
                    movie_repository, "check_and_update", return_value=None
                ):
                    mock_response = MagicMock(spec=MovieResponseModel)
                    with patch(
                        "app.models.movie.responses.MovieResponseModel.convert",
                        return_value=mock_response,
                    ):
                        result = movie_repository.search_movie_by_id(
                            MovieRequestModel(movie_id=12345)
                        )

                        movie_repository.is_movie_in_database.assert_called_once_with(
                            12345
                        )
                        movie_repository.movie.assert_called_once_with(12345)
                        assert result == mock_response

    def test_search_movie_by_id_with_update(self, movie_repository: MovieRepository):
        """Test successful retrieval of a film with update"""

        with patch.object(movie_repository, "is_movie_in_database", return_value=True):
            mock_movie = MagicMock(spec=Movie)
            mock_movie.id = 12345

            with patch.object(movie_repository, "movie", return_value=mock_movie):
                mock_updated_response = MagicMock(spec=MovieResponseModel)
                with patch.object(
                    movie_repository,
                    "check_and_update",
                    return_value=mock_updated_response,
                ):
                    result = movie_repository.search_movie_by_id(
                        MovieRequestModel(movie_id=12345)
                    )

                    movie_repository.is_movie_in_database.assert_called_once_with(12345)
                    movie_repository.movie.assert_called_once_with(12345)
                    assert result == mock_updated_response

    def test_search_movie_by_id_not_found(self, movie_repository: MovieRepository):
        """Test if a film with the ID is not found in the database"""
        with patch.object(movie_repository, "is_movie_in_database", return_value=False):
            result = movie_repository.search_movie_by_id(
                MovieRequestModel(movie_id=99999)
            )

            movie_repository.is_movie_in_database.assert_called_once_with(99999)
            assert result is None

    def test_search_movies_by_title_success(self, movie_repository: MovieRepository):
        """Test successful retrieval of films by title"""
        mock_movie1 = MagicMock(spec=Movie)
        mock_movie1.id = 1
        mock_movie1.title = "Test Movie 1"

        mock_movie2 = MagicMock(spec=Movie)
        mock_movie2.id = 2
        mock_movie2.title = "Test Movie 2"

        mock_movies = [mock_movie1, mock_movie2]

        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_options = MagicMock()
        mock_offset = MagicMock()
        mock_limit = MagicMock()

        mock_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.options.return_value = mock_options
        mock_options.offset.return_value = mock_offset
        mock_offset.limit.return_value = mock_limit
        mock_limit.all.return_value = mock_movies

        mock_response1 = MagicMock(spec=MovieResponseModel)
        mock_response1.movie_id = 1

        mock_response2 = MagicMock(spec=MovieResponseModel)
        mock_response2.movie_id = 2

        mock_responses = [mock_response1, mock_response2]

        with (
            patch("app.repositories.repository.Session") as mock_session_class,
            patch(
                "app.models.movie.responses.MovieResponseModel.convert",
                side_effect=mock_responses,
            ),
        ):
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(movie_repository, "check_and_update", return_value=None):
                result = movie_repository.search_movies(
                    MovieSearchRequestModel(
                        search_type=SearchType.TITLE, value="Test", limit=10, offset=0
                    )
                )

                mock_session.query.assert_called_once_with(Movie)
                mock_query.filter.assert_called_once()
                mock_filter.options.assert_called_once()
                mock_options.offset.assert_called_once_with(0)
                mock_offset.limit.assert_called_once_with(10)

                assert len(result) == 2
                assert result[0] == mock_response1
                assert result[1] == mock_response2

    def test_search_movies_by_genre_success(self, movie_repository: MovieRepository):
        """Test successful retrieval of films by genre"""
        mock_movie1 = MagicMock(spec=Movie)
        mock_movie1.id = 1
        mock_movie1.title = "Action Movie"

        mock_movies = [mock_movie1]

        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_join = MagicMock()
        mock_filter = MagicMock()
        mock_options = MagicMock()
        mock_offset = MagicMock()
        mock_limit = MagicMock()

        mock_session.query.return_value = mock_query
        mock_query.join.return_value = mock_join
        mock_join.filter.return_value = mock_filter
        mock_filter.options.return_value = mock_options
        mock_options.offset.return_value = mock_offset
        mock_offset.limit.return_value = mock_limit
        mock_limit.all.return_value = mock_movies

        mock_response = MagicMock(spec=MovieResponseModel)
        mock_response.movie_id = 1

        with (
            patch("app.repositories.repository.Session") as mock_session_class,
            patch(
                "app.models.movie.responses.MovieResponseModel.convert",
                return_value=mock_response,
            ),
        ):
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(movie_repository, "check_and_update", return_value=None):
                result = movie_repository.search_movies(
                    MovieSearchRequestModel(
                        search_type=SearchType.GENRE, value="Action", limit=10, offset=0
                    )
                )

                mock_session.query.assert_called_once_with(Movie)
                mock_query.join.assert_called_once()
                mock_join.filter.assert_called_once()

                assert len(result) == 1
                assert result[0] == mock_response

    def test_search_movies_empty_db_fetch_from_api(
        self, movie_repository: MovieRepository
    ):
        """Test if no films are found in the database and are loaded by the API"""
        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_options = MagicMock()
        mock_offset = MagicMock()
        mock_limit = MagicMock()

        mock_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.options.return_value = mock_options
        mock_options.offset.return_value = mock_offset
        mock_offset.limit.return_value = mock_limit
        mock_limit.all.return_value = []

        api_movie = MovieCreateRequestModel(
            movie_id=100,
            title="API Movie",
            description="From API",
            release_date="2023-01-01",
            poster_path="/path",
            runtime=120,
            vote_average=8.5,
            genres=["Action"],
            streaming_availability=["Netflix"],
        )

        mock_api_response = [api_movie]

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(
                movie_repository.movie_api,
                "search_movies",
                return_value=mock_api_response,
            ):
                with patch.object(
                    movie_repository, "is_movie_in_database", return_value=False
                ):
                    mock_created_response = MagicMock(spec=MovieResponseModel)
                    mock_created_response.movie_id = 100

                    with patch.object(
                        movie_repository,
                        "create_movie",
                        return_value=mock_created_response,
                    ):
                        result = movie_repository.search_movies(
                            MovieSearchRequestModel(
                                search_type=SearchType.TITLE,
                                value="API",
                                limit=10,
                                offset=0,
                            )
                        )

                        movie_repository.is_movie_in_database.assert_called_with(100)
                        movie_repository.create_movie.assert_called_once()

                        assert len(result) == 1
                        assert result[0] == mock_created_response

    def test_search_movies_api_fetch_movie_already_exists(
        self, movie_repository: MovieRepository
    ):
        """Test if the API returns films that already exist in the database"""
        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_options = MagicMock()
        mock_offset = MagicMock()
        mock_limit = MagicMock()

        mock_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.options.return_value = mock_options
        mock_options.offset.return_value = mock_offset
        mock_offset.limit.return_value = mock_limit
        mock_limit.all.return_value = []

        api_movie = MovieCreateRequestModel(
            movie_id=200,
            title="Existing Movie",
            description="Already in DB",
            release_date="2023-01-01",
            poster_path="/path",
            runtime=120,
            vote_average=8.5,
            genres=["Drama"],
            streaming_availability=["Netflix"],
        )

        mock_api_response = [api_movie]

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(
                movie_repository.movie_api,
                "search_movies",
                return_value=mock_api_response,
            ):
                with patch.object(
                    movie_repository, "is_movie_in_database", return_value=True
                ):
                    mock_search_response = MagicMock(spec=MovieResponseModel)
                    mock_search_response.movie_id = 200

                    with patch.object(
                        movie_repository,
                        "search_movie_by_id",
                        return_value=mock_search_response,
                    ):
                        with patch.object(
                            movie_repository, "check_and_update", return_value=None
                        ):
                            result = movie_repository.search_movies(
                                MovieSearchRequestModel(
                                    search_type=SearchType.TITLE,
                                    value="Existing",
                                    limit=10,
                                    offset=0,
                                )
                            )

                            movie_repository.is_movie_in_database.assert_called_once_with(
                                movie_id=200
                            )
                            assert len(result) == 1
                            assert result[0] == mock_search_response

    def test_search_movies_exception(self, movie_repository: MovieRepository):
        """Test Error handling when an exception occurs"""
        mock_session = MagicMock()
        mock_session.query.side_effect = SQLAlchemyError("DatabaseError")

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_log:
                result = movie_repository.search_movies(
                    MovieSearchRequestModel(
                        search_type=SearchType.TITLE, value="Error", limit=10, offset=0
                    )
                )

                mock_session.query.assert_called_once_with(Movie)
                mock_error_log.assert_called_once()
                assert result is None

    def test_delete_movie_success(self, movie_repository: MovieRepository):
        """Test successful deletion of a film"""
        mock_movie = MagicMock(spec=Movie)
        mock_movie.id = 12345
        mock_movie.title = "Test Movie"

        mock_session = MagicMock()

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(movie_repository, "movie", return_value=mock_movie):
                result = movie_repository.delete_movie(
                    MovieDeleteRequestModel(movie_id=12345)
                )

                movie_repository.movie.assert_called_once_with(12345)
                mock_session.delete.assert_called_once_with(mock_movie)
                mock_session.commit.assert_called_once()

                assert result is True

    def test_delete_movie_not_found(self, movie_repository: MovieRepository):
        """Test deletion attempt for a non-existent film"""
        mock_session = MagicMock()

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(movie_repository, "movie", return_value=None):
                with patch(
                    "app.repositories.movie_repository.logger.warning"
                ) as mock_logger:
                    result = movie_repository.delete_movie(
                        MovieDeleteRequestModel(movie_id=99999)
                    )

                    movie_repository.movie.assert_called_once_with(99999)
                    mock_logger.assert_called_once()
                    mock_session.delete.assert_not_called()
                    mock_session.commit.assert_not_called()

                    assert result is False

    def test_delete_movie_exception(self, movie_repository: MovieRepository):
        """Test Error handling in the event of an exception during the deletion process"""
        mock_movie = MagicMock(spec=Movie)
        mock_movie.id = 12345

        mock_session = MagicMock()
        mock_session.delete.side_effect = SQLAlchemyError("DeletingError")

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(movie_repository, "movie", return_value=mock_movie):
                with patch(
                    "app.repositories.repository.__default_error_message__"
                ) as mock_error_log:
                    result = movie_repository.delete_movie(
                        MovieDeleteRequestModel(movie_id=12345)
                    )

                    movie_repository.movie.assert_called_once_with(12345)
                    mock_session.delete.assert_called_once_with(mock_movie)
                    mock_error_log.assert_called_once()
                    mock_session.commit.assert_not_called()

                    assert result is False

    def test_check_and_update_no_update_needed(self, movie_repository: MovieRepository):
        """Test when movie's last update is recent and no update is needed"""
        mock_movie = MagicMock(spec=Movie)
        mock_movie.id = 12345
        mock_movie.last_update = datetime.now() - timedelta(hours=2)
        mock_movie.title = "Recent Movie"
        mock_movie.description = "Description"
        mock_movie.release_date = datetime.now().date()
        mock_movie.poster_path = "/recent.jpg"
        mock_movie.runtime = 120
        mock_movie.vote_average = 7.0
        mock_movie.genres = []
        mock_movie.streaming_availability = []

        expected_response = MagicMock(spec=MovieResponseModel)
        expected_response.movie_id = 12345
        expected_response.title = "Recent Movie"

        with patch.object(movie_repository, "is_movie_in_database", return_value=True):
            with patch.object(
                movie_repository, "movie", return_value=mock_movie
            ) as mock_internal_movie_call:
                with patch(
                    "app.models.movie.responses.MovieResponseModel.convert",
                    return_value=expected_response,
                ) as mock_convert:
                    result = movie_repository.check_and_update(movie_id=12345)

                    movie_repository.is_movie_in_database.assert_called_once_with(12345)
                    mock_internal_movie_call.assert_called_once_with(12345)
                    mock_convert.assert_called_once_with(mock_movie)
                    assert result == expected_response
                    assert isinstance(result, MovieResponseModel)

    def test_check_and_update_update_needed(self, movie_repository: MovieRepository):
        """Test when movie's last update is outdated and update is needed"""
        mock_movie = MagicMock(spec=Movie)
        mock_movie.id = 12345
        mock_movie.last_update = datetime.now() - timedelta(hours=7)
        mock_movie.hash = "old_hash"
        mock_movie.title = "Initial Title"
        mock_movie.description = "Initial Description"
        mock_movie.release_date = (datetime.now() - timedelta(days=30)).date()
        mock_movie.poster_path = "/initial.jpg"
        mock_movie.runtime = 110
        mock_movie.vote_average = 7.0
        mock_movie.genres = []
        mock_movie.streaming_availability = []

        mock_updated_db_movie = MagicMock(spec=Movie)
        mock_updated_db_movie.id = 12345
        mock_updated_db_movie.title = "Updated Movie"
        mock_updated_db_movie.description = "Updated description"
        mock_updated_db_movie.release_date = datetime.strptime(
            "2023-01-01", "%Y-%m-%d"
        ).date()
        mock_updated_db_movie.poster_path = "/updated/path"
        mock_updated_db_movie.runtime = 130
        mock_updated_db_movie.vote_average = 9.0
        mock_updated_db_movie.genres = []
        mock_updated_db_movie.streaming_availability = []

        api_movie_request = MovieCreateRequestModel(
            movie_id=12345,
            title="Updated Movie",
            description="Updated description",
            release_date="2023-01-01",
            poster_path="/updated/path",
            runtime=130,
            vote_average=9.0,
            genres=["Action"],
            streaming_availability=["Netflix"],
        )

        expected_response_model = MagicMock(spec=MovieResponseModel)
        expected_response_model.movie_id = 12345
        expected_response_model.title = "Updated Movie"

        with patch.object(movie_repository, "is_movie_in_database", return_value=True):
            with patch.object(
                movie_repository,
                "movie",
                side_effect=[mock_movie, mock_updated_db_movie],
            ) as mock_movie_calls:
                with patch.object(
                    movie_repository.movie_api,
                    "movie_details",
                    return_value=api_movie_request,
                ):
                    with patch(
                        "app.models.movie.movie.build_movie_hash",
                        return_value="new_hash",
                    ):
                        with patch.object(
                            movie_repository, "update_movie", return_value=True
                        ) as mock_update_call:
                            with patch(
                                "app.models.movie.responses.MovieResponseModel.convert",
                                return_value=expected_response_model,
                            ) as mock_convert:
                                result = movie_repository.check_and_update(
                                    movie_id=12345
                                )

                                movie_repository.is_movie_in_database.assert_called_once_with(
                                    12345
                                )
                                assert mock_movie_calls.call_count == 2
                                mock_movie_calls.assert_any_call(12345)  # First call
                                # mock_movie_calls.assert_called_with(12345) # Last call
                                movie_repository.movie_api.movie_details.assert_called_once_with(
                                    movie_id=12345
                                )
                                mock_update_call.assert_called_once_with(
                                    request_model=api_movie_request
                                )
                                mock_convert.assert_called_once_with(
                                    mock_updated_db_movie
                                )  # Convert is called with the *updated* DB state
                                assert result == expected_response_model

    def test_check_and_update_movie_not_in_database(
        self, movie_repository: MovieRepository
    ):
        """Test when movie is not in the database"""
        with patch.object(movie_repository, "is_movie_in_database", return_value=False):
            result = movie_repository.check_and_update(movie_id=99999)
            movie_repository.is_movie_in_database.assert_called_once_with(99999)
            assert result is None

    def test_check_and_update_api_error(self, movie_repository: MovieRepository):
        """Test when API returns an error while fetching movie details"""
        mock_movie = MagicMock(spec=Movie)
        mock_movie.id = 12345
        mock_movie.last_update = datetime.now() - timedelta(hours=8)  # Outdated
        mock_movie.title = "API Error Movie"
        mock_movie.description = "Description"
        mock_movie.release_date = datetime.now().date()
        mock_movie.poster_path = "/apierror.jpg"
        mock_movie.runtime = 120
        mock_movie.vote_average = 7.0
        mock_movie.genres = []
        mock_movie.streaming_availability = []

        expected_response = MagicMock(spec=MovieResponseModel)
        expected_response.movie_id = 12345
        expected_response.title = "API Error Movie"

        with patch.object(movie_repository, "is_movie_in_database", return_value=True):
            with patch.object(
                movie_repository, "movie", return_value=mock_movie
            ) as mock_internal_movie_call:
                with patch.object(
                    movie_repository.movie_api, "movie_details", return_value=None
                ):
                    with patch(
                        "app.repositories.movie_repository.logger.warning"
                    ) as mock_logger:
                        with patch(
                            "app.models.movie.responses.MovieResponseModel.convert",
                            return_value=expected_response,
                        ) as mock_convert:
                            result = movie_repository.check_and_update(movie_id=12345)

                            movie_repository.is_movie_in_database.assert_called_once_with(
                                12345
                            )
                            mock_internal_movie_call.assert_called_once_with(12345)
                            movie_repository.movie_api.movie_details.assert_called_once_with(
                                movie_id=12345
                            )
                            mock_logger.assert_called_once_with(
                                f"API details for movie {12345} not found. Will use existing DB data."
                            )
                            mock_convert.assert_called_once_with(mock_movie)
                            assert result == expected_response
                            assert isinstance(result, MovieResponseModel)

    def test_update_movie_success(self, movie_repository: MovieRepository):
        """Test successful update of a movie"""
        request_model = MovieCreateRequestModel(
            movie_id=12345,
            title="Updated Movie",
            description="Updated description",
            release_date="2023-01-01",
            poster_path="/updated/path",
            runtime=130,
            vote_average=9.0,
            genres=["Action"],
            streaming_availability=["Netflix"],
        )

        mock_movie = MagicMock(spec=Movie)
        mock_movie.id = 12345
        mock_movie.title = "Old Movie"
        mock_movie.description = "Old description"
        mock_movie.release_date = datetime.now().date()
        mock_movie.poster_path = "/old/path"
        mock_movie.runtime = 100
        mock_movie.vote_average = 7.0
        mock_movie.genres = []
        mock_movie.streaming_availability = []

        mock_session = MagicMock()

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(movie_repository, "movie", return_value=mock_movie):
                with patch.object(
                    movie_repository, "_populate_movie_relations"
                ) as mock_populate:
                    result = movie_repository.update_movie(request_model=request_model)

                    movie_repository.movie.assert_called_once_with(movie_id=12345)
                    mock_populate.assert_called_once_with(
                        mock_movie, request_model, mock_session
                    )
                    mock_session.commit.assert_called_once()

                    assert mock_movie.title == "Updated Movie"
                    assert mock_movie.description == "Updated description"
                    assert mock_movie.poster_path == "/updated/path"
                    assert mock_movie.runtime == 130
                    assert mock_movie.vote_average == 9.0

                    assert result is True

    def test_update_movie_not_found(self, movie_repository: MovieRepository):
        """Test update attempt for a non-existent movie"""
        request_model = MovieCreateRequestModel(
            movie_id=99999,
            title="Non-existent Movie",
            description="Description of a non-existent movie",
            release_date="2023-01-01",
            poster_path="/path",
            runtime=120,
            vote_average=8.0,
            genres=["Drama"],
            streaming_availability=["Disney+"],
        )

        with patch.object(movie_repository, "movie", return_value=None):
            with patch(
                "app.repositories.movie_repository.logger.warning"
            ) as mock_logger:
                result = movie_repository.update_movie(request_model=request_model)

                movie_repository.movie.assert_called_once_with(movie_id=99999)
                mock_logger.assert_called_once()
                assert result is False

    def test_update_movie_exception(self, movie_repository: MovieRepository):
        """Test error handling when an exception occurs during update"""
        request_model = MovieCreateRequestModel(
            movie_id=12345,
            title="Updated Movie",
            description="Updated description",
            release_date="2023-01-01",
            poster_path="/updated/path",
            runtime=130,
            vote_average=9.0,
            genres=["Action"],
            streaming_availability=["Netflix"],
        )

        mock_movie = MagicMock(spec=Movie)
        mock_movie.id = 12345

        mock_session = MagicMock()
        mock_session.commit.side_effect = SQLAlchemyError("Update Error")

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(movie_repository, "movie", return_value=mock_movie):
                with patch.object(movie_repository, "_populate_movie_relations"):
                    with patch(
                        "app.repositories.repository.__default_error_message__"
                    ) as mock_error_log:
                        result = movie_repository.update_movie(
                            request_model=request_model
                        )

                        movie_repository.movie.assert_called_once_with(movie_id=12345)
                        mock_error_log.assert_called_once()
                        assert result is False

    def test_update_movie_invalid_date(self, movie_repository: MovieRepository):
        """Test updating a movie with invalid release date"""
        request_model = MovieCreateRequestModel(
            movie_id=12345,
            title="Updated Movie",
            description="Updated description",
            release_date="invalid-date",
            poster_path="/updated/path",
            runtime=130,
            vote_average=9.0,
            genres=["Action"],
            streaming_availability=["Netflix"],
        )

        mock_movie = MagicMock(spec=Movie)
        mock_movie.id = 12345
        mock_movie.title = "Old Movie"

        mock_session = MagicMock()
        mock_date = datetime(2023, 5, 6)

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(movie_repository, "movie", return_value=mock_movie):
                with patch.object(movie_repository, "_populate_movie_relations"):
                    with patch(
                        "app.repositories.movie_repository.datetime"
                    ) as mock_datetime:
                        mock_datetime.now.return_value = mock_date
                        mock_datetime.strptime.side_effect = ValueError("Invalid date")

                        result = movie_repository.update_movie(
                            request_model=request_model
                        )

                        assert mock_movie.release_date == mock_date.date()
                        assert result is True

    def test_is_movie_in_database_found(self, movie_repository: MovieRepository):
        """Test if the film is found in the database"""
        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_filter = MagicMock()

        mock_session.query.return_value = mock_query
        mock_query.filter_by.return_value = mock_filter
        mock_filter.first.return_value = MagicMock(spec=Movie)

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            result = movie_repository.is_movie_in_database(movie_id=12345)

            mock_session.query.assert_called_once_with(Movie)
            mock_query.filter_by.assert_called_once_with(id=12345)
            mock_filter.first.assert_called_once()

            assert result is True

    def test_is_movie_in_database_not_found(self, movie_repository: MovieRepository):
        """Test if the film is not found in the database"""
        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_filter = MagicMock()

        mock_session.query.return_value = mock_query
        mock_query.filter_by.return_value = mock_filter
        mock_filter.first.return_value = None

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            result = movie_repository.is_movie_in_database(movie_id=99999)

            mock_session.query.assert_called_once_with(Movie)
            mock_query.filter_by.assert_called_once_with(id=99999)
            mock_filter.first.assert_called_once()

            assert result is False

    def test_is_movie_in_database_exception(self, movie_repository: MovieRepository):
        """Test Error handling in the event of an exception"""
        mock_session = MagicMock()
        mock_session.query.side_effect = SQLAlchemyError("DatabaseError")

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_log:
                result = movie_repository.is_movie_in_database(movie_id=12345)

                mock_session.query.assert_called_once_with(Movie)
                mock_error_log.assert_called_once()

                assert result is False

    def test_popular_movies_from_database(self, movie_repository: MovieRepository):
        """Test successful retrieval of popular films from the database"""
        mock_session = MagicMock()
        mock_query = MagicMock()

        mock_popular_movie = MagicMock()
        mock_popular_movie.movie_id = 12345
        mock_popular_movie.last_updated = datetime.now() - timedelta(hours=12)

        mock_session.query.return_value = mock_query
        mock_query.all.return_value = [mock_popular_movie]

        mock_response = MagicMock(spec=MovieResponseModel)
        mock_response.movie_id = 12345

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(
                movie_repository, "search_movie_by_id", return_value=mock_response
            ) as mock_search:
                result = movie_repository.popular_movies()

                mock_session.query.assert_called_once()

                assert mock_search.call_count == 1
                actual_arg = mock_search.call_args.kwargs["request_model"]
                assert actual_arg.movie_id == 12345

                assert len(result) == 1
                assert result[0] == mock_response

    def test_popular_movies_empty_database(self, movie_repository: MovieRepository):
        """Test if there are no popular films in the database (API call required)"""
        mock_session = MagicMock()
        mock_query = MagicMock()

        mock_session.query.return_value = mock_query
        mock_query.all.return_value = []

        mock_api_results = [MagicMock(spec=MovieResponseModel)]

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(
                movie_repository,
                "_fetch_or_update_popular_movies",
                return_value=mock_api_results,
            ):
                result = movie_repository.popular_movies()

                mock_session.query.assert_called_once()
                movie_repository._fetch_or_update_popular_movies.assert_called_once()

                assert result == mock_api_results

    def test_popular_movies_outdated(self, movie_repository: MovieRepository):
        """Test when popular movies are out of date (older than 24 hours)"""
        mock_session = MagicMock()
        mock_query = MagicMock()
        mock_delete = MagicMock()

        mock_popular_movie = MagicMock()
        mock_popular_movie.movie_id = 12345
        mock_popular_movie.last_updated = datetime.now() - timedelta(hours=25)

        mock_session.query.return_value = mock_query
        mock_query.all.return_value = [mock_popular_movie]
        mock_query.delete.return_value = mock_delete

        mock_api_results = [MagicMock(spec=MovieResponseModel)]

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(
                movie_repository,
                "_fetch_or_update_popular_movies",
                return_value=mock_api_results,
            ):
                result = movie_repository.popular_movies()

                mock_session.query.assert_called()
                mock_query.delete.assert_called_once()
                mock_session.commit.assert_called_once()
                movie_repository._fetch_or_update_popular_movies.assert_called_once()

                assert result == mock_api_results

    def test_popular_movies_exception(self, movie_repository: MovieRepository):
        """Test Error handling for exceptions during the retrieval of popular movies"""
        mock_session = MagicMock()
        mock_session.query.side_effect = SQLAlchemyError("Database Error")

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_log:
                result = movie_repository.popular_movies()

                mock_session.query.assert_called_once()
                mock_error_log.assert_called_once()
                assert result is None

    def test_fetch_or_update_popular_movies(self, movie_repository: MovieRepository):
        """Test successful retrieval and updating of popular films from the API"""
        mock_session = MagicMock()

        mock_api_movie = MovieCreateRequestModel(
            movie_id=12345,
            title="Popular Movie",
            description="Description",
            release_date="2023-01-01",
            poster_path="/path",
            runtime=120,
            vote_average=8.5,
            genres=["Action"],
            streaming_availability=["Netflix"],
        )

        mock_api_response = [mock_api_movie]
        mock_movie_response = MagicMock(spec=MovieResponseModel)
        mock_movie_response.movie_id = 12345

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(
                movie_repository.movie_api,
                "popular_movies",
                return_value=mock_api_response,
            ):
                with patch.object(
                    movie_repository, "is_movie_in_database", return_value=False
                ):
                    with patch.object(
                        movie_repository,
                        "create_movie",
                        return_value=mock_movie_response,
                    ):
                        result = movie_repository._fetch_or_update_popular_movies()

                        movie_repository.movie_api.popular_movies.assert_called_once()
                        movie_repository.is_movie_in_database.assert_called_once_with(
                            movie_id=12345
                        )
                        movie_repository.create_movie.assert_called_once()
                        mock_session.add.assert_called_once()
                        mock_session.commit.assert_called_once()

                        assert len(result) == 1
                        assert result[0] == mock_movie_response

    def test_fetch_or_update_popular_movies_no_api_results(
        self, movie_repository: MovieRepository
    ):
        """Test if the API does not deliver popular movies"""
        mock_session = MagicMock()

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch.object(
                movie_repository.movie_api, "popular_movies", return_value=None
            ):
                with patch(
                    "app.repositories.movie_repository.logger.warning"
                ) as mock_logger:
                    result = movie_repository._fetch_or_update_popular_movies()

                    movie_repository.movie_api.popular_movies.assert_called_once()
                    mock_logger.assert_called_once()
                    assert result is None
