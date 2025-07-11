from flask import Blueprint, render_template, jsonify, request, url_for, redirect
from flasgger import swag_from
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.repositories import group_repo
from app.models.group.requests import (
    GroupCreateInviteTokenRequestModel,
    GroupEnterWithInviteRequestModel,
    GroupCreateRequestModel,
    GroupsByUserRequestModel,
    GroupMemberLeaveRequestModel,
    GroupChangeTitleRequestModel,
    GroupRemoveMemberRequestModel,
    GroupRequestModel,
    GroupAddMovieSuggestionRequestModel,
    GroupMovieSuggestionsRequestModel,
    GroupRemoveMovieSuggestionRequestModel,
)
from app.models.user.requests import UserRequestModel
from app.models.voting.requests import (
    VotingsByGroupRequestModel,
    VotingCreateRequestModel,
    UserHasNominatedRequestModel,
    VotingProgressRequestModel,
)
import uuid
from datetime import datetime, date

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
    user_id = uuid.UUID(get_jwt_identity())

    groups = repository.groups_by_user(GroupsByUserRequestModel(user_id=user_id))

    return render_template("groups.html", groups=groups, current_user_id=user_id)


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
@jwt_required()
def view_group(group_id):
    """Render group chat-like page with latest movie suggestions."""

    repository = group_repo()

    group = repository.group_with_request_model(GroupRequestModel(group_id=group_id))
    if not group:
        return render_template("errors/404.html"), 404

    suggestions = (
        repository.movie_suggestions_by_group(
            GroupMovieSuggestionsRequestModel(group_id=group_id)
        )
        or []
    )

    from app.repositories import user_repo as _user_repo

    user_repository = _user_repo()

    suggestion_items = []
    for s in reversed(suggestions[-20:]):
        user = user_repository.user_with_request_model(
            UserRequestModel(user_id=s.user_id)
        )
        suggestion_items.append(
            {
                "user": user,
                "movie": s.movie_response_model,
            }
        )

    current_user_id = get_jwt_identity()

    # --- Voting information -------------------------------------------------
    from app.repositories import voting_repo as _voting_repo

    voting_repository = _voting_repo()

    active_votings: list[dict] | None = None
    if voting_repository:
        active_votings_raw = voting_repository.active_votings_by_group(
            VotingsByGroupRequestModel(group_id=group_id)
        )

        if active_votings_raw:
            active_votings = []
            for votings in active_votings_raw:
                progress_percent, votes_cast, votes_expected = (
                    voting_repository.voting_progress(
                        VotingProgressRequestModel(voting_id=votings.voting_id)
                    )
                )

                user_has_nominated = voting_repository.user_has_nominated_for_voting(
                    UserHasNominatedRequestModel(
                        voting_id=votings.voting_id, user_id=current_user_id
                    )
                )

                days_left = (votings.end_date - date.today()).days

                active_votings.append(
                    {
                        "voting": votings,
                        "progress_percent": progress_percent,
                        "votes_cast": votes_cast,
                        "votes_expected": votes_expected,
                        "user_has_nominated": user_has_nominated,
                        "days_left": max(
                            0, days_left
                        ),  # Ensure days_left is never negative
                    }
                )

    completed_votings = voting_repository.completed_votings_by_group(
        VotingsByGroupRequestModel(group_id=group_id)
    )

    return render_template(
        "groups/view.html",
        group=group,
        suggestions=suggestion_items,
        current_user_id=current_user_id,
        user_is_authenticated=bool(current_user_id),
        active_votings=active_votings,
        completed_votings=completed_votings,
    )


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
    """Allow the authenticated user to join a group using an invite-token.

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


@bp.route("/<string:group_id>/manage", methods=["GET", "POST"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "Manage a group (JWT required)",
        "parameters": [
            {
                "name": "group_id",
                "in": "path",
                "required": True,
                "schema": {"type": "string"},
                "description": "ID of the group to manage",
            }
        ],
        "responses": {
            200: {"description": "Group management page"},
            403: {
                "description": "Forbidden – only the group creator may manage this group."
            },
            404: {"description": "Group not found"},
        },
    }
)
@jwt_required()
def manage_group(group_id: str):
    """Display and handle the management interface for a given group.

    Only the group creator can access this endpoint. A GET request renders the
    management page, while a POST request currently supports updating the
    group's title via a basic form submission. More actions can be added as
    needed in the future (e.g. transfer ownership).
    """
    repository = group_repo()
    current_user_id = get_jwt_identity()

    group = repository.group_with_request_model(GroupRequestModel(group_id=group_id))
    if not group or str(group.creator.user_id) != str(current_user_id):
        return (
            jsonify(
                {"error": "Forbidden – only the group creator may manage this group."}
            ),
            403,
        )

    if request.method == "POST":
        new_title: str | None = request.form.get("title", "").strip()
        if new_title:
            repository.change_title(
                GroupChangeTitleRequestModel(
                    title=new_title, user_id=current_user_id, group_id=group_id
                )
            )

            group = repository.group_with_request_model(
                GroupRequestModel(group_id=group_id)
            )

    return render_template("groups/manage.html", group=group)


@bp.route("/<string:group_id>/remove-member/<string:member_id>", methods=["POST"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "Remove a member from a group (JWT required)",
        "parameters": [
            {
                "name": "group_id",
                "in": "path",
                "required": True,
                "schema": {"type": "string"},
                "description": "ID of the group to remove a member from",
            },
            {
                "name": "member_id",
                "in": "path",
                "required": True,
                "schema": {"type": "string"},
                "description": "ID of the member to remove from the group",
            },
        ],
        "responses": {
            200: {"description": "Member removed successfully"},
            400: {"description": "Unable to remove member"},
        },
    }
)
@jwt_required()
def remove_member(group_id: str, member_id: str):
    """Remove a member from the group (creator-only)."""

    repository = group_repo()
    current_user_id = get_jwt_identity()

    success = repository.remove_member(
        GroupRemoveMemberRequestModel(
            user_id=member_id, remover_id=current_user_id, group_id=group_id
        )
    )

    if not success:
        return jsonify({"error": "Unable to remove member"}), 400

    if request.is_json or request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"message": "Member removed successfully"}), 200

    return redirect(url_for("group_routes.manage_group", group_id=group_id))


@bp.route("/my", methods=["GET"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "Get current user's groups",
        "description": "Return a JSON list of groups the current user is a member of",
        "security": [{"bearer": []}],
        "responses": {
            200: {
                "description": "List of user's groups",
                "schema": {"$ref": "#/components/schemas/GroupListResponse"},
            }
        },
    }
)
@jwt_required()
def user_groups():
    """Return a JSON list of groups the current user is a member of."""
    repository = group_repo()
    current_user_id = get_jwt_identity()

    try:
        current_user_uuid = uuid.UUID(str(current_user_id))
    except (ValueError, TypeError):
        return jsonify({"groups": []}), 200

    groups = (
        repository.groups_by_user(GroupsByUserRequestModel(user_id=current_user_uuid))
        or []
    )

    payload = [
        {
            "group_id": g.group_id,
            "title": g.title,
            "creator": {
                "user_id": g.creator.user_id,
                "username": g.creator.username,
                "profile_picture": g.creator.profile_picture,
            },
            "member_count": g.member_count,
        }
        for g in groups
    ]

    return jsonify({"groups": payload}), 200


@bp.route("/<string:group_id>/movie-suggestions", methods=["GET"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "Get movie suggestions for a group",
        "description": "Paginated list of movie suggestions for a group ordered by most recent first",
        "security": [{"bearer": []}],
        "parameters": [
            {
                "name": "group_id",
                "in": "path",
                "required": True,
                "schema": {"type": "string"},
                "description": "ID of the group",
            },
            {
                "name": "offset",
                "in": "query",
                "required": False,
                "schema": {"type": "integer", "default": 0},
                "description": "Number of items to skip",
            },
            {
                "name": "limit",
                "in": "query",
                "required": False,
                "schema": {"type": "integer", "default": 20},
                "description": "Maximum number of items to return",
            },
        ],
        "responses": {
            200: {
                "description": "List of movie suggestions",
                "schema": {
                    "type": "object",
                    "properties": {
                        "suggestions": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "group_id": {"type": "string"},
                                    "movie": {"$ref": "#/components/schemas/Movie"},
                                    "user": {"$ref": "#/components/schemas/User"},
                                },
                            },
                        },
                    },
                },
            }
        },
    }
)
@jwt_required()
def movie_suggestions(group_id: str):
    """Paginated list of movie suggestions for a group ordered by most recent first."""
    repository = group_repo()
    offset = int(request.args.get("offset", 0))
    limit = int(request.args.get("limit", 20))

    suggestions = (
        repository.movie_suggestions_by_group(
            GroupMovieSuggestionsRequestModel(group_id=group_id)
        )
        or []
    )

    suggestions.reverse()
    paginated = suggestions[offset : offset + limit]

    from app.repositories import user_repo as _user_repo

    user_repository = _user_repo()

    data = []
    for s in paginated:
        user = user_repository.user_with_request_model(
            UserRequestModel(user_id=s.user_id)
        )
        data.append(
            {
                "group_id": s.group_id,
                "movie": {
                    "movie_id": s.movie_response_model.movie_id,
                    "title": s.movie_response_model.title,
                    "poster_path": s.movie_response_model.poster_path,
                    "vote_average": s.movie_response_model.vote_average,
                },
                "user": {
                    "user_id": user.user_id if user else str(s.user_id),
                    "username": user.username if user else "Unknown",
                    "profile_picture": getattr(user, "profile_picture", None),
                },
            }
        )

    return jsonify({"suggestions": data}), 200


@bp.route("/add-movie", methods=["POST"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "Add a movie to a group",
        "description": "Add a movie to a group. Accepts either form data or JSON payload",
        "security": [{"bearer": []}],
        "parameters": [
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {
                    "type": "object",
                    "required": ["group_id", "movie_id"],
                    "properties": {
                        "group_id": {
                            "type": "string",
                            "format": "uuid",
                            "description": "ID of the group",
                        },
                        "movie_id": {
                            "type": "integer",
                            "description": "ID of the movie to add",
                        },
                    },
                },
                "description": "Movie addition data",
            }
        ],
        "responses": {
            200: {
                "description": "Movie added to group successfully",
                "schema": {
                    "type": "object",
                    "properties": {
                        "message": {"type": "string"},
                    },
                },
            },
            400: {"description": "Missing or invalid parameters"},
            409: {"description": "Movie already suggested in this group"},
        },
    }
)
@jwt_required()
def add_movie_to_group():
    """Add a movie to a group. Accepts either form data or JSON payload."""
    if request.is_json:
        payload = request.get_json(silent=True) or {}
        group_id_raw = payload.get("group_id")
        movie_id_raw = payload.get("movie_id")
    else:
        group_id_raw = request.form.get("group_id")
        movie_id_raw = request.form.get("movie_id")

    if not group_id_raw or not movie_id_raw:
        return jsonify({"error": "Missing group_id or movie_id"}), 400

    try:
        group_id = uuid.UUID(str(group_id_raw))
        movie_id = int(movie_id_raw)
        user_id = uuid.UUID(str(get_jwt_identity()))
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid parameter format"}), 400

    repository = group_repo()

    result = repository.add_movie_suggestion(
        GroupAddMovieSuggestionRequestModel(
            user_id=user_id, movie_id=movie_id, group_id=group_id
        )
    )

    if not result:
        if repository._is_movie_already_suggest_in_group(
            movie_id=movie_id, group_id=group_id
        ):
            return (
                jsonify({"error": "Movie already suggested in this group"}),
                409,
            )

        return jsonify({"error": "Unable to add movie to group"}), 400

    return jsonify({"message": "Movie added to group"}), 200


@bp.route("/remove-movie", methods=["POST"])
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "Remove a movie from a group",
        "description": "Remove a movie suggestion from a group. Only the user who suggested the movie or the group creator may delete it",
        "security": [{"bearer": []}],
        "parameters": [
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {
                    "type": "object",
                    "required": ["group_id", "movie_id"],
                    "properties": {
                        "group_id": {
                            "type": "string",
                            "format": "uuid",
                            "description": "ID of the group",
                        },
                        "movie_id": {
                            "type": "integer",
                            "description": "ID of the movie to remove",
                        },
                    },
                },
                "description": "Movie removal data",
            }
        ],
        "responses": {
            200: {
                "description": "Movie removed from group successfully",
                "schema": {
                    "type": "object",
                    "properties": {
                        "message": {"type": "string"},
                    },
                },
            },
            400: {
                "description": "Missing or invalid parameters, or JSON body required"
            },
        },
    }
)
@jwt_required()
def remove_movie_from_group():
    """Remove a movie suggestion from a group.

    Expected JSON payload: {"group_id": "uuid", "movie_id": 123}
    Only the user who suggested the movie or the group creator may delete it.
    """

    if not request.is_json:
        return jsonify({"error": "JSON body required"}), 400

    payload = request.get_json(silent=True) or {}
    group_id_raw = payload.get("group_id")
    movie_id_raw = payload.get("movie_id")

    if not group_id_raw or not movie_id_raw:
        return jsonify({"error": "Missing group_id or movie_id"}), 400

    try:
        group_id = uuid.UUID(str(group_id_raw))
        movie_id = int(movie_id_raw)
        user_id = uuid.UUID(str(get_jwt_identity()))
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid parameter format"}), 400

    repository = group_repo()

    success = repository.remove_movie_suggestion(
        GroupRemoveMovieSuggestionRequestModel(
            group_id=group_id, user_id=user_id, movie_id=movie_id
        )
    )

    if not success:
        return jsonify({"error": "Unable to remove movie from group"}), 400

    return jsonify({"message": "Movie removed from group"}), 200


@bp.route("/<string:group_id>/create-voting", methods=["POST"])
@jwt_required()
@swag_from(
    {
        "tags": ["Groups"],
        "summary": "Create a new voting session for a group (creator only)",
        "parameters": [
            {
                "name": "group_id",
                "in": "path",
                "required": True,
                "schema": {"type": "string"},
                "description": "ID of the group to create voting for",
            },
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {
                    "type": "object",
                    "required": ["end_date"],
                    "properties": {
                        "end_date": {
                            "type": "string",
                            "format": "date",
                            "description": "End date for the voting (YYYY-MM-DD)",
                        },
                    },
                },
                "description": "Voting creation data",
            },
        ],
        "responses": {
            201: {"description": "Voting created successfully"},
            400: {"description": "Invalid request data"},
            403: {"description": "Only group creator can create votings"},
            404: {"description": "Group not found"},
        },
    }
)
def create_voting(group_id: str):
    """Create a new voting session for the group (creator only)."""
    repository = group_repo()
    current_user_id = get_jwt_identity()

    group = repository.group_with_request_model(GroupRequestModel(group_id=group_id))
    if not group:
        return jsonify({"error": "Group not found"}), 404

    if str(group.creator.user_id) != str(current_user_id):
        return jsonify({"error": "Only the group creator can create votings"}), 403

    if not request.is_json:
        return jsonify({"error": "JSON request body required"}), 400

    data = request.get_json()
    if not data or "end_date" not in data:
        return jsonify({"error": "Missing 'end_date' in request body"}), 400

    try:
        end_date_str = data["end_date"]
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()

        if end_date <= date.today():
            return jsonify({"error": "End date must be in the future"}), 400

    except ValueError:
        return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400

    from app.repositories import voting_repo as _voting_repo

    voting_repository = _voting_repo()

    voting_response = voting_repository.create_voting(
        VotingCreateRequestModel(
            group_id=group_id,
            start_date=date.today(),
            end_date=end_date,
        )
    )

    if not voting_response:
        return jsonify({"error": "Failed to create voting"}), 400

    return jsonify(
        {
            "message": "Voting created successfully",
            "voting_id": voting_response.voting_id,
            "start_date": voting_response.start_date.isoformat(),
            "end_date": voting_response.end_date.isoformat(),
        }
    ), 201
