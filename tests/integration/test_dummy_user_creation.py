import pytest
import uuid
from sqlalchemy.orm import sessionmaker
from flask_bcrypt import check_password_hash

from app.models import User, Base
from app.models.user.requests import UserCreateRequestModel
from app.repositories import db_connector, user_repo


@pytest.fixture(scope="function", autouse=True)
def manage_database_state():
    """
    Ensures a clean database state for each test function.
    It connects, creates tables before each test, and drops them afterwards.
    The `autouse=True` makes this fixture apply to all tests in the module.

    Why: Isolates tests by providing a fresh schema, preventing side effects
         and ensuring test repeatability. This complements the initial table
         creation done in the GitLab CI `before_script`.
    """
    connector = db_connector()

    if not connector.engine:
        connector.connect()

    connector.create_tables()

    yield

    # Teardown: Drop all tables to clean up
    Base.metadata.drop_all(connector.engine)


@pytest.mark.integration
def test_create_and_verify_user_persisted():
    """
    Tests user creation and verifies its persistence in the database.

    Why: To ensure the user_repo.create_user method correctly saves a user
         to the database and that the data isn't just returned locally
         without being committed. This is a fundamental integration check.
    """
    test_user_repo = user_repo()
    connector = db_connector()

    username = "test_integration_user"
    email = "test_integration@example.com"
    password = "aVerySecurePassword123!"

    create_request = UserCreateRequestModel(
        username=username, email=email, password=password
    )

    response_model = test_user_repo.create_user(request_model=create_request)

    assert response_model is not None
    assert response_model.username == username
    try:
        uuid.UUID(response_model.user_id, version=4)
    except ValueError:
        pytest.fail(
            f"response_model.user_id '{response_model.user_id}' is not a valid UUID string."
        )

    SessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=connector.engine
    )
    session = SessionLocal()
    try:
        persisted_user = (
            session.query(User).filter_by(user_id=response_model.user_id).first()
        )

        assert persisted_user is not None, (
            "User was not found in the database after creation."
        )
        assert persisted_user.username == username
        assert persisted_user.email == email
        assert str(persisted_user.user_id) == response_model.user_id
        assert check_password_hash(persisted_user.password, password), (
            "Stored password hash does not match the provided password."
        )

        user_by_email = session.query(User).filter_by(email=email).first()
        assert user_by_email is not None
        assert str(user_by_email.user_id) == response_model.user_id

    finally:
        session.close()
