from flask import Blueprint, render_template
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from

bp = Blueprint("home_routes", __name__)


@bp.route("/")
@swag_from(
    {
        "tags": ["Home"],
        "summary": "Home page",
        "description": "Main landing page of the application",
        "responses": {200: {"description": "Successfully rendered home page"}},
    }
)
def index():
    """
    Hands GET requests to the root URL (/).

    Returns:
        Response: Render HTML template for home page
    """
    # user_is_authenticated is automatically injected by the context processor
    return render_template("index.html", active_page="home")


@bp.route("/explore")
@swag_from(
    {
        "tags": ["Movies"],
        "summary": "Explore movies",
        "description": "Browse and discover movies",
        "responses": {
            200: {
                "description": "Movie exploration page",
                "schema": {"$ref": "./schemas/movie_schema.yaml#/MovieSearchResponse"},
            }
        },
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
        "summary": "Get movie recommendations",
        "description": "Personalized movie recommendations for logged-in users, general recommendations for others",
        "security": [{"bearer": []}],
        "responses": {
            200: {
                "description": "Movie recommendations",
                "schema": {
                    "$ref": "./schemas/movie_schema.yaml#/MovieRecommendationResponse"
                },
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
