from flask import Flask
from flasgger import Swagger
from app.routes import home_routes
import os


def create_app():
    """
    Create and configure an instance of the Flask application.

    Returns:
        Flask application instance
    """
    app = Flask(__name__, template_folder="templates")
    env = os.getenv("FLASK_ENV")
    app.config.from_object(
        "app.config.DevelopmentConfig" if env == "development" else "app.config.Config"
    )

    if not app.config["SWAGGER_UI_DISABLED"]:
        Swagger(app)

    app.register_blueprint(home_routes.bp)
    return app
