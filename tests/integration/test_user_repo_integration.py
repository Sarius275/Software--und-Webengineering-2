import pytest
from flask_bcrypt import check_password_hash

from app import UserRequestModel
from app.models import User
from app.models.user.requests import UserCreateRequestModel
from tests.integration.BaseDatabaseIntegration import BaseDatabaseIntegration


@pytest.mark.integration
class TestUserRepoIntegration(BaseDatabaseIntegration):
    username = "test_integration_user"
    email = "test@exmaple.com"
    password = "RainerWinkler1234"

    @pytest.fixture(scope="class")
    def created_user_id(self, db_session, user_repository):
        create_request = UserCreateRequestModel(
            username=self.username, email=self.email, password=self.password
        )
        response_model = user_repository.create_user(request_model=create_request)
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
        request_model = UserRequestModel(user_id=created_user_id)
        response_model = user_repository.user_with_request_model(
            request_model=request_model
        )

        assert response_model is not None
        assert response_model.user_id == created_user_id
        assert response_model.username == self.username
