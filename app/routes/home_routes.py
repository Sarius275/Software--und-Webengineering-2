from flask import Blueprint, render_template

bp = Blueprint('home_routes', __name__)


@bp.route('/')
def index():
    """
    Hands GET requests to the root URL (/).

    Returns:
        Response: Render HTML template for home page
    """
    return render_template('home.html')


@bp.route('/greetingtest/<name>')
def greeting(name: str) -> str:
    """
    Generate a personalized greeting message.

    Args:
        name (str): The name to include in the greeting message

    Returns:
        str: A formatted greeting message including the provided name
    """
    return f"Hello, {name}!"


@bp.route('/exampleVariable')
def example():
    """
        Render the home template with an example variable.

        Returns:
            Response: A rendered HTML template with an example variable

        Notes:
            - The template is rendered with a variable named 'exampleVariable'
            - The variable contains a greeting message
            - The template should be located at templates/home.html
        """
    exampleVariable = "Hey, im a Variable"
    return render_template("home.html", exampleVariable=exampleVariable)
