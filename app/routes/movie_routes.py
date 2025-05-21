from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from

from app.repositories import get_db_connector, get_movie_repository
from app.repositories.movie_rating_repository import MovieRatingRepository
from app.services.movie import TMDBInterface
from app.services.movie.movie_rating_service import MovieRatingService
from app.services.movie.movie_recommendation_services import MovieRecommendationService
from loguru import logger

bp = Blueprint("movie_routes", __name__, url_prefix="/movies")

# Global variables for singleton instances
_db_connector = None
_movie_api = None
_movie_repository = None
_movie_rating_repository = None
_movie_rating_service = None
_movie_recommendation_service = None


# Lazy initialization functions to ensure singleton pattern
def get_movie_api():
    """Get the TMDBInterface singleton instance"""
    global _movie_api
    if _movie_api is None:
        _movie_api = TMDBInterface()
    return _movie_api


def get_movie_rating_repository():
    """Get the MovieRatingRepository singleton instance"""
    global _movie_rating_repository
    if _movie_rating_repository is None:
        _movie_rating_repository = MovieRatingRepository(database=get_db_connector())
    return _movie_rating_repository


def get_movie_rating_service():
    """Get the MovieRatingService singleton instance"""
    global _movie_rating_service
    if _movie_rating_service is None:
        _movie_rating_service = MovieRatingService(
            movie_rating_repository=get_movie_rating_repository()
        )
    return _movie_rating_service


def get_movie_recommendation_service():
    """Get the MovieRecommendationService singleton instance"""
    global _movie_recommendation_service
    if _movie_recommendation_service is None:
        _movie_recommendation_service = MovieRecommendationService(
            movie_repository=get_movie_repository(),
            movie_rating_repository=get_movie_rating_repository(),
        )
    return _movie_recommendation_service


@bp.route("/<int:movie_id>/rate", methods=["POST"])
@jwt_required()
@swag_from(
    {
        "tags": ["Movies"],
        "summary": "Rate a movie (like or dislike)",
        "parameters": [
            {
                "name": "movie_id",
                "in": "path",
                "required": True,
                "type": "integer",
                "description": "ID of the movie to rate",
            },
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {"$ref": "#/components/schemas/MovieRatingRequest"},
                "description": "Rating data",
            },
        ],
        "responses": {
            200: {
                "description": "Rating successfully added or updated",
                "schema": {"$ref": "#/components/schemas/MovieRatingResponse"},
            },
            400: {"description": "Invalid request parameters"},
            401: {"description": "Unauthorized"},
            404: {"description": "Movie not found"},
            500: {"description": "Server error"},
        },
    }
)
def rate_movie(movie_id):
    """
    Rate a movie with a like or dislike.

    Required JWT auth token in cookie.
    """
    try:
        # Get current user from JWT token
        current_user_id = get_jwt_identity()
        if not current_user_id:
            logger.warning("Unauthorized attempt to rate movie")
            return jsonify({"error": "Unauthorized"}), 401

        # Check if movie exists
        movie = get_movie_repository().movie(movie_id)
        if not movie:
            logger.warning(f"Attempt to rate non-existent movie ID: {movie_id}")
            return jsonify({"error": "Movie not found"}), 404

        # Get rating value from request
        request_data = request.get_json()
        if not isinstance(request_data, dict) or "rating" not in request_data:
            logger.warning(f"Invalid rating request format: {request_data}")
            return jsonify({"error": "Rating value is required"}), 400

        rating_value = request_data.get("rating")
        if not isinstance(rating_value, bool):
            logger.warning(f"Invalid rating type: {type(rating_value)}")
            return jsonify(
                {"error": "Rating must be a boolean value (true/false)"}
            ), 400

        # Create and save rating
        rating_response = get_movie_rating_service().rate_movie(
            user_id=current_user_id, movie_id=movie_id, rating=rating_value
        )

        logger.info(
            f"User {current_user_id} rated movie {movie_id}: {'Like' if rating_value else 'Dislike'}"
        )

        return jsonify(
            {
                "success": True,
                "user_id": rating_response.user_id,
                "movie_id": rating_response.movie_id,
                "rating": rating_response.rating,
            }
        )

    except Exception as e:
        logger.error(f"Error while rating movie {movie_id}: {e}")
        return jsonify(
            {"error": "An error occurred while processing your request"}
        ), 500


@bp.route("/<int:movie_id>/rating", methods=["GET"])
@jwt_required(optional=True)
@swag_from(
    {
        "tags": ["Movies"],
        "summary": "Get the current user's rating for a movie",
        "parameters": [
            {
                "name": "movie_id",
                "in": "path",
                "required": True,
                "type": "integer",
                "description": "ID of the movie",
            },
        ],
        "responses": {
            200: {
                "description": "Rating information",
                "schema": {"$ref": "#/components/schemas/MovieRatingInfo"},
            },
            404: {"description": "Movie not found"},
            500: {"description": "Server error"},
        },
    }
)
def get_movie_rating(movie_id):
    """
    Get the current user's rating for a specific movie.

    JWT auth token is optional. If provided, returns the user's rating.
    If not provided, returns null for user_rating.
    """
    try:
        # Check if movie exists
        movie = get_movie_repository().movie(movie_id)
        if not movie:
            logger.warning(
                f"Attempt to get rating for non-existent movie ID: {movie_id}"
            )
            return jsonify({"error": "Movie not found"}), 404

        # Get current user from JWT token (if any)
        current_user_id = get_jwt_identity()
        user_rating = None

        if current_user_id:
            rating = get_movie_rating_service().get_user_rating_for_movie(
                current_user_id, movie_id
            )
            user_rating = rating.rating if rating else None

        return jsonify(
            {
                "movie_id": movie_id,
                "user_rating": user_rating,
            }
        )

    except Exception as e:
        logger.error(f"Error while getting rating for movie {movie_id}: {e}")
        return jsonify(
            {"error": "An error occurred while processing your request"}
        ), 500
