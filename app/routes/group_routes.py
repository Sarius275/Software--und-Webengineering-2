from flask import Blueprint, render_template
from flasgger import swag_from

bp = Blueprint("group_routes", __name__, url_prefix="/groups")


@bp.route("/groups", methods=["GET"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "List groups",
        "responses": {
            200: {
                "description": "List of groups",
                "schema": {"$ref": "#/components/schemas/GroupListResponse"},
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
        "summary": "Create a new group",
        "parameters": [
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {"$ref": "#/components/schemas/GroupCreateRequest"},
                "description": "Group creation payload",
            }
        ],
        "responses": {
            201: {
                "description": "Group created successfully",
                "schema": {"$ref": "#/components/schemas/GroupDetailResponse"},
            },
            400: {"description": "Validation errors"},
        },
    }
)
def create_group():
    """Form to create a new group."""
    return render_template("groups/create.html")


@bp.route("/<int:group_id>", methods=["GET"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "View group details",
        "parameters": [
            {
                "name": "group_id",
                "in": "path",
                "schema": {"type": "integer"},
                "required": True,
                "description": "ID of the group",
            }
        ],
        "responses": {
            200: {
                "description": "Group details fetched",
                "schema": {"$ref": "#/components/schemas/GroupDetailResponse"},
            },
            404: {"description": "Group not found"},
        },
    }
)
def view_group(group_id):
    """Displays details of a specific group."""
    return render_template("groups/view.html", group_id=group_id)
