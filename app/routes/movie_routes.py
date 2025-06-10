from typing import List

from flask import Blueprint, request, jsonify, render_template, abort
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
import os

from app.repositories import movie_repo, movie_rating_repo
from app.services.movie import (
    tmdb_interface,
    movie_recommendation_service,
)
from app.models.movie.requests import (
    MovieRatingRequestModel,
    MovieRequestModel,
    MovieSearchRequestModel,
)
from app.models.movie.responses import MovieRatingResponseModel
from loguru import logger
from app.utils.enums import SearchType

bp = Blueprint("movie_routes", __name__, url_prefix="/movies")

# Check if we are in documentation generation mode
is_generating_docs = os.environ.get("GENERATING_DOCS") == "true"

# Initialize repositories and services only if not generating docs
_movie_repository = None if is_generating_docs else movie_repo()
_movie_rating_repository = None if is_generating_docs else movie_rating_repo()
_movie_recommendation_service = (
    None if is_generating_docs else movie_recommendation_service()
)
_movie_api = None if is_generating_docs else tmdb_interface()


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
        movie = _movie_repository._movie(movie_id)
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

        # Create request model and save rating
        request_model = MovieRatingRequestModel(
            user_id=current_user_id, movie_id=movie_id, rating=rating_value
        )
        rating_response: MovieRatingResponseModel = _movie_rating_repository.add_rating(
            request_model
        )

        rating_dict = {
            "user_id": rating_response.user_id,
            "movie_id": rating_response.movie_id,
            "rating": rating_response.rating,
            "timestamp": rating_response.timestamp,
        }

        return jsonify({"rating": rating_dict}), 200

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
def movie_rating(movie_id):
    """
    Get the current user's rating for a specific movie.

    JWT auth token is optional. If provided, returns the user's rating.
    If not provided, returns null for user_rating.
    """
    try:
        # Check if movie exists
        movie = _movie_repository._movie(movie_id)
        if not movie:
            logger.warning(
                f"Attempt to get rating for non-existent movie ID: {movie_id}"
            )
            return jsonify({"error": "Movie not found"}), 404

        # Get current user from JWT token (if any)
        current_user_id = get_jwt_identity()

        # Using conditional logic for user rating response and logging
        if current_user_id:
            # User exists, retrieve rating
            rating_response: MovieRatingResponseModel = (
                _movie_rating_repository.user_rating_for_movie(
                    current_user_id, movie_id
                )
            )

            logger.info(
                f"Retrieved rating for user {current_user_id} on movie {movie_id}: {rating_response.rating}"
                if rating_response
                else f"No rating found for user {current_user_id} on movie {movie_id}"
            )

            user_rating = None
            if rating_response:
                user_rating = {
                    "user_id": rating_response.user_id,
                    "movie_id": rating_response.movie_id,
                    "rating": rating_response.rating,
                    "timestamp": rating_response.timestamp,
                }
        else:
            # No authenticated user
            user_rating = None
            logger.info("No user authenticated, returning null rating")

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


@bp.route("/user-ratings", methods=["GET"])
@jwt_required()
@swag_from(
    {
        "tags": ["Movies"],
        "summary": "Get all ratings from the current user",
        "responses": {
            200: {
                "description": "List of user ratings",
                "schema": {"$ref": "#/components/schemas/UserMovieRatingsResponse"},
            },
            401: {"description": "Unauthorized"},
            500: {"description": "Server error"},
        },
    }
)
def user_ratings():
    """
    Get all movie ratings from the current user.

    Required JWT auth token in cookie.
    """
    try:
        # Get current user from JWT token
        current_user_id = get_jwt_identity()
        if not current_user_id:
            logger.warning("Unauthorized attempt to get user ratings")
            return jsonify({"error": "Unauthorized"}), 401

        # Retrieve all ratings for the current user
        ratings_response: List[MovieRatingResponseModel] = (
            _movie_rating_repository.user_ratings(current_user_id)
        )

        ratings_dict = [
            {
                "user_id": rating.user_id,
                "movie_id": rating.movie_id,
                "rating": rating.rating,
                "timestamp": rating.timestamp,
            }
            for rating in ratings_response
        ]

        return jsonify({"ratings": ratings_dict, "total_count": len(ratings_dict)}), 200

    except Exception as e:
        logger.error(f"Error while getting user ratings: {e}")
        return jsonify(
            {"error": "An error occurred while processing your request"}
        ), 500


@bp.route("/movie/<int:movie_id>")
@swag_from(
    {
        "tags": ["Home"],
        "summary": "Render movie details page",
        "parameters": [
            {
                "name": "movie_id",
                "in": "path",
                "required": True,
                "type": "integer",
                "description": "ID of the movie to display",
            },
        ],
        "responses": {
            200: {"description": "Movie details page content"},
            404: {"description": "Movie not found"},
        },
    }
)
def movie_detail(movie_id):
    """
    Handles GET requests for a single movie's detail page.
    """
    movie = None
    if _movie_repository:
        try:
            movie = _movie_repository.search_movie_by_id(
                MovieRequestModel(movie_id=movie_id)
            )
        except Exception as e:
            logger.error(f"Error fetching movie {movie_id}: {e}")

    if not movie:
        return abort(404, "Movie not found")

    similar_movies = []
    # Similar movies algo
    # If title contains ":", use the part before the colon, eg "The Matrix: Reloaded" -> "The Matrix"
    # If not, use the first 3 words of the title
    # Search for movies with a similar title
    # Filter out the original movie and limit to 5
    if _movie_repository:
        try:
            original_title = movie.title
            search_query = ""

            if ":" in original_title:
                search_query = original_title.split(":", 1)[0].strip()

            if not search_query or len(search_query) < 4:
                search_query = " ".join(original_title.split()[:3])

            if len(search_query) >= 4:
                search_request = MovieSearchRequestModel(
                    value=search_query, search_type=SearchType.TITLE, limit=6
                )
                search_results = _movie_repository.search_movies(search_request)

                if search_results:
                    similar_movies = [
                        m for m in search_results if m.movie_id != movie_id
                    ][:5]
        except Exception as e:
            logger.error(f"Error fetching similar movies for movie ID {movie_id}: {e}")

    return render_template(
        "movie_detail.html",
        movie=movie,
        movie_id=movie_id,
        similar_movies=similar_movies,
    )
