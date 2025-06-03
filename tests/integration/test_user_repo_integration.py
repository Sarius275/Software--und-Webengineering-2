import pytest
from flask_bcrypt import check_password_hash

from app import UserRequestModel
from app.models import User
from app.models.user.requests import (
    UserCreateRequestModel,
    UserDeleteRequestModel,
    UserChangePasswordRequestModel,
)
from tests.integration.BaseDatabaseIntegration import BaseDatabaseIntegration


@pytest.mark.integration
class TestUserRepoIntegration(BaseDatabaseIntegration):
    username = "test_integration_user"
    email = "test@exmaple.com"
    password = "RainerWinkler1234"

    @pytest.fixture(scope="class")
    def created_user_id(self, db_session, user_repository):
        request_model = UserCreateRequestModel(
            username=self.username, email=self.email, password=self.password
        )
        response_model = user_repository.create_user(request_model=request_model)
        db_session.commit()
        return response_model.user_id

    def test_create_and_verify_user(self, db_session, user_repository, created_user_id):
        persisted_user = (
            db_session.query(User).filter_by(user_id=created_user_id).first()
        )

        assert persisted_user is not None
        assert persisted_user.username == self.username
        assert persisted_user.email == self.email
        assert check_password_hash(persisted_user.password, self.password)

    def test_get_user_by_request_model(self, user_repository, created_user_id):
        assert created_user_id is not None

        request_model = UserRequestModel(user_id=created_user_id)
        response_model = user_repository.user_with_request_model(
            request_model=request_model
        )

        assert response_model is not None
        assert response_model.user_id == created_user_id
        assert response_model.username == self.username

    def test_delete_user(self, user_repository, db_session):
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

    def test_change_password(self, user_repository, db_session, created_user_id):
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

        print(persisted_user.password)
        assert check_password_hash(persisted_user.password, new_password)
