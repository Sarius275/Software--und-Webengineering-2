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
from app.repositories.user_repository import UserRepository
from app.repositories import DatabaseConnector
from app.repositories.database_connection import default_connection
from app.models.user.requests import (
    UserChangePasswordRequestModel,
)
from loguru import logger
from typing import Union, Dict, Any
import uuid


bp = Blueprint("profile_routes", __name__, url_prefix="/profile")

# Initialize database connector and user repository
connector = DatabaseConnector(connection=default_connection())
connector.connect()
user_repository = UserRepository(database=connector)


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
def update_password() -> Dict[str, Any]:
    """
    Update user password endpoint.
    Requires current password, new password.

    Returns:
        Dict[str, Any]: JSON response with success/error message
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

        user_id = uuid.UUID(get_jwt_identity())
        change_request = UserChangePasswordRequestModel(
            user_id=user_id, old_password=current_password, new_password=new_password
        )
        success = user_repository.change_password(change_request)

        if success:
            logger.info(f"Password updated successfully for user: {user_id}")
            return jsonify({"message": "Password updated successfully"}), 200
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
