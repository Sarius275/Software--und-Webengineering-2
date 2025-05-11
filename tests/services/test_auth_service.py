import pytest
from unittest.mock import patch
from flask_jwt_extended import create_access_token
from app.services.security.auth_service import app


class TestAuthService:
    @pytest.fixture
    def client(self):
        """Fixture for the Flask test client"""
        app.config["TESTING"] = True
        with app.test_client() as client:
            yield client

    def test_login_success(self, client):
        """Tests successful login"""
        with patch(
            "app.services.auth_service.create_access_token"
        ) as mock_create_token:
            mock_create_token.return_value = "mocked_token"
            response = client.post(
                "/login",
                json={"username": "test", "password": "test"},
            )
            assert response.status_code == 200
            assert response.json == {"access_token": "mocked_token"}

    def test_login_failure(self, client):
        """Tests failed login with incorrect credentials"""
        response = client.post(
            "/login",
            json={"username": "wrong", "password": "wrong"},
        )
        assert response.status_code == 401
        assert response.json == {"msg": "Bad username or password"}

    def test_protected_route_success(self, client):
        """Tests access to a protected route with a valid token"""
        with app.app_context():
            # Todo: Replace with actual user ID in production
            token = create_access_token(identity="test")
        response = client.get(
            "/protected",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        # Todo: Replace with actual user ID in production
        assert response.json == {"logged_in_as": "test"}

    def test_protected_route_unauthorized(self, client):
        """Tests access to a protected route without a token"""
        response = client.get("/protected")
        assert response.status_code == 401

    def test_invalid_json(self, client):
        """Tests handling of invalid JSON data in the request body"""
        response = client.post(
            "/login",
            data="invalid_json",
            content_type="application/json",
        )
        assert response.status_code == 400
        assert response.json == {"msg": "Invalid JSON payload"}

    def test_missing_fields(self, client):
        """Tests missing fields (username or password) in the JSON payload"""
        response = client.post(
            "/login",
            json={"username": "test"},
        )
        assert response.status_code == 400
        assert response.json == {"msg": "Username and password are required"}

    def test_incorrect_http_method(self, client):
        """Tests use of incorrect HTTP methods for the /login route"""
        response = client.get("/login")
        assert response.status_code == 405
