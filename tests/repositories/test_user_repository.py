import uuid
from typing import Optional
from unittest.mock import MagicMock, patch

from sqlalchemy.exc import SQLAlchemyError

from app.models.user import User
from app.models.user.requests import (
    UserCreateRequestModel,
    UserRequestModel,
    UserDeleteRequestModel,
    UserChangePasswordRequestModel,
    UserChangeUsernameRequestModel,
    UserLoginRequestModel,
    UserChangeProfilePictureRequestModel,
)
from app.models.user.responses.user_response_model import UserResponseModel
from app.repositories.database_connector import DatabaseConnector
from app.repositories.user_repository import UserRepository
from app.utils.enums import ProfilePicture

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
        mock_user = MagicMock()
        test_uuid = str(uuid.uuid4())
        mock_user.user_id = test_uuid
        mock_user.username = "testuser"
        mock_user.profile_picture = ProfilePicture.DEFAULT.value

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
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
                assert result.user_id == test_uuid
                assert result.username == "testuser"
                assert result.profile_picture == ProfilePicture.DEFAULT.value

    def test_create_user_exception(
        self,
        user_repository: UserRepository,
        user_create_request: UserCreateRequestModel,
    ):
        """Test if the exception in the user creates function works"""
        mock_user = MagicMock()

        with patch("app.repositories.user_repository.User") as mock_user_class:
            mock_user_class.return_value = mock_user

            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session
                mock_session.commit.side_effect = SQLAlchemyError("Test exception")

                with patch(
                    "app.repositories.repository.__default_error_message__"
                ) as mock_error_logger:
                    result = user_repository.create_user(user_create_request)

                    mock_session.add.assert_called_once_with(mock_user)
                    mock_error_logger.assert_called_once()
                    assert result is None

    def test_user_success(self, user_repository: UserRepository):
        """Test when the user is successfully retrieved"""
        test_uuid = str(uuid.uuid4())
        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.username = "testuser"

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.get.return_value = mock_user

            result = user_repository.user(test_uuid)

            mock_session.get.assert_called_once_with(User, test_uuid)
            assert result == mock_user

    def test_user_not_found(self, user_repository: UserRepository):
        """Test if the user is not found"""
        test_uuid = str(uuid.uuid4())

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.get.return_value = None

            result = user_repository.user(test_uuid)

            mock_session.get.assert_called_once_with(User, test_uuid)
            assert result is None

    def test_user_exception(self, user_repository: UserRepository):
        """Test if an exception occurs when retrieving the user"""
        test_uuid = str(uuid.uuid4())

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.get.side_effect = SQLAlchemyError("Test exception")

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_logger:
                result = user_repository.user(test_uuid)

                mock_error_logger.assert_called_once()
                assert result is None

    def test_user_with_request_model_success(self, user_repository: UserRepository):
        """Test if the user is successfully retrieved with the RequestModel"""
        test_uuid = str(uuid.uuid4())
        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.username = "testuser"

        request_model = UserRequestModel(user_id=test_uuid)

        with patch.object(user_repository, "user", return_value=mock_user):
            with patch(
                "app.models.user.responses.user_response_model.UserResponseModel.convert"
            ) as mock_convert:
                mock_convert.return_value = UserResponseModel(
                    user_id=test_uuid, username="testuser"
                )

                result = user_repository.user_with_request_model(request_model)

                user_repository.user.assert_called_once_with(test_uuid)
                mock_convert.assert_called_once_with(mock_user)
                assert isinstance(result, UserResponseModel)
                assert result.user_id == test_uuid
                assert result.username == "testuser"

    def test_user_with_request_model_not_found(self, user_repository: UserRepository):
        """Test if the user is not found with the RequestModel"""
        test_uuid = str(uuid.uuid4())
        request_model = UserRequestModel(user_id=test_uuid)

        with patch.object(user_repository, "user", return_value=None):
            with patch(
                "app.models.user.responses.user_response_model.UserResponseModel.convert",
                return_value=None,
            ):
                result = user_repository.user_with_request_model(request_model)

                user_repository.user.assert_called_once_with(test_uuid)
                assert result is None

    def test_delete_user_success(
        self,
        user_repository: UserRepository,
    ):
        """Test successful user deletion"""
        test_uuid = str(uuid.uuid4())
        test_email = "test@example.com"
        delete_request = UserDeleteRequestModel(user_id=test_uuid, email=test_email)

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.email = test_email

        with patch.object(user_repository, "user", return_value=mock_user):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session

                result = user_repository.delete_user(delete_request)

                user_repository.user.assert_called_once_with(test_uuid)
                mock_session.delete.assert_called_once_with(mock_user)
                mock_session.commit.assert_called_once()
                assert result is True

    @staticmethod
    def _run_delete_user_test(
        user_repository: UserRepository,
        user_return_value: Optional[MagicMock],
        request_model: UserDeleteRequestModel,
        expected_result: bool,
    ):
        """Central test logic for delete operations"""
        with patch.object(user_repository, "user", return_value=user_return_value):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session

                result = user_repository.delete_user(request_model)

                user_repository.user.assert_called_once_with(request_model.user_id)
                mock_session.delete.assert_not_called()
                mock_session.commit.assert_not_called()
                assert result is expected_result

    def test_delete_user_email_mismatch(
        self,
        user_repository: UserRepository,
    ):
        """Test user deletion with mismatched e-mail"""
        test_uuid = str(uuid.uuid4())

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.email = "actual@example.com"

        request_model = UserDeleteRequestModel(
            user_id=test_uuid, email="different@example.com"
        )

        self._run_delete_user_test(
            user_repository=user_repository,
            user_return_value=mock_user,
            request_model=request_model,
            expected_result=False,
        )

    def test_delete_user_not_found(
        self,
        user_repository: UserRepository,
    ):
        """Test user deletion if user is not found"""
        test_uuid = str(uuid.uuid4())
        request_model = UserDeleteRequestModel(
            user_id=test_uuid, email="test@example.com"
        )

        self._run_delete_user_test(
            user_repository=user_repository,
            user_return_value=None,
            request_model=request_model,
            expected_result=False,
        )

    def test_delete_user_exception(
        self,
        user_repository: UserRepository,
    ):
        """Test exception for user deletion"""
        test_uuid = str(uuid.uuid4())
        test_email = "test@example.com"
        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.email = test_email

        delete_request = UserDeleteRequestModel(user_id=test_uuid, email=test_email)

        with patch.object(user_repository, "user", return_value=mock_user):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session
                mock_session.commit.side_effect = SQLAlchemyError("Test exception")

                with patch(
                    "app.repositories.repository.__default_error_message__"
                ) as mock_error_logger:
                    result = user_repository.delete_user(delete_request)

                    user_repository.user.assert_called_once_with(test_uuid)
                    mock_session.delete.assert_called_once_with(mock_user)
                    mock_error_logger.assert_called_once()
                    assert result is False

    @staticmethod
    def _run_change_password_test(
        user_repository: UserRepository,
        user_return_value,
        request_model,
        expected_result: bool,
    ):
        """Central test logic for change password"""
        with patch.object(user_repository, "user", return_value=user_return_value):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session

                result = user_repository.change_password(request_model)

                user_repository.user.assert_called_once_with(request_model.user_id)
                mock_session.add.assert_not_called()
                mock_session.commit.assert_not_called()
                assert result is expected_result

    def test_change_password_success(
        self,
        user_repository: UserRepository,
    ):
        """Test successful password change"""
        test_uuid = str(uuid.uuid4())
        old_password = "old_password"
        new_password = "new_password"
        hashed_old_password = "hashed_old_password"

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.password = hashed_old_password

        request_model = UserChangePasswordRequestModel(
            user_id=test_uuid, old_password=old_password, new_password=new_password
        )

        with patch.object(user_repository, "user", return_value=mock_user):
            with patch(
                "app.repositories.user_repository.check_password_hash",
                return_value=True,
            ):
                with patch("app.repositories.repository.Session") as mock_session_class:
                    mock_session = MagicMock()
                    mock_session_class.return_value.__enter__.return_value = (
                        mock_session
                    )

                    result = user_repository.change_password(request_model)

                    user_repository.user.assert_called_once_with(test_uuid)
                    assert mock_user.password == new_password
                    mock_session.add.assert_called_once_with(mock_user)
                    mock_session.commit.assert_called_once()
                    assert result is True

    def test_change_password_user_not_found(
        self,
        user_repository: UserRepository,
    ):
        """Test password change if user is not found"""
        test_uuid = str(uuid.uuid4())
        request_model = UserChangePasswordRequestModel(
            user_id=test_uuid, old_password="old_password", new_password="new_password"
        )
        self._run_change_password_test(
            user_repository=user_repository,
            user_return_value=None,
            request_model=request_model,
            expected_result=False,
        )

    def test_change_password_incorrect_old_password(
        self,
        user_repository: UserRepository,
    ):
        """Test password change with incorrect old password"""
        test_uuid = str(uuid.uuid4())
        stored_password = "actual_password"

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.password = stored_password

        request_model = UserChangePasswordRequestModel(
            user_id=test_uuid,
            old_password="wrong_password",
            new_password="new_password",
        )

        with patch.object(user_repository, "user", return_value=mock_user):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session

                result = user_repository.change_password(request_model)

                user_repository.user.assert_called_once_with(test_uuid)
                mock_session.add.assert_not_called()
                mock_session.commit.assert_not_called()
                assert result is False
                assert mock_user.password == stored_password

    def test_change_password_same_password(
        self,
        user_repository: UserRepository,
    ):
        """Test password change with identical old and new password"""
        test_uuid = str(uuid.uuid4())
        same_password = "same_password"

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.password = same_password

        request_model = UserChangePasswordRequestModel(
            user_id=test_uuid, old_password=same_password, new_password=same_password
        )
        self._run_change_password_test(
            user_repository=user_repository,
            user_return_value=mock_user,
            request_model=request_model,
            expected_result=False,
        )

    def test_change_password_exception(
        self,
        user_repository: UserRepository,
    ):
        """Test exception for password change"""
        test_uuid = str(uuid.uuid4())
        old_password = "old_password"
        new_password = "new_password"
        hashed_old_password = "hashed_old_password"

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.password = hashed_old_password

        request_model = UserChangePasswordRequestModel(
            user_id=test_uuid, old_password=old_password, new_password=new_password
        )

        with patch.object(user_repository, "user", return_value=mock_user):
            with patch(
                "app.repositories.user_repository.check_password_hash",
                return_value=True,
            ):
                with patch("app.repositories.repository.Session") as mock_session_class:
                    mock_session = MagicMock()
                    mock_session_class.return_value.__enter__.return_value = (
                        mock_session
                    )
                    mock_session.commit.side_effect = SQLAlchemyError("Test exception")

                    with patch(
                        "app.repositories.repository.__default_error_message__"
                    ) as mock_error_logger:
                        result = user_repository.change_password(request_model)

                        user_repository.user.assert_called_once_with(test_uuid)
                        assert mock_user.password == new_password
                        mock_session.add.assert_called_once_with(mock_user)
                        mock_error_logger.assert_called_once()
                        assert result is False

    def test_change_username_success(
        self,
        user_repository: UserRepository,
    ):
        """Test successful change of username"""
        test_uuid = str(uuid.uuid4())
        old_username = "old_username"
        new_username = "new_username"

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.username = old_username

        request_model = UserChangeUsernameRequestModel(
            user_id=test_uuid, new_username=new_username
        )

        with patch.object(user_repository, "user", return_value=mock_user):
            with patch.object(
                user_repository, "is_username_already_used", return_value=False
            ):
                with patch("app.repositories.repository.Session") as mock_session_class:
                    mock_session = MagicMock()
                    mock_session_class.return_value.__enter__.return_value = (
                        mock_session
                    )

                    result = user_repository.change_username(request_model)

                    user_repository.user.assert_called_once_with(test_uuid)
                    user_repository.is_username_already_used.assert_called_once_with(
                        new_username
                    )
                    assert mock_user.username == new_username
                    mock_session.add.assert_called_once_with(mock_user)
                    mock_session.commit.assert_called_once()
                    assert result is True

    def test_change_username_user_not_found(
        self,
        user_repository: UserRepository,
    ):
        """Test Change username if user is not found"""
        test_uuid = str(uuid.uuid4())
        new_username = "new_username"

        request_model = UserChangeUsernameRequestModel(
            user_id=test_uuid, new_username=new_username
        )

        with patch.object(user_repository, "user", return_value=None):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session

                result = user_repository.change_username(request_model)

                user_repository.user.assert_called_once_with(test_uuid)
                mock_session.add.assert_not_called()
                mock_session.commit.assert_not_called()
                assert result is False

    def test_change_username_already_used(
        self,
        user_repository: UserRepository,
    ):
        """Test Change username if new name is already in use"""
        test_uuid = str(uuid.uuid4())
        old_username = "old_username"
        new_username = "taken_username"

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.username = old_username

        request_model = UserChangeUsernameRequestModel(
            user_id=test_uuid, new_username=new_username
        )

        with patch.object(user_repository, "user", return_value=mock_user):
            with patch.object(
                user_repository, "is_username_already_used", return_value=True
            ):
                with patch("app.repositories.repository.Session") as mock_session_class:
                    mock_session = MagicMock()
                    mock_session_class.return_value.__enter__.return_value = (
                        mock_session
                    )

                    result = user_repository.change_username(request_model)

                    user_repository.user.assert_called_once_with(test_uuid)
                    user_repository.is_username_already_used.assert_called_once_with(
                        new_username
                    )
                    assert mock_user.username == old_username
                    mock_session.add.assert_not_called()
                    mock_session.commit.assert_not_called()
                    assert result is False

    def test_change_username_exception(
        self,
        user_repository: UserRepository,
    ):
        """Test exception when changing the username"""
        test_uuid = str(uuid.uuid4())
        old_username = "old_username"
        new_username = "new_username"

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.username = old_username

        request_model = UserChangeUsernameRequestModel(
            user_id=test_uuid, new_username=new_username
        )

        with patch.object(user_repository, "user", return_value=mock_user):
            with patch.object(
                user_repository, "is_username_already_used", return_value=False
            ):
                with patch("app.repositories.repository.Session") as mock_session_class:
                    mock_session = MagicMock()
                    mock_session_class.return_value.__enter__.return_value = (
                        mock_session
                    )
                    mock_session.commit.side_effect = SQLAlchemyError("Test exception")

                    with patch(
                        "app.repositories.repository.__default_error_message__"
                    ) as mock_error_logger:
                        result = user_repository.change_username(request_model)

                        user_repository.user.assert_called_once_with(test_uuid)
                        user_repository.is_username_already_used.assert_called_once_with(
                            new_username
                        )
                        mock_session.add.assert_called_once_with(mock_user)
                        mock_error_logger.assert_called_once()
                        assert result is False

    def test_is_username_already_used_true(
        self,
        user_repository: UserRepository,
    ):
        """Test if a username is already in use"""
        test_username = "existing_username"

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_query = MagicMock()
            mock_filter = MagicMock()

            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.query.return_value = mock_query
            mock_query.filter_by.return_value = mock_filter
            mock_filter.first.return_value = MagicMock()

            result = user_repository.is_username_already_used(test_username)

            mock_session.query.assert_called_once_with(User)
            mock_query.filter_by.assert_called_once_with(username=test_username)
            mock_filter.first.assert_called_once()
            assert result is True

    def test_is_username_already_used_false(
        self,
        user_repository: UserRepository,
    ):
        """Test if a username is not yet in use"""
        test_username = "new_username"

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_query = MagicMock()
            mock_filter = MagicMock()

            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.query.return_value = mock_query
            mock_query.filter_by.return_value = mock_filter
            mock_filter.first.return_value = None

            result = user_repository.is_username_already_used(test_username)

            mock_session.query.assert_called_once_with(User)
            mock_query.filter_by.assert_called_once_with(username=test_username)
            mock_filter.first.assert_called_once()
            assert result is False

    def test_is_username_already_used_exception(
        self,
        user_repository: UserRepository,
    ):
        """Test exception when checking whether a username is already in use"""
        test_username = "test_username"

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.query.side_effect = SQLAlchemyError("Test exception")

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_logger:
                result = user_repository.is_username_already_used(test_username)

                mock_session.query.assert_called_once_with(User)
                mock_error_logger.assert_called_once()
                assert result is False

    def test_is_email_already_used_true(
        self,
        user_repository: UserRepository,
    ):
        """Test if an e-mail address is already in use"""
        test_email = "existing@example.com"

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_query = MagicMock()
            mock_filter = MagicMock()

            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.query.return_value = mock_query
            mock_query.filter_by.return_value = mock_filter
            mock_filter.first.return_value = MagicMock()

            result = user_repository.is_email_already_used(test_email)

            mock_session.query.assert_called_once_with(User)
            mock_query.filter_by.assert_called_once_with(email=test_email)
            mock_filter.first.assert_called_once()
            assert result is True

    def test_is_email_already_used_false(
        self,
        user_repository: UserRepository,
    ):
        """Test if an e-mail address is not yet in use"""
        test_email = "new@example.com"

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_query = MagicMock()
            mock_filter = MagicMock()

            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.query.return_value = mock_query
            mock_query.filter_by.return_value = mock_filter
            mock_filter.first.return_value = None

            result = user_repository.is_email_already_used(test_email)

            mock_session.query.assert_called_once_with(User)
            mock_query.filter_by.assert_called_once_with(email=test_email)
            mock_filter.first.assert_called_once()
            assert result is False

    def test_is_email_already_used_exception(
        self,
        user_repository: UserRepository,
    ):
        """Test exception when checking whether an e-mail address is already in use"""
        test_email = "test@example.com"

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.query.side_effect = SQLAlchemyError("Test exception")

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_logger:
                result = user_repository.is_email_already_used(test_email)

                mock_session.query.assert_called_once_with(User)
                mock_error_logger.assert_called_once()
                assert result is False

    def test_login_success(
        self,
        user_repository: UserRepository,
    ):
        """Test successful registration"""
        email = "test@example.com"
        password = "password123"
        test_uuid = str(uuid.uuid4())
        username = "testuser"
        hashed_password = "hashed_password"

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.username = username
        mock_user.password = hashed_password

        request_model = UserLoginRequestModel(email=email, password=password)

        expected_response = UserResponseModel(user_id=test_uuid, username=username)

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_query = MagicMock()
            mock_filter = MagicMock()

            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.query.return_value = mock_query
            mock_query.filter_by.return_value = mock_filter
            mock_filter.first.return_value = mock_user

            with patch(
                "app.repositories.user_repository.check_password_hash",
                return_value=True,
            ):
                with patch(
                    "app.models.user.responses.user_response_model.UserResponseModel.convert",
                    return_value=expected_response,
                ):
                    result = user_repository.login(request_model)

                    mock_session.query.assert_called_once_with(User)
                    mock_query.filter_by.assert_called_once_with(email=email)
                    mock_filter.first.assert_called_once()
                    assert result is not None
                    assert result.user_id == test_uuid
                    assert result.username == username

    def test_login_user_not_found(
        self,
        user_repository: UserRepository,
    ):
        """Test login with non-existent user"""
        email = "nonexistent@example.com"
        password = "password123"

        request_model = UserLoginRequestModel(email=email, password=password)

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_query = MagicMock()
            mock_filter = MagicMock()

            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.query.return_value = mock_query
            mock_query.filter_by.return_value = mock_filter
            mock_filter.first.return_value = None

            result = user_repository.login(request_model)

            mock_session.query.assert_called_once_with(User)
            mock_query.filter_by.assert_called_once_with(email=email)
            mock_filter.first.assert_called_once()
            assert result is None

    def test_login_wrong_password(
        self,
        user_repository: UserRepository,
    ):
        """Test login with incorrect password"""
        email = "test@example.com"
        password = "wrong_password"
        test_uuid = str(uuid.uuid4())
        username = "testuser"
        hashed_password = "hashed_password"

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.username = username
        mock_user.password = hashed_password

        request_model = UserLoginRequestModel(email=email, password=password)

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_query = MagicMock()
            mock_filter = MagicMock()

            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.query.return_value = mock_query
            mock_query.filter_by.return_value = mock_filter
            mock_filter.first.return_value = mock_user

            with patch(
                "app.repositories.user_repository.check_password_hash",
                return_value=False,
            ):
                result = user_repository.login(request_model)

                mock_session.query.assert_called_once_with(User)
                mock_query.filter_by.assert_called_once_with(email=email)
                mock_filter.first.assert_called_once()
                assert result is None

    def test_login_exception(
        self,
        user_repository: UserRepository,
    ):
        """Test exception during login"""
        email = "test@example.com"
        password = "password123"

        request_model = UserLoginRequestModel(email=email, password=password)

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value.__enter__.return_value = mock_session
            mock_session.query.side_effect = SQLAlchemyError("Test exception")

            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_logger:
                result = user_repository.login(request_model)

                mock_session.query.assert_called_once_with(User)
                mock_error_logger.assert_called_once()
                assert result is None

    def test_change_profile_picture_success(
        self,
        user_repository: UserRepository,
    ):
        """Test successful change of profile picture"""
        test_uuid = str(uuid.uuid4())
        old_profile_picture = ProfilePicture.DEFAULT.value
        new_profile_picture = ProfilePicture.PICTURE_5.value

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.profile_picture = old_profile_picture

        request_model = UserChangeProfilePictureRequestModel(
            user_id=test_uuid, profile_picture=new_profile_picture
        )

        with patch.object(user_repository, "user", return_value=mock_user):
            with patch.object(ProfilePicture, "is_valid_picture", return_value=True):
                with patch("app.repositories.repository.Session") as mock_session_class:
                    mock_session = MagicMock()
                    mock_session_class.return_value.__enter__.return_value = (
                        mock_session
                    )

                    result = user_repository.change_profile_picture(request_model)

                    user_repository.user.assert_called_once_with(test_uuid)
                    ProfilePicture.is_valid_picture.assert_called_once_with(
                        new_profile_picture
                    )
                    assert mock_user.profile_picture == new_profile_picture
                    mock_session.add.assert_called_once_with(mock_user)
                    mock_session.commit.assert_called_once()
                    assert result is True

    def test_change_profile_picture_user_not_found(
        self,
        user_repository: UserRepository,
    ):
        """Test change profile picture if user is not found"""
        test_uuid = str(uuid.uuid4())
        new_profile_picture = ProfilePicture.PICTURE_3.value

        request_model = UserChangeProfilePictureRequestModel(
            user_id=test_uuid, profile_picture=new_profile_picture
        )

        with patch.object(user_repository, "user", return_value=None):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session

                result = user_repository.change_profile_picture(request_model)

                user_repository.user.assert_called_once_with(test_uuid)
                mock_session.add.assert_not_called()
                mock_session.commit.assert_not_called()
                assert result is False

    def test_change_profile_picture_invalid_picture(
        self,
        user_repository: UserRepository,
    ):
        """Test change profile picture with invalid picture value"""
        test_uuid = str(uuid.uuid4())
        old_profile_picture = ProfilePicture.DEFAULT.value
        invalid_profile_picture = "invalid.webp"

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.profile_picture = old_profile_picture

        request_model = UserChangeProfilePictureRequestModel(
            user_id=test_uuid, profile_picture=invalid_profile_picture
        )

        with patch.object(user_repository, "user", return_value=mock_user):
            with patch.object(ProfilePicture, "is_valid_picture", return_value=False):
                with patch("app.repositories.repository.Session") as mock_session_class:
                    mock_session = MagicMock()
                    mock_session_class.return_value.__enter__.return_value = (
                        mock_session
                    )

                    result = user_repository.change_profile_picture(request_model)

                    user_repository.user.assert_called_once_with(test_uuid)
                    ProfilePicture.is_valid_picture.assert_called_once_with(
                        invalid_profile_picture
                    )
                    assert mock_user.profile_picture == old_profile_picture
                    mock_session.add.assert_not_called()
                    mock_session.commit.assert_not_called()
                    assert result is False

    def test_change_profile_picture_exception(
        self,
        user_repository: UserRepository,
    ):
        """Test exception during profile picture change"""
        test_uuid = str(uuid.uuid4())
        old_profile_picture = ProfilePicture.DEFAULT.value
        new_profile_picture = ProfilePicture.PICTURE_7.value

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.profile_picture = old_profile_picture

        request_model = UserChangeProfilePictureRequestModel(
            user_id=test_uuid, profile_picture=new_profile_picture
        )

        with patch.object(user_repository, "user", return_value=mock_user):
            with patch.object(ProfilePicture, "is_valid_picture", return_value=True):
                with patch("app.repositories.repository.Session") as mock_session_class:
                    mock_session = MagicMock()
                    mock_session_class.return_value.__enter__.return_value = (
                        mock_session
                    )
                    mock_session.commit.side_effect = SQLAlchemyError("Test exception")

                    with patch(
                        "app.repositories.repository.__default_error_message__"
                    ) as mock_error_logger:
                        result = user_repository.change_profile_picture(request_model)

                        user_repository.user.assert_called_once_with(test_uuid)
                        ProfilePicture.is_valid_picture.assert_called_once_with(
                            new_profile_picture
                        )
                        mock_session.add.assert_called_once_with(mock_user)
                        mock_error_logger.assert_called_once()
                        assert result is False

    def test_change_profile_picture_invalid_picture_value(
        self,
        user_repository: UserRepository,
    ):
        """Test change profile picture with a specific invalid picture value (10.webp)"""
        test_uuid = str(uuid.uuid4())
        old_profile_picture = ProfilePicture.DEFAULT.value
        invalid_profile_picture = "10.webp"

        mock_user = MagicMock()
        mock_user.user_id = test_uuid
        mock_user.profile_picture = old_profile_picture

        request_model = UserChangeProfilePictureRequestModel(
            user_id=test_uuid, profile_picture=invalid_profile_picture
        )

        with patch.object(user_repository, "user", return_value=mock_user):
            result = user_repository.change_profile_picture(request_model)
            user_repository.user.assert_called_once_with(test_uuid)
            assert mock_user.profile_picture == old_profile_picture
            assert result is False
