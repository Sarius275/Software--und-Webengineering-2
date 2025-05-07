import uuid
from unittest.mock import MagicMock, patch

from sqlalchemy.exc import SQLAlchemyError

from app.models.user.requests import UserCreateRequestModel
from app.models.user.responses.user_response_model import UserResponseModel
from app.repositories.database_connector import DatabaseConnector
from app.repositories.user_repository import UserRepository, User

import pytest


class TestUserRepository:
    @pytest.fixture
    def mock_db(self) -> MagicMock:
        """Mock the database connector"""
        mock_db = MagicMock(spec=DatabaseConnector)
        mock_db.engine = MagicMock()
        return mock_db

    @pytest.fixture
    def user_repository(self, mock_db: MagicMock) -> UserRepository:
        """
        Mock the user repositories

        Args:
            mock_db: MagicMock
        Returns:
            UserRepository
        """
        return UserRepository(mock_db)

    @pytest.fixture
    def user_create_request(self) -> UserCreateRequestModel:
        """Returns user create request model"""
        return UserCreateRequestModel(
            username="testuser", email="test@example.com", password="password123"
        )

    def test_create_user_success(
        self,
        user_repository: UserRepository,
        user_create_request: UserCreateRequestModel,
    ):
        """Test if the user can be successfully created"""
        mock_session = MagicMock()
        mock_user = MagicMock(spec=User)
        test_uuid = str(uuid.uuid4())
        mock_user.user_id = test_uuid
        mock_user.username = "testuser"

        with patch("app.repositories.user_repository.Session") as mock_session_class:
            mock_session_class.return_value.__enter__.return_value = mock_session

            with patch("app.repositories.user_repository.User") as mock_user_class:
                mock_user_class.return_value = mock_user

                result = user_repository.create_user(user_create_request)

                mock_user_class.assert_called_once_with(
                    username=user_create_request.username,
                    email=user_create_request.email,
                    password=user_create_request.password,
                )
                mock_session.add.assert_called_once_with(mock_user)
                mock_session.commit.assert_called_once()

                assert isinstance(result, UserResponseModel)
                assert result.userId == test_uuid
                assert result.username == "testuser"

    def test_create_user_exception(
        self,
        user_repository: UserRepository,
        user_create_request: UserCreateRequestModel,
    ):
        """Test if the exception in the user creates function works"""
        with patch("app.repositories.user_repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.commit.side_effect = SQLAlchemyError("Test exception")

            with patch("app.repositories.user_repository.User") as mock_user_class:
                mock_user = MagicMock(spec=User)
                mock_user_class.return_value = mock_user

                with patch(
                    "app.repositories.user_repository.logger.error"
                ) as mock_print:
                    result = user_repository.create_user(user_create_request)

                    mock_session.add.assert_called_once_with(mock_user)
                    mock_print.assert_called_once()
                    assert result is None
