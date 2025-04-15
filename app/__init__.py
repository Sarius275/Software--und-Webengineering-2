from flask import Flask


def create_app():
    """
    Create and configure an instance of the Flask application.

    Returns:
        Flask application instance"""
    from .routes import home_routes
    app = Flask(__name__, template_folder='templates')
    app.register_blueprint(home_routes.bp)
    return app
