from flask import Flask
from app.routes import home_routes

from flasgger import Swagger


def create_app():
    """
    Create and configure an instance of the Flask application.

    Returns:
        Flask application instance
    """
    app = Flask(__name__)
    Swagger(app, config={"swagger_ui": True, "url_prefix": "/apidocs"})
    app.register_blueprint(home_routes.bp)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
