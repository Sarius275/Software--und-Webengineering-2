from flask import Flask


def create_app():
    """
    Create and configure an instance of the Flask application.

    Returns:
        Flask application instance"""

    app = Flask(__name__, template_folder='templates')

    return app
