from app.services.movie.movie_recommendation_services import MovieRecommendationService
from app.services.movie.tmdb_service import TMDBInterface

__all__ = ["TMDBInterface", "MovieRecommendationService", "tmdb_interface"]

_tmdb_interface = None


def tmdb_interface() -> TMDBInterface | None:
    global _tmdb_interface
    if _tmdb_interface is None:
        _tmdb_interface = TMDBInterface()
    return _tmdb_interface
