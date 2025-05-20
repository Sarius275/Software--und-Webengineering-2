from flasgger import swag_from
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    make_response,
    Response,
)
from flask_jwt_extended import (
    unset_jwt_cookies,
    get_jwt_identity,
    jwt_required,
    verify_jwt_in_request,
)
from app.repositories.user_repository import UserRepository
from app.repositories import DatabaseConnector
from app.repositories.database_connection import default_connection
from app.services.security import (
    handle_token_refresh,
    set_tokens_cookies,
    generate_tokens,
)
from app.models.user.requests import UserCreateRequestModel, UserLoginRequestModel
from loguru import logger
from typing import Optional, Union
import uuid

bp = Blueprint("auth_routes", __name__)

# Initialize database connector and user repository
connector = DatabaseConnector(connection=default_connection())
connector.connect()
user_repository = UserRepository(database=connector)


def check_auth_redirect() -> Optional[Response]:
    """
    Check if user is already authenticated and redirect if needed.

    Returns:
        Optional[Response]: Redirect response if authenticated, None otherwise
    """
    try:
        verify_jwt_in_request(optional=True)
        if get_jwt_identity():
            return redirect(url_for("home_routes.index"))
        return None
    except Exception as e:
        logger.debug(f"JWT verification failed: {e}")
        return None


@bp.route("/login", methods=["GET", "POST"])
@swag_from(
    {
        "tags": ["Authentication"],
        "summary": "User login",
        "description": "Handles GET and POST for user login. GET returns the login form; POST processes credentials and sets JWT cookies.",
        "parameters": [
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {"$ref": "#/components/schemas/UserLoginRequest"},
                "description": "Login credentials payload",
            }
        ],
        "responses": {
            200: {
                "description": "Successful login; tokens set in cookies",
                "schema": {"$ref": "#/components/schemas/UserLoginResponse"},
            },
            400: {"description": "Missing or invalid credentials"},
            401: {"description": "Unauthorized"},
        },
    }
)
def login() -> Union[str, Response]:
    """
    Handle login requests.
    GET: Displays the login form
    POST: Processes login credentials and sets JWT cookies

    Returns:
        Union[str, Response]: Rendered template or redirect response
    """
    # If already logged in, redirect to home
    redirect_response = check_auth_redirect()
    if redirect_response:
        return redirect_response

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        # Validate inputs
        if not email or not password:
            return render_template(
                "login.html",
                active_page="login",
                error="Email and password are required",
            )

        login_request = UserLoginRequestModel(email=email, password=password)
        user = user_repository.login(login_request)

        if user:
            access_token, refresh_token = generate_tokens(str(user.user_id))

            response = make_response(redirect(url_for("home_routes.index")))
            set_tokens_cookies(response, access_token, refresh_token)

            logger.debug(f"Login successful for {email}")
            return response
        else:
            logger.debug(f"Login failed for {email}")
            return render_template(
                "login.html", active_page="login", error="Invalid email or password"
            )

    # GET request - show login form
    return render_template("login.html", active_page="login")


@bp.route("/signup", methods=["GET", "POST"])
@swag_from(
    {
        "tags": ["Authentication"],
        "summary": "User signup",
        "parameters": [
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {"$ref": "#/components/schemas/UserCreateRequest"},
                "description": "Registration payload",
            }
        ],
        "responses": {
            201: {
                "description": "User created successfully",
                "schema": {"$ref": "#/components/schemas/UserCreateResponse"},
            },
            400: {"description": "Validation errors or duplicate entries"},
        },
    }
)
def signup() -> Union[str, Response]:
    """
    Handle signup requests.
    GET: Displays the signup form
    POST: Processes registration information

    Returns:
        Union[str, Response]: Rendered template or redirect response
    """
    # If already logged in, redirect to home
    redirect_response = check_auth_redirect()
    if redirect_response:
        return redirect_response

    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm-password")

        # Validate inputs as the signup repo has no validation
        if not username or not email or not password or not confirm_password:
            return render_template(
                "signup.html", active_page="signup", error="All fields are required"
            )

        if password != confirm_password:
            return render_template(
                "signup.html", active_page="signup", error="Passwords do not match"
            )

        if user_repository.is_email_already_used(email):
            return render_template(
                "signup.html", active_page="signup", error="Email already in use"
            )

        if user_repository.is_username_already_used(username):
            return render_template(
                "signup.html", active_page="signup", error="Username already in use"
            )

        # For best security practice, we should check if the password is already used!!!!💯
        # if not user_repository.is_password_already_used(password):
        #     return render_template(
        #         "signup.html", active_page="signup", error="Password already in use"
        #     )

        create_request = UserCreateRequestModel(
            username=username, email=email, password=password
        )

        user = user_repository.create_user(create_request)

        if not user:
            return render_template(
                "signup.html", active_page="signup", error="Failed to create user"
            )

        access_token, refresh_token = generate_tokens(str(user.user_id))

        response = make_response(redirect(url_for("home_routes.index")))
        set_tokens_cookies(response, access_token, refresh_token)

        logger.debug(f"Signup successful for {email}")

        return response

    # GET
    return render_template("signup.html", active_page="signup")


@bp.route("/logout")
@swag_from(
    {
        "tags": ["Authentication"],
        "summary": "User logout",
        "description": "Clears JWT cookies and redirects to home page.",
        "responses": {302: {"description": "Redirect to home page with cookies unset"}},
    }
)
def logout() -> Response:
    """
    Handles logout requests by clearing JWT cookies.

    Returns:
        Response: Redirect response with cleared cookies
    """
    response = make_response(redirect(url_for("home_routes.index")))
    unset_jwt_cookies(response)
    logger.debug("User logged out")
    return response


@bp.route("/refresh", methods=["GET", "POST"])
@jwt_required(refresh=True)
@swag_from(
    {
        "tags": ["Authentication"],
        "summary": "Refresh access token",
        "responses": {
            200: {
                "description": "New tokens set in cookies",
                "schema": {"$ref": "#/components/schemas/UserLoginResponse"},
            },
            401: {"description": "Invalid or missing refresh token"},
        },
    }
)
def refresh() -> Response:
    """
    Refreshes the access token using a valid refresh token.
    Implements token rotation for security.

    Returns:
        Response: Response with refreshed tokens
    """
    return handle_token_refresh()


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
    except Exception as e:
        logger.error(f"Error in account route: {e}")
        return redirect(url_for("auth_routes.login"))
