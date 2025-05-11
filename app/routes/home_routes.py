from flask import Blueprint, render_template
from flasgger import swag_from

bp = Blueprint("home_routes", __name__)


@bp.route("/")
@swag_from(
    {
        "tags": ["Home"],
        "summary": "Render the home page",
        "description": "Handles GET requests to the root URL and renders the home page.",
        "responses": {
            200: {
                "description": "HTML content of the home page",
                "content": {
                    "text/html": {
                        "example": "<html><body><h1>MovieMatcher</h1></body></html>"
                    }
                },
            }
        },
    }
)
def index():
    """
    Hands GET requests to the root URL (/).

    Returns:
        Response: Render HTML template for home page
    """
    return render_template("home.html")


@bp.route("/greetingtest/<name>")
@swag_from(
    {
        "tags": ["Greeting"],
        "summary": "Generate a personalized greeting",
        "description": "Generates a greeting message for the provided name.",
        "parameters": [
            {
                "name": "name",
                "in": "path",
                "required": True,
                "description": "The name to include in the greeting message",
                "schema": {"type": "string"},
            }
        ],
        "responses": {
            200: {
                "description": "Greeting message",
                "content": {"text/plain": {"example": "Hello, John!"}},
            }
        },
    }
)
def greeting(name: str) -> str:
    """
    Generate a personalized greeting message.

    Args:
        name (str): The name to include in the greeting message

    Returns:
        str: A formatted greeting message including the provided name
    """
    return f"Hello, {name}!"


@bp.route("/exampleVariable")
@swag_from(
    {
        "tags": ["Example"],
        "summary": "Render a template with an example variable",
        "description": "Render the home template with an example variable.",
        "responses": {
            200: {
                "description": "HTML content with the example variable",
                "content": {
                    "text/html": {
                        "example": "<html><body><p>Hey, im a Variable</p></body></html>"
                    }
                },
            }
        },
    }
)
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
    example_variable = "Hey, im a Variable"
    return render_template("home.html", exampleVariable=example_variable)
