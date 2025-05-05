from flask import Flask
from flasgger import Swagger
import os

from app.routes import home_routes


def create_app():
    """
    Create and configure an instance of the Flask application.

    Returns:
        Flask application instance
    """
    app = Flask(__name__)

    # Set SWAGGER configuration
    app.config["SWAGGER"] = {
        "title": "Movie Matcher API",
        "uiversion": 3,
        "specs": [
            {
                "endpoint": "swagger",
                "route": "/swagger.json",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
    }

    # Initialize Swagger based on environment
    if os.getenv("FLASK_ENV") == "development":
        Swagger(app)
    else:
        app.config["SWAGGER_UI_DISABLED"] = True

    # Register blueprints
    app.register_blueprint(home_routes.bp)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
