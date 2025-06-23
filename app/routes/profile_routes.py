import os

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    Response,
    request,
    jsonify,
)
from flask_jwt_extended import (
    get_jwt_identity,
    jwt_required,
)
from flasgger import swag_from

from app.repositories import user_repo
from app.models.user.requests import (
    UserChangePasswordRequestModel,
    UserChangeProfilePictureRequestModel,
)
from loguru import logger
from typing import Union
import uuid
from app.utils.enums import ProfilePicture

bp = Blueprint("profile_routes", __name__, url_prefix="/profile")

is_generating_docs = os.environ.get("GENERATING_DOCS") == "true"

# Initialize user repository only if not generating docs
user_repository = None if is_generating_docs else user_repo()


@bp.route("/account")
@jwt_required()
@swag_from(
    {
        "tags": ["Authentication"],
        "summary": "Get account info",
        "responses": {
            200: {
                "description": "Account details",
                "schema": {"$ref": "#/components/schemas/User"},
            },
            401: {"description": "Missing or invalid access token"},
        },
    }
)
def account() -> Union[str, Response]:
    """
    Protected route that displays user account information.
    Requires valid JWT authentication.

    Returns:
        Union[str, Response]: Rendered template or redirect response
    """
    try:
        user_id = uuid.UUID(get_jwt_identity())
        user = user_repository.user(user_id)

        if not user:
            logger.error(f"User not found for ID: {user_id}")
            return redirect(url_for("auth_routes.login"))

        return render_template("account.html", active_page="account", user=user)
    except Exception as exception:
        logger.error(f"Error in account route: {exception}")
        return redirect(url_for("auth_routes.login"))


@bp.route("/update-password", methods=["POST"])
@jwt_required()
@swag_from(
    {
        "tags": ["Authentication"],
        "summary": "Update user password",
        "description": "Update authenticated user's password",
        "parameters": [
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {
                    "type": "object",
                    "required": ["current_password", "new_password"],
                    "properties": {
                        "current_password": {
                            "type": "string",
                            "description": "User's current password",
                        },
                        "new_password": {
                            "type": "string",
                            "description": "New password to set",
                        },
                    },
                },
            }
        ],
        "responses": {
            200: {
                "description": "Password updated successfully",
                "schema": {
                    "type": "object",
                    "properties": {"message": {"type": "string"}},
                },
            },
            400: {
                "description": "Bad request - missing data or incorrect current password",
                "schema": {
                    "type": "object",
                    "properties": {"error": {"type": "string"}},
                },
            },
            401: {"description": "Missing or invalid access token"},
            500: {
                "description": "Server error",
                "schema": {
                    "type": "object",
                    "properties": {"error": {"type": "string"}},
                },
            },
        },
    }
)
def update_password() -> tuple[Response, int]:
    """
    Update user password endpoint.
    Requires current password, new password.

    Returns:
        tuple[Response, int]: JSON response with success/error message and HTTP status code
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        current_password = data.get("current_password")
        new_password = data.get("new_password")

        if not current_password or not new_password:
            return jsonify(
                {"error": "Current password and new password are required"}
            ), 400

        if len(new_password) < 8:
            return jsonify(
                {"error": "New password must be at least 8 characters long"}
            ), 400

        user_id = uuid.UUID(get_jwt_identity())
        change_request = UserChangePasswordRequestModel(
            user_id=user_id, old_password=current_password, new_password=new_password
        )
        success = user_repository.change_password(change_request)

        if success:
            logger.info(f"Password updated successfully for user: {user_id}")
            response = jsonify({"message": "Password updated successfully"})
            # unset_jwt_cookies(response) <- will log out the user, as this is not a "high security" app :C
            return response, 200
        else:
            logger.warning(f"Password update failed for user: {user_id}")
            return jsonify(
                {
                    "error": "Failed to update password. Check if your current password is correct."
                }
            ), 400

    except Exception as exception:
        logger.error(f"Error in update_password route: {exception}")
        return jsonify({"error": "An error occurred while updating password"}), 500


@bp.route("/update-profile-picture", methods=["POST"])
@jwt_required()
@swag_from(
    {
        "tags": ["Authentication"],
        "summary": "Update user profile picture",
        "description": "Update authenticated user's profile picture",
        "parameters": [
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {
                    "type": "object",
                    "required": ["profile_picture"],
                    "properties": {
                        "profile_picture": {
                            "type": "string",
                            "description": "New profile picture filename",
                        },
                    },
                },
            }
        ],
        "responses": {
            200: {
                "description": "Profile picture updated successfully",
                "schema": {
                    "type": "object",
                    "properties": {"message": {"type": "string"}},
                },
            },
            400: {
                "description": "Bad request - missing data or invalid profile picture",
                "schema": {
                    "type": "object",
                    "properties": {"error": {"type": "string"}},
                },
            },
            401: {"description": "Missing or invalid access token"},
            500: {
                "description": "Server error",
                "schema": {
                    "type": "object",
                    "properties": {"error": {"type": "string"}},
                },
            },
        },
    }
)
def update_profile_picture() -> tuple[Response, int]:
    """
    Update user profile picture endpoint.
    Requires profile picture filename.

    Returns:
        tuple[Response, int]: JSON response with success/error message and HTTP status code
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        profile_picture = data.get("profile_picture")
        if not profile_picture:
            return jsonify({"error": "Profile picture is required"}), 400

        if not ProfilePicture.is_valid_picture(profile_picture):
            return jsonify({"error": "Invalid profile picture"}), 400

        user_id = uuid.UUID(get_jwt_identity())
        change_request = UserChangeProfilePictureRequestModel(
            user_id=user_id, profile_picture=profile_picture
        )

        success = user_repository.change_profile_picture(change_request)

        if success:
            logger.info(f"Profile picture updated successfully for user: {user_id}")
            return jsonify({"message": "Profile picture updated successfully"}), 200
        else:
            logger.warning(f"Profile picture update failed for user: {user_id}")
            return jsonify({"error": "Failed to update profile picture"}), 400

    except Exception as exception:
        logger.error(f"Error in update_profile_picture route: {exception}")
        return jsonify(
            {"error": "An error occurred while updating profile picture"}
        ), 500
