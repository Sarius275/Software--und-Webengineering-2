from flask import Blueprint, render_template
from flasgger import swag_from

bp = Blueprint("group_routes", __name__, url_prefix="/groups")


@bp.route("/groups", methods=["GET"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "List groups",
        "description": "Displays all groups belonging to the authenticated user.",
        "responses": {
            200: {
                "description": "List of groups",
                "schema": {
                    "type": "array",
                    "items": {"$ref": "#/components/schemas/MovieCreateResponse"},
                },
            }
        },
    }
)
def list_groups():
    """Displays all groups of the user."""
    return render_template("groups/list.html")


@bp.route("/create", methods=["POST"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "Create group form",
        "description": "Renders a form for creating a new group.",
        "responses": {200: {"description": "Group creation form"}},
    }
)
def create_group():
    """Form to create a new group."""
    return render_template("groups/create.html")


@bp.route("/<int:group_id>", methods=["GET"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "View group",
        "description": "Displays detailed information for the group identified by group_id.",
        "parameters": [
            {
                "name": "group_id",
                "in": "path",
                "type": "integer",
                "required": True,
                "description": "ID of the group",
            }
        ],
        "responses": {
            200: {
                "description": "Group details",
                "schema": {"$ref": "#/components/schemas/MovieRecommendationResponse"},
            },
            404: {"description": "Group not found"},
        },
    }
)
def view_group(group_id):
    """Displays details of a specific group."""
    return render_template("groups/view.html", group_id=group_id)
