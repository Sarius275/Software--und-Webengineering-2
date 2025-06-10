import pytest
from app.models.movie.requests import MovieCreateRequestModel
from app.services.movie.tmdb_service import TMDBInterface
from app.utils.enums import SearchType
from app.models.streaming_services.requests.streaming_provider_request_model import (
    StreamingProviderRequestModel,
)


@pytest.mark.integration
class TestTMDBInterfaceIntegration:
    """Integration tests for the TMDBInterface class"""

    @pytest.fixture(scope="class")
    def tmdb_interface(self):
        """Create a TMDBInterface instance for testing"""
        return TMDBInterface()

    def test_initialization(self, tmdb_interface):
        """Test that the TMDBInterface initializes correctly with genre mappings"""
        assert tmdb_interface is not None
        assert isinstance(tmdb_interface, TMDBInterface)
        assert tmdb_interface.api_key is not None
        assert tmdb_interface.base_url is not None
        assert isinstance(tmdb_interface.genre_id_to_name, dict)
        assert len(tmdb_interface.genre_id_to_name) > 0

    def test_movie_details(self, tmdb_interface):
        """Test fetching detailed information for a specific movie by its ID"""
        # Fight Club (1999)
        test_movie_id = 550

        movie = tmdb_interface.movie_details(test_movie_id)

        assert movie is not None
        assert isinstance(movie, MovieCreateRequestModel)
        assert movie.movie_id == test_movie_id
        assert "Fight Club" in movie.title
        assert len(movie.description) > 0
        assert movie.release_date is not None
        assert movie.runtime > 0

    def test_search_movies_by_title(self, tmdb_interface):
        """Test searching for movies by title"""
        query = "Inception"

        movies = tmdb_interface.search_movies(
            search_type=SearchType.TITLE,
            query_value=query,
        )

        assert movies is not None
        assert len(movies) > 0
        movie = movies[0]
        assert isinstance(movie, MovieCreateRequestModel)
        assert movie.movie_id is not None
        assert movie.title is not None
        assert isinstance(movie.genres, list)

    """"
    def test_search_movies_by_genre(self, tmdb_interface):
        """ "Test searching for movies by genre" """
        query = 28 # Genre ID for Action

        movies = tmdb_interface.search_movies(
            search_type=SearchType.GENRE,
            query_value=query,
        )

        assert movies is not None
        assert len(movies) > 0
        for movie in movies[:3]:
            assert isinstance(movie, MovieCreateRequestModel)
            assert movie.movie_id is not None
    """

    def test_popular_movies(self, tmdb_interface):
        """Test retrieving popular movies"""
        movies = tmdb_interface.popular_movies()

        assert movies is not None
        assert len(movies) > 0
        for movie in movies[:3]:
            assert isinstance(movie, MovieCreateRequestModel)
            assert movie.movie_id is not None
            assert movie.title is not None
            assert movie.vote_average >= 0

    def test_pagination(self, tmdb_interface):
        """Test pagination when fetching multiple pages of movies"""
        movies_two_pages = tmdb_interface.popular_movies(total_pages=2)
        movies_one_page = tmdb_interface.popular_movies(total_pages=1)
        assert len(movies_two_pages) > len(movies_one_page)
        assert len(movies_one_page) > 0

    def test_streaming_availability(self, tmdb_interface):
        """Test retrieving streaming availability for a movie"""
        # The Avengers (2012)
        test_movie_id = 24428

        providers = tmdb_interface.streaming_availability(test_movie_id)
        assert isinstance(providers, list)
        if providers:
            for provider in providers:
                assert isinstance(provider, StreamingProviderRequestModel)
