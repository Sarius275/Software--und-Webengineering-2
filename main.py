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
    if os.getenv("FLASK_ENV") == "development":
        Swagger(
            app,
            config={
                "swagger_ui": True,
                "url_prefix": "/swagger",
                "specs_route": "/swagger.json",
            },
        )
    else:
        app.config["SWAGGER_UI_DISABLED"] = True

    app.register_blueprint(home_routes.bp)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
