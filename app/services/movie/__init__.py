# Export only the essential functions and classes
__all__ = ["tmdb_interface", "movie_recommendation_service"]

# Import only the class for type annotation
from app.services.movie.tmdb_service import TMDBInterface

# Global variables for singleton instances
_tmdb_interface = None
_movie_recommendation_service = None


def tmdb_interface() -> TMDBInterface:
    """Get the TMDB interface singleton instance"""
    global _tmdb_interface
    if _tmdb_interface is None:
        # Lazy import to avoid circular dependency
        from app.services.movie.tmdb_service import TMDBInterface

        _tmdb_interface = TMDBInterface()
    return _tmdb_interface


def movie_recommendation_service():
    """Get the movie recommendation service singleton instance"""
    global _movie_recommendation_service
    if _movie_recommendation_service is None:
        # Lazy import to avoid circular dependency
        from app.services.movie.movie_recommendation_services import (
            MovieRecommendationService,
        )

        _movie_recommendation_service = MovieRecommendationService()
    return _movie_recommendation_service
