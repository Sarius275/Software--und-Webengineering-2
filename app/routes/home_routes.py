import os
from flask import Blueprint, render_template, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from

from app.repositories import movie_repo, user_repo
from app.services.movie import movie_recommendation_service
from app.utils.enums import SearchType
from app.models.movie.requests import MovieSearchRequestModel

from loguru import logger

bp = Blueprint("home_routes", __name__)

# Check if we are in documentation generation mode
is_generating_docs = os.environ.get("GENERATING_DOCS") == "true"

# Initialize repositories and services only if not generating docs
_movie_repository = None if is_generating_docs else movie_repo()
_movie_recommendation_service_instance = (
    None if is_generating_docs else movie_recommendation_service()
)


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
@jwt_required(optional=True)
@swag_from(
    {
        "tags": ["Home"],
        "summary": "Render explore page with personalized movie recommendations",
        "responses": {
            200: {
                "description": "Explore page with personalized movie recommendations"
            },
            500: {"description": "Server error"},
        },
    }
)
def explore():
    """
    Handles GET requests to the explore page.
    Shows personalized movie recommendations based on user profile and preferences.
    JWT is optional, so it will work for both authenticated and unauthenticated users.

    Returns:
        Response: Render HTML template for explore page with recommendations
    """
    try:
        search_query: str = request.args.get("q", "").strip()
        try:
            page: int = int(request.args.get("page", 1))
        except ValueError:
            page = 1

        per_page: int = 12

        current_user_id = get_jwt_identity()
        user = None
        recommendation_type = "popular"

        if search_query:
            offset = (page - 1) * per_page
            # +1 to detect if next page exists
            search_request = MovieSearchRequestModel(
                value=search_query,
                search_type=SearchType.TITLE,
                offset=offset,
                limit=per_page + 1,
            )

            search_results = _movie_repository.search_movies(search_request)

            if not search_results:
                logger.info("Search returned 0 results for '%s'", search_query)
                return render_template(
                    "explore.html",
                    active_page="explore",
                    movies=[],
                    search_query=search_query,
                    page=page,
                    has_next=False,
                    has_prev=page > 1,
                    user_is_authenticated=current_user_id is not None,
                    recommendation_type="search",
                    error=None,
                )

            has_next = len(search_results) > per_page
            movies_page = search_results[:per_page]

            return render_template(
                "explore.html",
                active_page="explore",
                movies=movies_page,
                search_query=search_query,
                page=page,
                has_next=has_next,
                has_prev=page > 1,
                user_is_authenticated=current_user_id is not None,
                recommendation_type="search",
            )

        if current_user_id:
            user_repository = user_repo()
            try:
                user = user_repository.user(current_user_id)
                logger.info(
                    f"Fetching recommendations for authenticated user: {current_user_id}"
                )
                recommendation_type = "personalized"
            except Exception as exception:
                logger.error(f"Error retrieving user {current_user_id}: {exception}")
        else:
            logger.info("Fetching recommendations for unauthenticated user")

        try:
            recommendations = _movie_recommendation_service_instance.recommendations(
                user
            )

            if recommendations is None or len(recommendations) == 0:
                logger.warning(
                    "Failed to retrieve recommendations or empty list returned"
                )
                return render_template(
                    "explore.html",
                    active_page="explore",
                    movies=[],
                    recommendation_type=recommendation_type,
                    user_is_authenticated=current_user_id is not None,
                    search_query=search_query,
                    page=page,
                )

            logger.info(
                f"Successfully retrieved {len(recommendations)} recommendations"
            )

            movie_ids = [recommendation.movie_id for recommendation in recommendations]
            full_movie_data = _movie_repository.search_movies_by_ids(movie_ids)

            found_count = len(full_movie_data)
            logger.info(f"Converted {found_count} recommendations to full movie data")

            return render_template(
                "explore.html",
                active_page="explore",
                movies=full_movie_data,
                recommendation_type=recommendation_type,
                user_is_authenticated=current_user_id is not None,
                search_query=search_query,
                page=page,
            )

        except Exception as exception:
            logger.error(f"Error while getting recommendations: {exception}")
            return render_template(
                "explore.html",
                active_page="explore",
                movies=[],
                error="An error occurred while processing your request",
                user_is_authenticated=current_user_id is not None,
                search_query=search_query,
                page=page,
            )
    except Exception as exception:
        logger.error(f"Error while getting recommendations: {exception}")
        return render_template(
            "explore.html",
            active_page="explore",
            movies=[],
            error="An error occurred while processing your request",
            user_is_authenticated=False,
            search_query=search_query,
            page=page,
        )


@bp.route("/how-it-works")
@swag_from(
    {
        "tags": ["Home"],
        "summary": "Render how it works FAQ page",
        "responses": {200: {"description": "How it works FAQ page content"}},
    }
)
def how_it_works():
    """
    Handles GET requests to the how it works page.
    Shows FAQ about how to use the MovieMatcher application.

    Returns:
        Response: Render HTML template for how it works page
    """
    return render_template("how_it_works.html", active_page="how_it_works")


@bp.route("/impressum")
@swag_from(
    {
        "tags": ["Home"],
        "summary": "Render legal notice page (Impressum)",
        "responses": {200: {"description": "Legal notice page content"}},
    }
)
def impressum():
    """
    Handles GET requests to the impressum page.
    Shows the legal notice/imprint for German legal compliance.

    Returns:
        Response: Render HTML template for impressum page
    """
    return render_template("impressum.html", active_page="impressum")


@bp.route("/datenschutz")
@swag_from(
    {
        "tags": ["Home"],
        "summary": "Render privacy policy page (Datenschutzerklärung)",
        "responses": {200: {"description": "Privacy policy page content"}},
    }
)
def datenschutz():
    """
    Handles GET requests to the privacy policy page.
    Shows the privacy policy for GDPR compliance.

    Returns:
        Response: Render HTML template for privacy policy page
    """
    return render_template("datenschutz.html", active_page="datenschutz")


@bp.route("/pricing")
@swag_from(
    {
        "tags": ["Home"],
        "summary": "Render subscription pricing page",
        "responses": {200: {"description": "Subscription pricing page content"}},
    }
)
def pricing():
    """
    Handles GET requests to the pricing page.
    Shows humorous subscription tiers for the non-commercial project.

    Returns:
        Response: Render HTML template for pricing page
    """
    return render_template("pricing.html", active_page="pricing")
