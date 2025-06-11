from flask import Blueprint, render_template, jsonify, request, url_for
from flasgger import swag_from
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.repositories import group_repo
from app.models.group.requests import (
    GroupCreateInviteTokenRequestModel,
    GroupEnterWithInviteRequestModel,
    GroupCreateRequestModel,
    GroupsByUserRequestModel,
    GroupMemberLeaveRequestModel,
)

bp = Blueprint("group_routes", __name__, url_prefix="/groups")


@bp.route("/", methods=["GET"])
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
@jwt_required()
def list_groups():
    """Displays all groups for the authenticated user."""
    repository = group_repo()
    current_user_id = get_jwt_identity()

    groups = repository.groups_by_user(
        GroupsByUserRequestModel(user_id=current_user_id)
    )

    return render_template("groups.html", groups=groups)


@bp.route("/create", methods=["GET", "POST"])
@jwt_required()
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
    """Create a new group (GET shows form, POST processes)."""
    repository = group_repo()

    if request.method == "POST":
        title = request.form.get("title", "").strip()

        if not title:
            return render_template(
                "groups/create.html",
                error="Group title is required",
            )

        current_user_id = get_jwt_identity()

        created_group = repository.create(
            GroupCreateRequestModel(title=title, user_id=current_user_id)
        )

        if not created_group:
            return render_template(
                "groups/create.html",
                error="Failed to create group. Please try again.",
            )

        token = repository.create_invite_token(
            GroupCreateInviteTokenRequestModel(group_id=created_group.group_id)
        )

        invite_link = url_for("group_routes.join_group", token=token, _external=True)

        return render_template(
            "groups/create.html",
            invite_link=invite_link,
            group=created_group,
        )
    return render_template("groups/create.html")


@bp.route("/<string:group_id>", methods=["GET"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "View group details",
        "parameters": [
            {
                "name": "group_id",
                "in": "path",
                "schema": {"type": "string"},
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


@bp.route("/<string:group_id>/invite-token", methods=["POST"])
@jwt_required()
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "Create an invite token for a group (JWT required)",
        "parameters": [
            {
                "name": "group_id",
                "in": "path",
                "required": True,
                "schema": {"type": "string"},
                "description": "ID of the group for which to create an invite token",
            }
        ],
        "responses": {
            201: {
                "description": "Invite token created successfully",
                "schema": {
                    "type": "object",
                    "properties": {
                        "invite_token": {"type": "string"},
                        "invite_link": {"type": "string"},
                    },
                },
            },
            404: {"description": "Group not found"},
        },
    }
)
def create_invite_token(group_id):
    """Generate a JWT invite token for the specified group."""
    repository = group_repo()

    token = repository.create_invite_token(
        GroupCreateInviteTokenRequestModel(group_id=group_id)
    )

    if not token:
        return jsonify({"error": "Group not found"}), 404

    invite_link = url_for("group_routes.join_group", token=token, _external=True)
    return (
        jsonify({"invite_token": token, "invite_link": invite_link}),
        201,
    )


@bp.route("/join/<string:token>", methods=["GET", "POST"])
@jwt_required()
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "Join a group via invite token (JWT required)",
        "parameters": [
            {
                "name": "token",
                "in": "path",
                "required": True,
                "schema": {"type": "string"},
                "description": "JWT invite token",
            }
        ],
        "responses": {
            200: {"description": "Successfully joined the group"},
            400: {"description": "Invalid or expired token"},
        },
    }
)
def join_group(token: str):
    """Allow the authenticated user to join a group using an invite token.

    GET: Joins the group and redirects to groups list.
    POST: Joins the group and returns JSON response.
    """
    repository = group_repo()

    current_user_id = get_jwt_identity()
    if not current_user_id:
        return jsonify({"error": "Unauthorized"}), 401

    success = repository.enter_with_invite_link(
        GroupEnterWithInviteRequestModel(token=token, user_id=current_user_id)
    )

    if not success:
        if request.method == "POST":
            return jsonify({"error": "Invalid or expired token"}), 400
        return render_template(
            "groups/join_result.html",
            error="Invite link invalid or expired.",
        ), 400

    if request.method == "POST":
        return jsonify({"message": "Successfully joined the group"}), 200

    return render_template(
        "groups/join_result.html",
        success=True,
    ), 200


@bp.route("/<string:group_id>/leave", methods=["POST"])
@jwt_required()
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "Leave a group (JWT required)",
        "parameters": [
            {
                "name": "group_id",
                "in": "path",
                "required": True,
                "schema": {"type": "string"},
                "description": "ID of the group the user wants to leave",
            }
        ],
        "responses": {
            200: {"description": "Successfully left the group"},
            400: {"description": "Failure – cannot leave group"},
        },
    }
)
def leave_group(group_id: str):
    """Allow the authenticated user to leave the specified group.

    If the user is the creator, the group will be deleted.
    """
    repository = group_repo()

    current_user_id = get_jwt_identity()

    success = repository.member_leave(
        GroupMemberLeaveRequestModel(user_id=current_user_id, group_id=group_id)
    )

    if not success:
        return jsonify({"error": "Unable to leave group"}), 400

    return jsonify({"message": "Successfully left the group"}), 200
