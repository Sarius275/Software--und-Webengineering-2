import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone, timedelta
from flask import Flask
import jwt
import uuid

from app.routes.auth_routes import bp as auth_bp
from app.routes.home_routes import bp as home_bp

from app.services.security import (
    generate_tokens,
    get_current_user,
    is_authenticated,
    refresh_expiring_jwts,
    handle_token_refresh,
)


class TestAuthService:
    @pytest.fixture
    def app(self):
        """Create a test Flask app instance"""
        app = Flask(__name__)
        app.config["JWT_SECRET_KEY"] = "test-secret-key"
        app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=1)
        app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(days=30)
        return app

    @pytest.fixture
    def user_id(self):
        """Create a test user ID"""
        return str(uuid.uuid4())

    def test_generate_tokens(self, user_id):
        """Test token generation with UUID identity"""
        with (
            patch(
                "app.services.security.auth_service.create_access_token"
            ) as mock_access,
            patch(
                "app.services.security.auth_service.create_refresh_token"
            ) as mock_refresh,
        ):
            mock_access.return_value = "test_access_token"
            mock_refresh.return_value = "test_refresh_token"

            access_token, refresh_token = generate_tokens(user_id)

            mock_access.assert_called_once_with(identity=user_id)
            mock_refresh.assert_called_once_with(identity=user_id)
            assert access_token == "test_access_token"
            assert refresh_token == "test_refresh_token"

    def test_generate_tokens_with_uuid_object(self):
        """Test token generation with UUID object"""
        test_uuid = uuid.uuid4()
        with (
            patch(
                "app.services.security.auth_service.create_access_token"
            ) as mock_access,
            patch(
                "app.services.security.auth_service.create_refresh_token"
            ) as mock_refresh,
        ):
            mock_access.return_value = "test_access_token"
            mock_refresh.return_value = "test_refresh_token"

            access_token, refresh_token = generate_tokens(test_uuid)

            mock_access.assert_called_once_with(identity=str(test_uuid))
            mock_refresh.assert_called_once_with(identity=str(test_uuid))
            assert access_token == "test_access_token"
            assert refresh_token == "test_refresh_token"

    def test_get_current_user_authenticated(self, user_id):
        """Test getting current user when authenticated"""
        with (
            patch(
                "app.services.security.auth_service.verify_jwt_in_request"
            ) as mock_verify,
            patch(
                "app.services.security.auth_service.get_jwt_identity"
            ) as mock_identity,
        ):
            mock_verify.return_value = None
            mock_identity.return_value = user_id

            user = get_current_user()

            mock_verify.assert_called_once()
            mock_identity.assert_called_once()
            assert user == user_id

    def test_get_current_user_not_authenticated(self):
        """Test getting current user when not authenticated"""
        with patch(
            "app.services.security.auth_service.verify_jwt_in_request"
        ) as mock_verify:
            mock_verify.side_effect = Exception("Not authenticated")

            user = get_current_user()

            mock_verify.assert_called_once()
            assert user is None

    def test_is_authenticated_true(self, user_id):
        """Test authentication check when user is authenticated"""
        with (
            patch(
                "app.services.security.auth_service.verify_jwt_in_request"
            ) as mock_verify,
            patch(
                "app.services.security.auth_service.get_jwt_identity"
            ) as mock_identity,
        ):
            mock_verify.return_value = None
            mock_identity.return_value = user_id

            result = is_authenticated()

            mock_verify.assert_called_once()
            mock_identity.assert_called_once()
            assert result is True

    def test_is_authenticated_false(self):
        """Test authentication check when user is not authenticated"""
        with patch(
            "app.services.security.auth_service.verify_jwt_in_request"
        ) as mock_verify:
            mock_verify.side_effect = Exception("Not authenticated")

            result = is_authenticated()

            mock_verify.assert_called_once()
            assert result is False

    def test_is_authenticated_expired_token(self):
        """Test authentication check with expired token"""
        with patch(
            "app.services.security.auth_service.verify_jwt_in_request"
        ) as mock_verify:
            mock_verify.side_effect = [
                jwt.exceptions.ExpiredSignatureError("Token has expired"),
            ]

            result = is_authenticated()

            assert result is False

    def test_refresh_expiring_jwts_static_file(self, app):
        """Test JWT refresh skipping for static files"""
        with app.test_request_context("/static/test.css"):
            response = MagicMock()
            result = refresh_expiring_jwts(response)
            assert result == response

    def test_refresh_expiring_jwts_no_jwt(self, app):
        """Test JWT refresh when no JWT is present"""
        with app.test_request_context("/"):
            response = MagicMock()
            result = refresh_expiring_jwts(response)
            assert result == response

    def test_refresh_expiring_jwts_refresh_token(self, app, user_id):
        """Test JWT refresh with refresh token"""
        with app.test_request_context("/"):
            response = MagicMock()
            mock_jwt = {
                "type": "refresh",
                "exp": datetime.now(timezone.utc).timestamp() + 3600,
            }

            with (
                patch(
                    "app.services.security.auth_service.verify_jwt_in_request"
                ) as mock_verify,
                patch(
                    "app.services.security.auth_service.get_jwt", return_value=mock_jwt
                ),
                patch(
                    "app.services.security.auth_service.get_jwt_identity",
                    return_value=user_id,
                ),
                patch(
                    "app.services.security.auth_service.create_access_token",
                    return_value="new_access_token",
                ),
                patch(
                    "app.services.security.auth_service.create_refresh_token",
                    return_value="new_refresh_token",
                ),
                patch(
                    "app.services.security.auth_service.set_tokens_cookies"
                ) as mock_set_tokens,
            ):
                result = refresh_expiring_jwts(response)

                mock_verify.assert_called_once_with(optional=True)
                mock_set_tokens.assert_called_once_with(
                    response, "new_access_token", "new_refresh_token"
                )
                assert result == response

    def test_refresh_expiring_jwts_access_token_not_expiring(self, app):
        """Test JWT refresh when access token is not close to expiring"""
        with app.test_request_context("/"):
            response = MagicMock()
            mock_jwt = {
                "type": "access",
                "exp": datetime.now(timezone.utc).timestamp() + 3600,  # 1 hour from now
            }

            with (
                patch(
                    "app.services.security.auth_service.verify_jwt_in_request"
                ) as mock_verify,
                patch(
                    "app.services.security.auth_service.get_jwt", return_value=mock_jwt
                ),
            ):
                result = refresh_expiring_jwts(response)

                mock_verify.assert_called_once_with(optional=True)
                assert result == response

    def test_refresh_expiring_jwts_access_token_expiring(self, app, user_id):
        """Test JWT refresh when access token is close to expiring"""
        with app.test_request_context("/"):
            response = MagicMock()
            mock_jwt = {
                "type": "access",
                "exp": datetime.now(timezone.utc).timestamp()
                + 300,  # 5 minutes from now
            }

            with (
                patch(
                    "app.services.security.auth_service.verify_jwt_in_request"
                ) as mock_verify,
                patch(
                    "app.services.security.auth_service.get_jwt", return_value=mock_jwt
                ),
                patch(
                    "app.services.security.auth_service.get_jwt_identity",
                    return_value=user_id,
                ),
                patch(
                    "app.services.security.auth_service.create_access_token",
                    return_value="new_token",
                ),
            ):
                result = refresh_expiring_jwts(response)

                mock_verify.assert_called_once_with(optional=True)
                assert result == response

    def test_handle_token_refresh_success_get(self, app, user_id):
        """Test successful token refresh with GET request"""
        app.register_blueprint(auth_bp)
        app.register_blueprint(home_bp)

        with app.test_request_context("/refresh"):
            response = MagicMock()
            mock_jwt = {"jti": "test_jti"}

            with (
                patch(
                    "app.services.security.auth_service.get_jwt_identity",
                    return_value=user_id,
                ),
                patch(
                    "app.services.security.auth_service.get_jwt", return_value=mock_jwt
                ),
                patch(
                    "app.services.security.auth_service.create_access_token",
                    return_value="new_access_token",
                ),
                patch(
                    "app.services.security.auth_service.create_refresh_token",
                    return_value="new_refresh_token",
                ),
                patch(
                    "app.services.security.auth_service.make_response"
                ) as mock_make_response,
                patch(
                    "app.services.security.auth_service.set_access_cookies"
                ) as mock_set_access,
                patch(
                    "app.services.security.auth_service.set_refresh_cookies"
                ) as mock_set_refresh,
            ):
                mock_make_response.return_value = response
                result = handle_token_refresh()

                mock_make_response.assert_called_once()
                mock_set_access.assert_called_once_with(response, "new_access_token")
                mock_set_refresh.assert_called_once_with(response, "new_refresh_token")
                assert result == response

    def test_handle_token_refresh_success_post(self, app, user_id):
        """Test successful token refresh with POST request"""
        with app.test_request_context("/refresh", method="POST"):
            response = MagicMock()
            mock_jwt = {"jti": "test_jti"}

            with (
                patch(
                    "app.services.security.auth_service.get_jwt_identity",
                    return_value=user_id,
                ),
                patch(
                    "app.services.security.auth_service.get_jwt", return_value=mock_jwt
                ),
                patch(
                    "app.services.security.auth_service.create_access_token",
                    return_value="new_access_token",
                ),
                patch(
                    "app.services.security.auth_service.create_refresh_token",
                    return_value="new_refresh_token",
                ),
                patch(
                    "app.services.security.auth_service.make_response"
                ) as mock_make_response,
                patch(
                    "app.services.security.auth_service.set_access_cookies"
                ) as mock_set_access,
                patch(
                    "app.services.security.auth_service.set_refresh_cookies"
                ) as mock_set_refresh,
            ):
                mock_make_response.return_value = response
                result = handle_token_refresh()

                mock_make_response.assert_called_once()
                mock_set_access.assert_called_once_with(response, "new_access_token")
                mock_set_refresh.assert_called_once_with(response, "new_refresh_token")
                assert result == response

    def test_handle_token_refresh_error(self, app):
        """Test token refresh error handling"""
        app.register_blueprint(auth_bp)

        with app.test_request_context("/refresh"):
            with (
                patch(
                    "app.services.security.auth_service.get_jwt_identity",
                    side_effect=Exception("Test error"),
                ),
                patch("app.services.security.auth_service.redirect") as mock_redirect,
            ):
                mock_redirect.return_value = "redirect_response"
                result = handle_token_refresh()

                mock_redirect.assert_called_once()
                assert result == "redirect_response"

    def test_refresh_expiring_jwts_expired_token_with_refresh(self, app, user_id):
        """Test JWT refresh when access token is expired but valid refresh token exists"""
        with app.test_request_context("/"):
            response = MagicMock()

            # First call raises ExpiredSignatureError, second call succeeds
            verify_side_effects = [
                jwt.exceptions.ExpiredSignatureError("Token expired"),
                None,
            ]

            with patch(
                "app.services.security.auth_service.verify_jwt_in_request",
                side_effect=verify_side_effects,
            ) as mock_verify:
                # Setup nested mocks for the refresh token path
                with (
                    patch(
                        "app.services.security.auth_service.get_jwt_identity",
                        return_value=user_id,
                    ),
                    patch(
                        "app.services.security.auth_service.get_jwt",
                        return_value={"type": "refresh"},
                    ),
                    patch(
                        "app.services.security.auth_service.create_access_token",
                        return_value="new_access_token",
                    ),
                    patch(
                        "app.services.security.auth_service.create_refresh_token",
                        return_value="new_refresh_token",
                    ),
                    patch(
                        "app.services.security.auth_service.set_access_cookies"
                    ) as mock_set_access,
                    patch(
                        "app.services.security.auth_service.set_refresh_cookies"
                    ) as mock_set_refresh,
                ):
                    result = refresh_expiring_jwts(response)

                    assert mock_verify.call_count == 2
                    mock_verify.assert_any_call(optional=True)
                    mock_verify.assert_any_call(refresh=True)
                    mock_set_access.assert_called_once_with(
                        response, "new_access_token"
                    )
                    mock_set_refresh.assert_called_once_with(
                        response, "new_refresh_token"
                    )
                    assert result == response

    def test_refresh_expiring_jwts_expired_token_no_refresh(self, app):
        """Test JWT refresh when access token is expired and no valid refresh token exists"""
        with app.test_request_context("/"):
            response = MagicMock()

            # Both access and refresh token verification fail
            verify_side_effects = [
                jwt.exceptions.ExpiredSignatureError("Access token expired"),
                Exception("Refresh token invalid"),
            ]

            with (
                patch(
                    "app.services.security.auth_service.verify_jwt_in_request",
                    side_effect=verify_side_effects,
                ) as mock_verify,
                patch(
                    "app.services.security.auth_service.unset_jwt_cookies"
                ) as mock_unset_cookies,
            ):
                result = refresh_expiring_jwts(response)

                assert mock_verify.call_count == 2
                mock_verify.assert_any_call(optional=True)
                mock_verify.assert_any_call(refresh=True)
                mock_unset_cookies.assert_called_once_with(response)
                assert result == response

    def test_refresh_expiring_jwts_invalid_signature(self, app):
        """Test JWT refresh when token has invalid signature"""
        with app.test_request_context("/"):
            response = MagicMock()
            
            with (
                patch(
                    "app.services.security.auth_service.verify_jwt_in_request",
                    side_effect=jwt.exceptions.InvalidSignatureError("Invalid signature"),
                ) as mock_verify,
                patch(
                    "app.services.security.auth_service.make_response"
                ) as mock_make_response,
                patch(
                    "app.services.security.auth_service.redirect"
                ) as mock_redirect,
                patch(
                    "app.services.security.auth_service.unset_jwt_cookies"
                ) as mock_unset_cookies,
                patch(
                    "app.services.security.auth_service.url_for",
                    return_value="/login"
                ) as mock_url_for,
            ):
                mock_redirect.return_value = "redirect_response"
                mock_make_response.return_value = "final_response"
                
                result = refresh_expiring_jwts(response)
                
                mock_verify.assert_called_once_with(optional=True)
                mock_url_for.assert_called_once_with("auth_routes.login")
                mock_redirect.assert_called_once_with("/login")
                mock_make_response.assert_called_once_with("redirect_response")
                mock_unset_cookies.assert_called_once()
                assert result == "final_response"

    def test_refresh_expiring_jwts_invalid_refresh_signature(self, app, user_id):
        """Test JWT refresh when refresh token has invalid signature"""
        with app.test_request_context("/"):
            response = MagicMock()
            
            # First call raises ExpiredSignatureError, second call raises InvalidSignatureError
            verify_side_effects = [
                jwt.exceptions.ExpiredSignatureError("Token expired"),
                jwt.exceptions.InvalidSignatureError("Invalid signature"),
            ]
            
            with (
                patch(
                    "app.services.security.auth_service.verify_jwt_in_request",
                    side_effect=verify_side_effects,
                ) as mock_verify,
                patch(
                    "app.services.security.auth_service.make_response"
                ) as mock_make_response,
                patch(
                    "app.services.security.auth_service.redirect"
                ) as mock_redirect,
                patch(
                    "app.services.security.auth_service.unset_jwt_cookies"
                ) as mock_unset_cookies,
                patch(
                    "app.services.security.auth_service.url_for",
                    return_value="/login"
                ) as mock_url_for,
            ):
                mock_redirect.return_value = "redirect_response"
                mock_make_response.return_value = "final_response"
                
                result = refresh_expiring_jwts(response)
                
                assert mock_verify.call_count == 2
                mock_verify.assert_any_call(optional=True)
                mock_verify.assert_any_call(refresh=True)
                mock_url_for.assert_called_once_with("auth_routes.login")
                mock_redirect.assert_called_once_with("/login")
                mock_make_response.assert_called_once_with("redirect_response")
                mock_unset_cookies.assert_called_once()
                assert result == "final_response"