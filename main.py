from flask import Flask
from flasgger import Swagger
import os

from app.routes import home_routes


def create_app():
    app = Flask(__name__)
    env = os.getenv("FLASK_ENV")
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
