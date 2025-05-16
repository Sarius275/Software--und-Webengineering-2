from flask import Blueprint, render_template
from flasgger import swag_from

bp = Blueprint("group_routes", __name__, url_prefix="/groups")


@bp.route("/groups")
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "List user groups",
        "description": "Displays all groups that the current user is a member of",
        "security": [{"bearer": []}],
        "responses": {
            200: {
                "description": "List of user groups",
            },
            401: {"description": "Unauthorized - User not logged in"},
        },
    }
)
def list_groups():
    """Displays all groups of the user."""
    return render_template("groups/list.html")


@bp.route("/create")
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "Create new group",
        "description": "Form to create a new movie watching group",
        "security": [{"bearer": []}],
        "responses": {
            200: {
                "description": "Group successfully created",
                "schema": {"$ref": "#/definitions/GroupResponse"},
            },
            401: {"description": "Unauthorized - User not logged in"},
        },
    }
)
def create_group():
    """Form to create a new group."""
    return render_template("groups/create.html")


@bp.route("/<int:group_id>")
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "View group details",
        "description": "Displays detailed information about a specific group",
        "security": [{"bearer": []}],
        "responses": {
            200: {
                "description": "Group details",
            },
            401: {"description": "Unauthorized - User not logged in"},
            404: {"description": "Group not found"},
        },
    }
)
def view_group(group_id):
    """Displays details of a specific group."""
    return render_template("groups/view.html", group_id=group_id)
