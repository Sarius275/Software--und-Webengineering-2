import yaml
from flasgger import Swagger
import os
from flask import Flask, redirect, url_for, request, Response, render_template
from flask_jwt_extended import JWTManager
from loguru import logger
from datetime import timedelta
from typing import Dict
from app.config import settings
from app.services.security import (
    refresh_expiring_jwts,
    is_authenticated,
)
from app.repositories import user_repo
from app.models.user.requests import UserRequestModel
import uuid
from flask_jwt_extended import get_jwt_identity
from flask_minify import Minify
from flask_cors import CORS


def create_app():
    """
    Create and configure an instance of the Flask application.

    Returns:
        Flask application instance
    """
    # Import routes inside the function to avoid loading dependencies during import
    from app.routes import (
        home_routes,
        auth_routes,
        group_routes,
        movie_routes,
        profile_routes,
        pwa_routes,
        voting_routes,
    )

    app = Flask(__name__, template_folder="templates")
    CORS(
        app,
        supports_credentials=True,
        origins=["http://localhost:5000", "https://moviematcher.evicka.win"],
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    )

    env = os.getenv("FLASK_ENV")
    app.config.from_object(
        "app.config.DevelopmentConfig" if env == "development" else "app.config.Config"
    )

    if not app.debug:
        Minify(app=app, html=True, js=True, cssless=True)

    if not app.config["SWAGGER_UI_DISABLED"]:
        with open("app/routes/swagger_template.yaml", "r") as template_file:
            template = yaml.safe_load(template_file)

        # Umgebungsspezifische Server-Konfiguration
        if env == "development":
            # In Development: localhost als primären Server setzen
            template["servers"] = [
                {"url": "http://localhost:5000", "description": "Local Development"},
                {
                    "url": "https://moviematcher.evicka.win",
                    "description": "Production server",
                },
            ]
        else:
            # In Production: Production-URL als primären Server beibehalten
            template["servers"] = [
                {
                    "url": "https://moviematcher.evicka.win",
                    "description": "Production server",
                },
                {"url": "http://localhost:5000", "description": "Local Development"},
            ]

        Swagger(app, template=template)

    # Secret keys
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret-key")

    # JWT Configuration
    app.config["JWT_TOKEN_LOCATION"] = ["cookies"]
    app.config["JWT_ACCESS_COOKIE_PATH"] = "/"
    app.config["JWT_COOKIE_CSRF_PROTECT"] = False
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)
    app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(days=30)

    jwt_manager = JWTManager(app)

    # Register error handlers for JWT
    @jwt_manager.unauthorized_loader
    def unauthorized_callback(callback: str) -> Response:
        logger.debug(f"JWT unauthorized_loader: {callback}")
        return redirect(url_for("auth_routes.login"))

    @jwt_manager.expired_token_loader
    def expired_token_callback(jwt_header: Dict, jwt_payload: Dict) -> Response:
        logger.debug("JWT expired_token_loader called")

        # Check if it's an access token that expired
        if jwt_payload.get("type") == "access":
            # Return to current page, refresh_expiring_jwts will try to use refresh token
            return redirect(request.url)

        # If refresh token expired, redirect to login
        return redirect(url_for("auth_routes.login"))

    @jwt_manager.invalid_token_loader
    def invalid_token_callback(error: str) -> Response:
        logger.debug(f"JWT invalid_token_loader: {error}")
        return redirect(url_for("auth_routes.login"))

    # Register custom error handlers
    @app.errorhandler(404)
    def page_not_found(error):
        logger.debug(f"404 error: {error}")
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        logger.error(f"500 error: {error}")
        return render_template("errors/500.html"), 500

    @app.errorhandler(403)
    def forbidden(error):
        logger.debug(f"403 error: {error}")
        return render_template("errors/403.html"), 403

    @app.errorhandler(401)
    def unauthorized(e):
        logger.debug(f"401 error: {e}")
        return redirect(url_for("auth_routes.login"))

    # Register blueprints
    app.register_blueprint(home_routes.bp)
    app.register_blueprint(auth_routes.bp)
    app.register_blueprint(group_routes.bp)
    app.register_blueprint(movie_routes.bp)
    app.register_blueprint(profile_routes.bp)
    app.register_blueprint(pwa_routes.bp)
    app.register_blueprint(voting_routes.bp)

    # Context processor for injecting settings into templates
    # This is only used to add DEV_MODE to context so that
    # base.html doesnt load the PWA part
    @app.context_processor
    def inject_settings() -> Dict[str, object]:
        """
        Inject settings into template context. (DEV_MODE only)

        Returns:
            Dict[str, object]: Dictionary containing settings
        """
        return {"settings": {"DEV_MODE": settings.DEV_MODE}}

    # Context processor for checking authentication in templates
    @app.context_processor
    def inject_auth_status() -> Dict[str, bool]:
        """
        Inject authentication status into template context.

        Returns:
            Dict[str, bool]: Dictionary containing authentication status
        """
        authenticated = is_authenticated()
        logger.debug(f"User authentication status: {authenticated}")

        context = {"user_is_authenticated": authenticated}

        if authenticated:
            try:
                user_id = uuid.UUID(get_jwt_identity())
                user_repository = user_repo()
                user = user_repository.user_with_request_model(
                    UserRequestModel(user_id=user_id)
                )

                if user:
                    context["current_user"] = user
                    logger.debug(f"Injected user data for {user.username}")
            except Exception as e:
                logger.error(f"Error injecting user data: {e}")

        return context

    # Register after_request handler for auto-refreshing JWTs
    app.after_request(refresh_expiring_jwts)
    return app
