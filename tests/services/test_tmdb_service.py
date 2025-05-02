import pytest
from unittest.mock import patch
from app.services.tmdb_service import TMDBInterface, SearchType


class TestTMDBInterface:
    @pytest.fixture
    def tmdb_interface(self) -> TMDBInterface:
        """Fixture to initialize the TMDBInterface."""
        return TMDBInterface()

    @patch("app.services.tmdb_service.default_request")
    def test_get_movie_by_id_success(self, mock_request, tmdb_interface):
        """Tests fetching a movie by ID successfully."""
        mock_request.side_effect = [
            {
                "id": 123,
                "title": "Test Movie",
                "overview": "Test Description",
                "release_date": "2023-01-01",
                "runtime": 120,
                "poster_path": "/test.jpg",
                "genres": [{"name": "Action"}],
                "vote_average": 8.5,
            },
            {"results": {"US": {"flatrate": [{"provider_name": "Netflix"}]}}},
        ]

        result = tmdb_interface.get_movie_by_id(123)

        assert result is not None
        assert result.movie_id == 123
        assert result.title == "Test Movie"
        assert result.description == "Test Description"
        assert result.genres == ["Action"]
        assert mock_request.call_count == 2
        mock_request.assert_any_call(
            "https://api.themoviedb.org/3/movie/123",
            {"api_key": "ceceaae7380369b8160687c208758f2f", "language": "de-DE"},
        )
        mock_request.assert_any_call(
            "https://api.themoviedb.org/3/movie/123/watch/providers",
            {"api_key": "ceceaae7380369b8160687c208758f2f"},
        )

    @patch("app.services.tmdb_service.default_request")
    def test_get_movie_by_id_failure(self, mock_request, tmdb_interface):
        """Tests handling of a failed movie fetch by ID."""
        mock_request.return_value = None

        result = tmdb_interface.get_movie_by_id(123)

        assert result is None
        mock_request.assert_called_once()

    @patch("app.services.tmdb_service.default_request")
    def test_get_popular_movies_success(self, mock_request, tmdb_interface):
        """Tests fetching popular movies successfully."""
        mock_request.side_effect = [
            {
                "results": [
                    {
                        "id": 1,
                        "title": "Popular Movie 1",
                        "overview": "Description 1",
                        "release_date": "2023-01-01",
                        "runtime": 100,
                        "poster_path": "/movie1.jpg",
                        "genres": [{"name": "Comedy"}],
                        "vote_average": 7.5,
                    },
                    {
                        "id": 2,
                        "title": "Popular Movie 2",
                        "overview": "Description 2",
                        "release_date": "2023-01-02",
                        "runtime": 110,
                        "poster_path": "/movie2.jpg",
                        "genres": [{"name": "Drama"}],
                        "vote_average": 8.0,
                    },
                ]
            },
            {"results": {"US": {"flatrate": [{"provider_name": "Netflix"}]}}},
            {"results": {"US": {"flatrate": [{"provider_name": "Hulu"}]}}},
        ]

        result = tmdb_interface.get_popular_movies(page=1)

        assert len(result) == 2
        assert result[0].title == "Popular Movie 1"
        assert result[1].genres == ["Drama"]
        assert mock_request.call_count == 3

    @patch("app.services.tmdb_service.default_request")
    def test_search_movies_by_title(self, mock_request, tmdb_interface):
        """Tests searching movies by title."""
        mock_request.side_effect = [
            {
                "results": [
                    {
                        "id": 10,
                        "title": "Search Result 1",
                        "overview": "Overview 1",
                        "release_date": "2023-01-01",
                        "runtime": 90,
                        "poster_path": "/result1.jpg",
                        "genres": [{"name": "Thriller"}],
                        "vote_average": 6.5,
                    }
                ]
            },
            {"results": {"US": {"flatrate": [{"provider_name": "Netflix"}]}}},
        ]

        result = tmdb_interface.search_movies(SearchType.TITLE, "Test Title")

        assert len(result) == 1
        assert result[0].title == "Search Result 1"
        assert result[0].genres == ["Thriller"]
        assert mock_request.call_count == 2
        mock_request.assert_any_call(
            "https://api.themoviedb.org/3/search/movie",
            {
                "search_type.value": "Test Title",
                "api_key": "ceceaae7380369b8160687c208758f2f",
                "language": "de-DE",
            },
        )
        mock_request.assert_any_call(
            "https://api.themoviedb.org/3/movie/10/watch/providers",
            {"api_key": "ceceaae7380369b8160687c208758f2f"},
        )

    @patch("app.services.tmdb_service.default_request")
    def test_streaming_availability_success(self, mock_request, tmdb_interface):
        """Tests fetching streaming availability for a movie."""
        mock_request.return_value = {
            "results": {
                "US": {
                    "flatrate": [{"provider_name": "Netflix"}],
                }
            }
        }

        result = tmdb_interface.streaming_availability(123)

        assert isinstance(result, list)  # Überprüft, ob eine Liste zurückgegeben wird
        assert len(result) > 0  # Überprüft, ob die Liste nicht leer ist
        assert any(provider["provider_name"] == "Netflix" for provider in result)
        mock_request.assert_called_once_with(
            "https://api.themoviedb.org/3/movie/123/watch/providers",
            {"api_key": "ceceaae7380369b8160687c208758f2f"},
        )
