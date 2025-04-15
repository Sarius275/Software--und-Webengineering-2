from flask import Blueprint, render_template

bp = Blueprint('home_routes', __name__)

@bp.route('/')
def index():
    """
    handes GET requests to the root URL (/).

    Returns:
        Response: Render HTML template for home page
    """
    return render_template('dummy.html')