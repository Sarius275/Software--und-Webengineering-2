import pytest

from app.models.movie.requests import MovieCreateRequestModel
from app.services.movie.tmdb_service import TMDBInterface
from app.utils.enums import SearchType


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
        """Test fetching movie details by ID"""
        # Fight Club (1999)
        test_movie_id = 550
        movie = tmdb_interface.movie_details(test_movie_id)
        assert movie is not None
        assert isinstance(movie, MovieCreateRequestModel)
        assert movie.movie_id == test_movie_id
        assert movie.title == "Fight Club"
        assert len(movie.description) > 0
        assert "1999" in movie.release_date
        assert movie.runtime > 0
        assert movie.poster_path is not None
        assert movie.vote_average > 0

    def test_search_movies_by_title(self, tmdb_interface):
        """Test searching for movies by title"""
        search_query = "matrix"
        movies = tmdb_interface.search_movies(SearchType.TITLE, search_query)
        assert len(movies) > 0
        assert all(isinstance(movie, MovieCreateRequestModel) for movie in movies)
        assert any("matrix" in movie.title.lower() for movie in movies)

    def test_search_movies_by_genre(self, tmdb_interface):
        """Test searching for movies by genre"""
        # Science Fiction genre
        genre_id = "878"
        movies = tmdb_interface.search_movies(SearchType.GENRE, genre_id)
        assert len(movies) > 0
        assert all(isinstance(movie, MovieCreateRequestModel) for movie in movies)

    def test_popular_movies(self, tmdb_interface):
        """Test fetching popular movies"""
        movies = tmdb_interface.popular_movies()
        assert len(movies) > 0
        assert all(isinstance(movie, MovieCreateRequestModel) for movie in movies)
        for movie in movies[:3]:
            assert movie.movie_id is not None
            assert movie.title is not None
            assert movie.release_date is not None

    def test_streaming_availability(self, tmdb_interface):
        """Test fetching streaming availability for a movie"""
        test_movie_id = 550  # Fight Club
        providers = tmdb_interface.streaming_availability(test_movie_id)

        # We can't assert specific providers as they change over time
        # We can only check that the function returns a list of providers
        assert isinstance(providers, list)

    def test_error_handling(self, tmdb_interface):
        """Test error handling for API failures"""
        test_movie_id = 99999999
        movie = tmdb_interface.movie_details(test_movie_id)
        assert movie is None

    def test_pagination(self, tmdb_interface):
        """Test pagination for multi-page results"""
        movies = tmdb_interface.popular_movies(total_pages=2)
        assert len(movies) > 20
        assert all(isinstance(movie, MovieCreateRequestModel) for movie in movies)
