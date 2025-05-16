from flask import Blueprint, render_template
from flasgger import swag_from

bp = Blueprint("group_routes", __name__, url_prefix="/groups")


@bp.route("/groups", methods=["GET"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "List user groups",
        "description": "Displays all groups that the current user is a member of",
        "security": [{"bearer": []}],
        "parameters": [
            {
                "name": "page",
                "in": "query",
                "type": "integer",
                "required": False,
                "default": 1,
                "description": "Page number for pagination",
            },
            {
                "name": "per_page",
                "in": "query",
                "type": "integer",
                "required": False,
                "default": 10,
                "description": "Number of groups per page",
            },
        ],
        "responses": {
            200: {
                "description": "List of user groups",
                "schema": {"$ref": "./schemas/group_schema.yaml#/GroupListResponse"},
            },
            401: {"description": "Unauthorized - User not logged in"},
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
        "summary": "Create new group",
        "description": "Create a new movie watching group",
        "security": [{"bearer": []}],
        "parameters": [
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {"$ref": "./schemas/group_schema.yaml#/GroupCreateRequest"},
            }
        ],
        "responses": {
            200: {
                "description": "Group successfully created",
                "schema": {"$ref": "./schemas/group_schema.yaml#/GroupResponse"},
            },
            400: {"description": "Invalid request data"},
            401: {"description": "Unauthorized - User not logged in"},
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
        "description": "Displays detailed information about a specific group",
        "parameters": [
            {
                "name": "group_id",
                "in": "path",
                "type": "integer",
                "required": True,
                "description": "Unique identifier of the group",
            }
        ],
        "security": [{"bearer": []}],
        "responses": {
            200: {
                "description": "Group details",
                "schema": {"$ref": "./schemas/group_schema.yaml#/GroupDetailResponse"},
            },
            401: {"description": "Unauthorized - User not logged in"},
            404: {"description": "Group not found"},
        },
    }
)
def view_group(group_id):
    """Displays details of a specific group."""
    return render_template("groups/view.html", group_id=group_id)
