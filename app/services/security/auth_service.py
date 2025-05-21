from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt_identity,
    verify_jwt_in_request,
    get_jwt,
    set_access_cookies,
    set_refresh_cookies,
    unset_jwt_cookies,
)
from datetime import datetime, timezone, timedelta
from loguru import logger
from flask import request, make_response, jsonify, redirect, url_for, Response
import jwt
import uuid
from typing import Optional, Any, Tuple

# TODO: move to utils, as these are here just for code duplication


def generate_tokens(identity: Any) -> Tuple[str, str]:
    """
    Generate access and refresh tokens for a user.

    Args:
        identity (Any): User identifier (user_id as UUID or string)

    Returns:
        tuple: (access_token, refresh_token)
    """
    if isinstance(identity, uuid.UUID):
        identity = str(identity)

    access_token = create_access_token(identity=identity)
    refresh_token = create_refresh_token(identity=identity)
    logger.debug(f"Generated tokens for user {identity}")
    return access_token, refresh_token


def set_tokens_cookies(
    response: Response, access_token: str, refresh_token: Optional[str] = None
) -> Response:
    """
    Set the access and refresh tokens in the response.

    Args:
        response (Response): Flask response object
        access_token (str): JWT access token
        refresh_token (Optional[str]): JWT refresh token, if None only access token is set

    Returns:
        Response: Flask response with cookies set
    """
    set_access_cookies(response, access_token)
    if refresh_token:
        set_refresh_cookies(response, refresh_token)
    return response


def get_current_user() -> Optional[Any]:
    """
    Returns the current authenticated user's identity.

    Returns:
        Any: The user's identity (user_id) or None if not authenticated
    """
    try:
        verify_jwt_in_request()
        return get_jwt_identity()
    except jwt.exceptions.ExpiredSignatureError:
        logger.debug("Token has expired")
        return None
    except Exception as exception:
        logger.debug(f"Failed to get current user: {exception}")
        return None


def is_authenticated() -> bool:
    """
    Checks if a user is currently authenticated.

    Returns:
        bool: True if authenticated, False otherwise
    """
    try:
        verify_jwt_in_request()
        identity = get_jwt_identity()
        return identity is not None
    except jwt.exceptions.ExpiredSignatureError:
        logger.debug("Token has expired")
        return False
    except Exception as exception:
        logger.debug(f"Authentication check failed: {exception}")
        return False


def refresh_expiring_jwts(response: Response) -> Response:
    """
    After request handler to refresh JWTs that are close to expiring.
    Implements token rotation for refresh tokens and auto-refresh for access tokens.

    Args:
        response: The Flask response object

    Returns:
        Response: The modified response with refreshed tokens if applicable
    """
    if request.path.startswith("/static"):
        return response

    try:
        # optional=True -> handle both cases:
        # 1. No token present (not logged in)
        # 2. Valid token that needs refresh
        verify_jwt_in_request(optional=True)
        jwt_data = get_jwt()

        if not jwt_data:
            return response

        if jwt_data.get("type") == "refresh":
            current_user = get_jwt_identity()
            new_access_token, new_refresh_token = generate_tokens(current_user)

            set_tokens_cookies(response, new_access_token, new_refresh_token)
            logger.debug(f"Rotated refresh token for {current_user}")
            return response

        # access token: check if close to expiring
        exp_timestamp = jwt_data["exp"]
        now = datetime.now(timezone.utc)
        target_timestamp = datetime.timestamp(now + timedelta(minutes=30))

        if target_timestamp > exp_timestamp:
            current_user = get_jwt_identity()
            new_access_token, _ = generate_tokens(current_user)
            set_tokens_cookies(response, new_access_token)
            logger.debug(f"Auto-refreshed access token for {current_user}")

    except jwt.exceptions.InvalidSignatureError as exception:
        logger.warning(f"Invalid token signature detected: {exception}, forcing logout")
        response = make_response(redirect(url_for("auth_routes.login")))
        unset_jwt_cookies(response)
        return response

    except jwt.exceptions.ExpiredSignatureError:
        # Check if a valid refresh token exists and use it
        try:
            # Verify refresh token specifically
            verify_jwt_in_request(refresh=True)
            current_user = get_jwt_identity()

            # Get token data to see if it's a refresh token
            jwt_data = get_jwt()
            if jwt_data.get("type") == "refresh":
                new_access_token, new_refresh_token = generate_tokens(current_user)

                set_tokens_cookies(response, new_access_token, new_refresh_token)
                logger.debug(
                    f"Used refresh token to generate new access token for {current_user}"
                )
                # TODO: implement reload site? because html stuff wont update instantly
                return response
        except jwt.exceptions.InvalidSignatureError as exception:
            logger.warning(
                f"Invalid refresh token signature detected: {exception}, forcing logout"
            )
            response = make_response(redirect(url_for("auth_routes.login")))
            unset_jwt_cookies(response)
            return response
        except Exception as exception:
            # If refresh token verification fails, clear all cookies
            logger.debug(
                f"Refresh token invalid or expired: {exception}, clearing cookies"
            )
            unset_jwt_cookies(response)
            return response

    except (RuntimeError, KeyError) as exception:
        logger.debug(f"No valid JWT found or error during refresh: {exception}")
        return response

    return response


def handle_token_refresh() -> Response:
    """
    Handles token refresh requests.
    Implements refresh token rotation for security.

    Returns:
        Response: Flask response with new tokens
    """
    try:
        current_user = get_jwt_identity()

        # Create new tokens
        new_access_token, new_refresh_token = generate_tokens(current_user)

        if request.method == "GET":
            response = make_response(redirect(url_for("home_routes.index")))
        else:
            response = make_response(jsonify({"msg": "Token refreshed successfully"}))

        set_tokens_cookies(response, new_access_token, new_refresh_token)

        logger.debug(f"Tokens rotated for {current_user}")
        return response

    except Exception as exception:
        logger.error(f"Error during token refresh: {exception}")
        return redirect(url_for("auth_routes.login"))
