import pytest
from flask_bcrypt import check_password_hash

from app import UserRequestModel
from app.models import User
from app.models.user.requests import (
    UserCreateRequestModel,
    UserDeleteRequestModel,
    UserChangePasswordRequestModel,
    UserChangeUsernameRequestModel,
    UserLoginRequestModel,
    UserChangeProfilePictureRequestModel,
)
from app.utils.enums import ProfilePicture
from tests.integration.base_database_integration import BaseDatabaseIntegration


@pytest.mark.integration
class TestUserRepoIntegration(BaseDatabaseIntegration):
    username = "test_integration_user"
    email = "test@exmaple.com"
    password = "RainerWinkler1234"

    @pytest.fixture(scope="class")
    def created_user_id(self, db_session, user_repository):
        """Create a test user as a class to get the UUID permanently"""
        request_model = UserCreateRequestModel(
            username=self.username, email=self.email, password=self.password
        )
        response_model = user_repository.create_user(request_model=request_model)
        db_session.commit()
        return response_model.user_id

    def test_create_and_verify_user(self, db_session, user_repository, created_user_id):
        """Test whether the user has been created correctly"""

        persisted_user = (
            db_session.query(User).filter_by(user_id=created_user_id).first()
        )

        assert persisted_user is not None
        assert persisted_user.username == self.username
        assert persisted_user.email == self.email
        assert check_password_hash(persisted_user.password, self.password)

    def test_get_user_by_request_model(self, user_repository, created_user_id):
        """Test whether the user is returned as expected based on the request model"""
        assert created_user_id is not None

        request_model = UserRequestModel(user_id=created_user_id)
        response_model = user_repository.user_with_request_model(
            request_model=request_model
        )

        assert response_model is not None
        assert response_model.user_id == created_user_id
        assert response_model.username == self.username

    def test_delete_user(self, user_repository, db_session):
        """Test whether the user can be deleted"""
        request_model = UserCreateRequestModel(
            username="delete_test", email="delete@example.com", password="delete123"
        )
        response_model = user_repository.create_user(request_model=request_model)
        db_session.commit()

        persisted_user = (
            db_session.query(User).filter_by(user_id=response_model.user_id).first()
        )
        print(persisted_user)

        assert persisted_user is not None

        delete_request_model = UserDeleteRequestModel(
            user_id=response_model.user_id, email="delete@example.com"
        )
        user_repository.delete_user(request_model=delete_request_model)
        db_session.commit()

        persisted_user = (
            db_session.query(User).filter_by(user_id=response_model.user_id).first()
        )
        assert persisted_user is None

    def test_user_login(self, user_repository, created_user_id):
        """Test whether the user can log in"""
        assert created_user_id is not None

        request_model = UserLoginRequestModel(email=self.email, password=self.password)
        response_model = user_repository.login(request_model=request_model)

        assert response_model is not False
        assert response_model.user_id == created_user_id

    def test_change_password(self, user_repository, db_session, created_user_id):
        """Test whether the user can change his password"""
        assert created_user_id is not None

        new_password = "new_password"
        request_model = UserChangePasswordRequestModel(
            user_id=created_user_id,
            new_password=new_password,
            old_password=self.password,
        )
        response_model = user_repository.change_password(request_model=request_model)
        db_session.commit()

        assert response_model is not False

        persisted_user = (
            db_session.query(User).filter_by(user_id=created_user_id).first()
        )

        assert check_password_hash(persisted_user.password, new_password)

    def test_change_username(self, user_repository, db_session, created_user_id):
        """Test whether the user can change their username"""
        assert created_user_id is not None

        new_username = "new_username"
        request_model = UserChangeUsernameRequestModel(
            user_id=created_user_id, new_username=new_username
        )
        response_model = user_repository.change_username(request_model=request_model)
        db_session.commit()

        assert response_model is not False

        persisted_user = (
            db_session.query(User).filter_by(user_id=created_user_id).first()
        )

        assert persisted_user.username == new_username

    def test_change_profile_picture(self, user_repository, db_session, created_user_id):
        """Test whether the user can change their profile picture"""
        assert created_user_id is not None

        new_profile_picture = ProfilePicture.PICTURE_2

        request_model = UserChangeProfilePictureRequestModel(
            user_id=created_user_id, profile_picture=new_profile_picture.value
        )
        response_model = user_repository.change_profile_picture(
            request_model=request_model
        )
        db_session.commit()

        assert response_model is not False

        persisted_user = (
            db_session.query(User).filter_by(user_id=created_user_id).first()
        )

        assert persisted_user.profile_picture == new_profile_picture.value
