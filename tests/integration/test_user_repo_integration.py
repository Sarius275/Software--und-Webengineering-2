import pytest
from flask_bcrypt import check_password_hash

from app.models import User
from app.models.user.requests import UserCreateRequestModel
from tests.integration.BaseDatabaseIntegration import BaseDatabaseIntegration

username = "test_integration_user"
email = "test@exmaple.com"
password = "RainerWinkler1234"


@pytest.mark.integration
class TestUserRepoIntegration(BaseDatabaseIntegration):
    def test_create_and_verify_user(self, db_session, user_repository):
        create_request = UserCreateRequestModel(
            username=username, email=email, password=password
        )
        response_model = user_repository.create_user(request_model=create_request)

        persisted_user = (
            db_session.query(User).filter_by(user_id=response_model.user_id).first()
        )

        assert persisted_user is not None
        assert persisted_user.username == username
        assert persisted_user.email == email
        assert check_password_hash(persisted_user.password, password)
