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
from app.repositories import user_repo
from app.services.security import (
    handle_token_refresh,
    set_tokens_cookies,
    generate_tokens,
)
from app.models.user.requests import UserCreateRequestModel, UserLoginRequestModel
from loguru import logger
from typing import Optional, Union

bp = Blueprint("auth_routes", __name__)

# is_generating_docs = os.environ.get("GENERATING_DOCS") == "true"

# if is_generating_docs:
#     user_repository = None
# else:
#     user_repository = user_repo()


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
    except Exception as exception:
        logger.debug(f"JWT verification failed: {exception}")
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
    user_repository = user_repo()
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

        # Skip actual login in documentation mode
        # if is_generating_docs:
        #     # Mock response for documentation
        #     return redirect(url_for("home_routes.index"))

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
    user_repository = user_repo()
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

        # Skip actual database operations in documentation mode
        # if is_generating_docs:
        #     # Mock response for documentation
        #     return redirect(url_for("home_routes.index"))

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


@bp.route("/forgot-password", methods=["GET", "POST"])
@swag_from(
    {
        "tags": ["Authentication"],
        "summary": "Forgot password",
        "description": "Handles GET and POST for forgot password. GET returns the forgot password form; POST processes the request and sends a reset email.",
        "parameters": [
            {
                "name": "body",
                "in": "body",
                "required": True,
                "schema": {"$ref": "#/components/schemas/ForgotPasswordRequest"},
                "description": "Forgot password request payload",
            }
        ],
        "responses": {
            200: {
                "description": "Email sent successfully",
            },
            400: {"description": "Missing or invalid email"},
            401: {"description": "Unauthorized"},
        },
    }
)
def forgot_password() -> Union[str, Response]:
    """
    Handle forgot password requests.
    GET: Displays the forgot password form
    POST: Processes the request and sends a reset email

    Returns:
        Union[str, Response]: Rendered template or redirect/response
    """
    user_repository = user_repo()

    # If already logged in, redirect to home
    redirect_response = check_auth_redirect()
    if redirect_response:
        return redirect_response

    if request.method == "POST":
        email = request.form.get("email")

        # Validate inputs
        if not email:
            return render_template(
                "forgot_password.html",
                active_page="forgot_password",
                error="Email is required",
            )

        # Skip actual forgot password logic in documentation mode
        # if is_generating_docs:
        #     # Mock response for documentation
        #     return redirect(url_for("home_routes.index"))

        if not user_repository.is_email_already_used(email):
            return render_template(
                "forgot_password.html", active_page="forgot_password", error="Email not found"
            )

        # For best security practice, we should check if the email is already used!!!!💯
        # if not user_repository.is_email_already_used(email):
        #     return render_template(
        #         "forgot_password.html", active_page="forgot_password", error="Email already in use"
        #     )

        # Forgot password logic
        # ...

        return render_template(
            "forgot_password_success.html",
            active_page="forgot_password_success",
        )

    # GET
    return render_template("forgot_password.html", active_page="forgot_password")


@bp.route("/reset-password/<token>", methods=["GET", "POST"])
@swag_from(
    {
        "tags": ["Authentication"],
        "summary": "Reset password",
        "description": "Handles GET and POST for reset password. GET returns the reset password form if the token is valid; POST processes the new password if the token is valid.",
        "parameters": [
            {
                "name": "token",
                "in": "path",
                "required": True,
                "schema": {"type": "string"},
                "description": "The password reset token",
            }
        ],
        "responses": {
            200: {
                "description": "Password reset successful",
            },
            400: {"description": "Invalid or expired token"},
            401: {"description": "Unauthorized"},
        },
    }
)
def reset_password(token) -> Union[str, Response]:
    """
    Handle password reset requests using a token.
    GET: Displays the password reset form if the token is valid
    POST: Processes the new password if the token is valid

    Args:
        token (str): The password reset token.

    Returns:
        Union[str, Response]: Rendered template or redirect/response
    """
    user_repository = user_repo()
    # If already logged in, redirect to home
    redirect_response = check_auth_redirect()
    if redirect_response:
        return redirect_response

    if request.method == "POST":
        new_password = request.form.get("new_password")
        confirm_password = request.form.get("confirm_password")

        # Validate inputs
        if not new_password or not confirm_password:
            return render_template(
                "reset_password.html",
                active_page="reset_password",
                error="New password and confirm password are required",
            )

        if new_password != confirm_password:
            return render_template(
                "reset_password.html",
                active_page="reset_password",
                error="Passwords do not match",
            )

        # Skip actual reset password logic in documentation mode
        # if is_generating_docs:
        #     # Mock response for documentation
        #     return redirect(url_for("home_routes.index"))

        # Reset password logic
        # ...

        return render_template(
            "reset_password_success.html",
            active_page="reset_password_success",
        )

    # GET
    return render_template("reset_password.html", active_page="reset_password")
