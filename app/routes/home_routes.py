import os  # Add os import
from flask import Blueprint, render_template
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from

from app.repositories import movie_repo  # Import movie_repo
from loguru import logger  # Import logger

bp = Blueprint("home_routes", __name__)

# Initialize repository conditionally
_movie_repository = None
if os.environ.get("GENERATING_DOCS") != "true":
    try:
        _movie_repository = movie_repo()
    except Exception as e:
        logger.error(f"Error initializing MovieRepository in home_routes: {e}")


@bp.route("/")
@swag_from(
    {
        "tags": ["Home"],
        "summary": "Render home page",
        "responses": {200: {"description": "Home page content"}},
    }
)
def index():
    """
    Hands GET requests to the root URL (/).

    Returns:
        Response: Render HTML template for home page
    """
    popular_movies_data = []
    if _movie_repository:
        try:
            popular_movies_data = _movie_repository.popular_movies()
            if popular_movies_data is None:
                popular_movies_data = []
                logger.warning(
                    "Popular movies data was None, defaulting to empty list."
                )
            # else:
            #     logger.info(f"Fetched {len(popular_movies_data)} popular movies. Logging details:")
            #     # (method) def popular_movies(session: Session) -> (list[MovieResponseModel] | None)
            #     for movie_idx, movie_item in enumerate(popular_movies_data):
            #         if movie_item:
            #             print(movie_item)
            #         else:
            #             logger.warning(f"Movie item at index {movie_idx} is None.")

        except Exception as e:
            logger.error(f"Error fetching popular movies: {e}")

    # user_is_authenticated is automatically injected by the context processor
    return render_template(
        "index.html", active_page="home", popular_movies=popular_movies_data
    )


@bp.route("/explore")
@swag_from(
    {
        "tags": ["Home"],
        "summary": "Render explore page",
        "responses": {200: {"description": "Explore page content"}},
    }
)
def explore():
    """
    Handles GET requests to the explore page.

    Returns:
        Response: Render HTML template for explore page
    """
    return render_template("explore.html", active_page="explore")


@bp.route("/recommendations")
@jwt_required(optional=True)
@swag_from(
    {
        "tags": ["Movies"],
        "summary": "Render recommendations page",
        "responses": {
            200: {
                "description": "Recommendation list",
                "schema": {"$ref": "#/components/schemas/MovieSearchResponse"},
            }
        },
    }
)
def recommendations():
    """
    Handles GET requests to the recommendations page.
    JWT is optional, so it will work for both authenticated and unauthenticated users.

    Returns:
        Response: Render HTML template for recommendations page
    """
    current_user = get_jwt_identity()

    # Example of conditional content based on authentication
    recommendation_type = "personalized" if current_user else "general"

    return render_template(
        "recommendations.html",
        active_page="recommendations",
        recommendation_type=recommendation_type,
    )


@bp.route("/groups")
def groups():
    """
    Handles GET requests to the groups page.

    Returns:
        Response: Render HTML template for groups page
    """
    return render_template("groups.html", active_page="groups")
