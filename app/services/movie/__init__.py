__all__ = ["tmdb_interface", "movie_recommendation_service"]


_tmdb_interface = None
_movie_recommendation_service = None


def tmdb_interface():
    """Get the TMDB interface singleton instance"""
    global _tmdb_interface
    if _tmdb_interface is None:
        from app.services.movie.tmdb_service import TMDBInterface

        _tmdb_interface = TMDBInterface()
    return _tmdb_interface


def movie_recommendation_service():
    """Get the movie recommendation service singleton instance"""
    global _movie_recommendation_service
    if _movie_recommendation_service is None:
        from app.services.movie.movie_recommendation_services import (
            MovieRecommendationService,
        )

        _movie_recommendation_service = MovieRecommendationService()
    return _movie_recommendation_service
