import datetime
import uuid
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.models import Voting
from app.models.voting.requests import (
    VotingCreateRequestModel,
    VotingDeleteRequestModel,
)
from app.models.voting.responses import VotingResponseModel
from app.repositories import (
    DatabaseConnector,
    VotingRepository,
    GroupRepository,
    MovieRepository,
    UserRepository,
)


class TestVotingRepository:
    @pytest.fixture
    def mock_db(self) -> MagicMock:
        """Mock the database connector"""
        mock_db = MagicMock(spec=DatabaseConnector)
        mock_db.engine = MagicMock()
        return mock_db

    @pytest.fixture
    def mock_user_repo(self, mock_db: MagicMock) -> UserRepository:
        return UserRepository(mock_db)

    @pytest.fixture
    def mock_movie_api(self) -> MagicMock:
        return MagicMock()

    @pytest.fixture
    def mock_movie_repo(
        self, mock_db: MagicMock, mock_movie_api: MagicMock
    ) -> MovieRepository:
        return MovieRepository(mock_db, mock_movie_api)

    @pytest.fixture
    def mock_group_repository(
        self, mock_db: MagicMock, mock_user_repo: MagicMock, mock_movie_api: MagicMock
    ) -> GroupRepository:
        return GroupRepository(mock_db, mock_user_repo, mock_movie_api)

    @pytest.fixture
    def voting_repository(
        self, mock_db: MagicMock, mock_group_repository, mock_movie_repo
    ) -> VotingRepository:
        return VotingRepository(mock_db, mock_group_repository, mock_movie_repo)

    @pytest.fixture
    def voting_create_request(self) -> VotingCreateRequestModel:
        """Returns a voting create request model"""
        return VotingCreateRequestModel(
            group_id=uuid.uuid4(),
            start_date=datetime.date.today(),
            end_date=datetime.date.today() + datetime.timedelta(days=7),
        )

    def test_create_voting_success(
        self,
        voting_repository: VotingRepository,
        voting_create_request: VotingCreateRequestModel,
    ):
        """Test if a voting can be successfully created"""
        mock_voting = MagicMock()
        test_voting_id = str(uuid.uuid4())
        mock_voting.voting_id = test_voting_id
        mock_voting.group_id = str(uuid.uuid4())
        mock_voting.start_date = voting_create_request.start_date
        mock_voting.end_date = voting_create_request.end_date

        mock_group = MagicMock()

        with patch.object(
            voting_repository.group_repository, "_group", return_value=mock_group
        ):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session

                with patch(
                    "app.repositories.voting_repository.Voting"
                ) as mock_voting_class:
                    mock_voting_class.return_value = mock_voting
                    result = voting_repository.create_voting(voting_create_request)
                    mock_voting_class.assert_called_once()
                    mock_session.add.assert_called_once_with(mock_voting)
                    mock_session.commit.assert_called_once()
                    assert isinstance(result, VotingResponseModel)
                    assert result.voting_id == test_voting_id

    def test_create_voting_exception(
        self,
        voting_repository: VotingRepository,
        voting_create_request: VotingCreateRequestModel,
    ):
        """Test if an exception in the create voting function is handled"""
        mock_voting = MagicMock()
        with patch("app.repositories.voting_repository.Voting") as mock_voting_class:
            mock_voting_class.return_value = mock_voting
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session
                mock_session.commit.side_effect = SQLAlchemyError("Test exception")
                with patch(
                    "app.repositories.repository.__default_error_message__"
                ) as mock_error_logger:
                    result = voting_repository.create_voting(voting_create_request)
                    mock_session.add.assert_called_once_with(mock_voting)
                    mock_error_logger.assert_called_once()
                    assert result is None

    def test_voting_success(self, voting_repository: VotingRepository):
        """Test if a voting can be successfully retrieved"""
        test_voting_id = str(uuid.uuid4())
        mock_voting = MagicMock()
        mock_voting.voting_id = test_voting_id

        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value.__enter__.return_value = mock_session

            # Setup query chain mocks
            mock_query = MagicMock()
            mock_options = MagicMock()
            mock_filter = MagicMock()

            mock_session.query.return_value = mock_query
            mock_query.options.return_value = mock_options
            mock_options.filter.return_value = mock_filter
            mock_filter.first.return_value = mock_voting

            result = voting_repository._voting(test_voting_id)

            mock_session.query.assert_called_once_with(Voting)
            mock_query.options.assert_called_once()
            mock_options.filter.assert_called_once()
            mock_filter.first.assert_called_once()

            assert result == mock_voting

    def test_voting_not_found(self, voting_repository: VotingRepository):
        """Test if a voting is not found"""
        test_voting_id = str(uuid.uuid4())
        with patch("app.repositories.repository.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value.__enter__.return_value = mock_session

            mock_query = MagicMock()
            mock_options = MagicMock()
            mock_filter = MagicMock()

            mock_session.query.return_value = mock_query
            mock_query.options.return_value = mock_options
            mock_options.filter.return_value = mock_filter
            mock_filter.first.return_value = None

            result = voting_repository._voting(test_voting_id)

            mock_session.query.assert_called_once_with(Voting)
            mock_query.options.assert_called_once()
            mock_options.filter.assert_called_once()
            mock_filter.first.assert_called_once()

            assert result is None

    def test_delete_voting_success(
        self,
        voting_repository: VotingRepository,
    ):
        """Test successful deletion of a voting"""
        test_voting_id = str(uuid.uuid4())
        delete_request = VotingDeleteRequestModel(voting_id=test_voting_id)
        mock_voting = MagicMock()
        mock_voting.voting_id = test_voting_id
        with patch.object(voting_repository, "_voting", return_value=mock_voting):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session
                result = voting_repository.delete_voting(delete_request)
                voting_repository._voting.assert_called_once_with(
                    voting_id=test_voting_id
                )
                mock_session.delete.assert_called_once_with(mock_voting)
                mock_session.commit.assert_called_once()
                assert result is True

    def test_delete_voting_not_found(
        self,
        voting_repository: VotingRepository,
    ):
        """Test deletion of a voting that is not found"""
        test_voting_id = str(uuid.uuid4())
        delete_request = VotingDeleteRequestModel(voting_id=test_voting_id)
        with patch.object(voting_repository, "_voting", return_value=None):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session
                result = voting_repository.delete_voting(delete_request)
                voting_repository._voting.assert_called_once_with(
                    voting_id=test_voting_id
                )
                mock_session.delete.assert_not_called()
                mock_session.commit.assert_not_called()
                assert result is False

    def test_delete_voting_exception(
        self,
        voting_repository: VotingRepository,
    ):
        """Test exception during voting deletion"""
        test_voting_id = str(uuid.uuid4())
        delete_request = VotingDeleteRequestModel(voting_id=test_voting_id)
        mock_voting = MagicMock()
        mock_voting.voting_id = test_voting_id
        with patch.object(voting_repository, "_voting", return_value=mock_voting):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session
                mock_session.commit.side_effect = SQLAlchemyError("Test exception")
                with patch(
                    "app.repositories.repository.__default_error_message__"
                ) as mock_error_logger:
                    result = voting_repository.delete_voting(delete_request)
                    voting_repository._voting.assert_called_once_with(
                        voting_id=test_voting_id
                    )
                    mock_session.delete.assert_called_once_with(mock_voting)
                    mock_error_logger.assert_called_once()
                    assert result is False


#
