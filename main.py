from flask import Flask
from flasgger import Swagger
import os

from app.routes import home_routes


class Config:
    SWAGGER = {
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
    SWAGGER_UI_DISABLED = True


class DevelopmentConfig(Config):
    SWAGGER_UI_DISABLED = False


def create_app():
    app = Flask(__name__)
    env = os.getenv("FLASK_ENV", "production")
    app.config.from_object(
        "app.config.DevelopmentConfig" if env == "development" else "app.config.Config"
    )

    if not app.config["SWAGGER_UI_DISABLED"]:
        Swagger(app)

    app.register_blueprint(home_routes.bp)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
