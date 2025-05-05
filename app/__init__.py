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

    # Konfiguration laden (aus app/config.py)
    env = os.getenv("FLASK_ENV")
    if env == "development":
        app.config.from_object("app.config.DevelopmentConfig")
    else:
        app.config.from_object("app.config.Config")

    # Flasgger/Swagger initialisieren, falls nicht deaktiviert
    if not app.config.get("SWAGGER_UI_DISABLED", True):
        Swagger(app)

    # Blueprints registrieren
    app.register_blueprint(home_routes.bp)
    return app
