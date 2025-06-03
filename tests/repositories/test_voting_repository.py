# import uuid
# from unittest.mock import MagicMock, patch
# from sqlalchemy.exc import SQLAlchemyError
#
# from app.models.voting.requests import (
#    VotingCreateRequestModel,
#    VotingDeleteRequestModel,
# )
# from app.models.voting.responses import VotingResponseModel
# from app.models.voting.voting import Voting
# from app.repositories.database_connector import DatabaseConnector
# from app.repositories.voting_repository import VotingRepository
#
# import pytest
#
#
# class TestVotingRepository:
#    @pytest.fixture
#    def mock_db(self) -> MagicMock:
#        """Mock the database connector"""
#        mock_db = MagicMock(spec=DatabaseConnector)
#        mock_db.engine = MagicMock()
#        return mock_db
#
#    @pytest.fixture
#    def voting_repository(self, mock_db: MagicMock) -> VotingRepository:
#        """
#        Mock the voting repository
#
#        Args:
#            mock_db: MagicMock
#        Returns:
#            VotingRepository
#        """
#        return VotingRepository(mock_db)
#
#    @pytest.fixture
#    def voting_create_request(self) -> VotingCreateRequestModel:
#        """Returns a voting create request model"""
#        return VotingCreateRequestModel(
#            voting_id=uuid.uuid4(), start_date="2023-01-01", end_date="2023-12-31"
#        )
#
#    def test_create_voting_success(
#        self,
#        voting_repository: VotingRepository,
#        voting_create_request: VotingCreateRequestModel,
#    ):
#        """Test if a voting can be successfully created"""
#        mock_voting = MagicMock()
#        test_voting_id = str(uuid.uuid4())
#        mock_voting.voting_id = test_voting_id
#        mock_voting.group_id = str(uuid.uuid4())
#
#        with patch("app.repositories.repository.Session") as mock_session_class:
#            mock_session = MagicMock()
#            mock_session_class.return_value.__enter__.return_value = mock_session
#
#            with patch(
#                "app.repositories.voting_repository.Voting"
#            ) as mock_voting_class:
#                mock_voting_class.return_value = mock_voting
#
#                result = voting_repository.create_voting(voting_create_request)
#
#                mock_voting_class.assert_called_once()
#                mock_session.add.assert_called_once_with(mock_voting)
#                mock_session.commit.assert_called_once()
#
#                assert isinstance(result, VotingResponseModel)
#                assert result.voting_id == test_voting_id
#
#    def test_create_voting_exception(
#        self,
#        voting_repository: VotingRepository,
#        voting_create_request: VotingCreateRequestModel,
#    ):
#        """Test if an exception in the create voting function is handled"""
#        mock_voting = MagicMock()
#
#        with patch("app.repositories.voting_repository.Voting") as mock_voting_class:
#            mock_voting_class.return_value = mock_voting
#
#            with patch("app.repositories.repository.Session") as mock_session_class:
#                mock_session = MagicMock()
#                mock_session_class.return_value.__enter__.return_value = mock_session
#                mock_session.commit.side_effect = SQLAlchemyError("Test exception")
#
#                with patch(
#                    "app.repositories.repository.__default_error_message__"
#                ) as mock_error_logger:
#                    result = voting_repository.create_voting(voting_create_request)
#
#                    mock_session.add.assert_called_once_with(mock_voting)
#                    mock_error_logger.assert_called_once()
#                    assert result is None
#
#    def test_voting_success(self, voting_repository: VotingRepository):
#        """Test if a voting can be successfully retrieved"""
#        test_voting_id = str(uuid.uuid4())
#        mock_voting = MagicMock()
#        mock_voting.voting_id = test_voting_id
#
#        with patch("app.repositories.repository.Session") as mock_session_class:
#            mock_session = MagicMock()
#            mock_session_class.return_value.__enter__.return_value = mock_session
#            mock_session.get.return_value = mock_voting
#
#            result = voting_repository.voting(test_voting_id)
#
#            mock_session.get.assert_called_once_with(Voting, test_voting_id)
#            assert result == mock_voting
#
#    def test_voting_not_found(self, voting_repository: VotingRepository):
#        """Test if a voting is not found"""
#        test_voting_id = str(uuid.uuid4())
#
#        with patch("app.repositories.repository.Session") as mock_session_class:
#            mock_session = MagicMock()
#            mock_session_class.return_value.__enter__.return_value = mock_session
#            mock_session.get.return_value = None
#
#            result = voting_repository.voting(test_voting_id)
#
#            mock_session.get.assert_called_once_with(Voting, test_voting_id)
#            assert result is None
#
#    def test_delete_voting_success(
#        self,
#        voting_repository: VotingRepository,
#    ):
#        """Test successful deletion of a voting"""
#        test_voting_id = str(uuid.uuid4())
#        delete_request = VotingDeleteRequestModel(voting_id=test_voting_id)
#
#        mock_voting = MagicMock()
#        mock_voting.voting_id = test_voting_id
#
#        with patch.object(voting_repository, "voting", return_value=mock_voting):
#            with patch("app.repositories.repository.Session") as mock_session_class:
#                mock_session = MagicMock()
#                mock_session_class.return_value.__enter__.return_value = mock_session
#
#                result = voting_repository.delete_voting(delete_request)
#
#                voting_repository.voting.assert_called_once_with(test_voting_id)
#                mock_session.delete.assert_called_once_with(mock_voting)
#                mock_session.commit.assert_called_once()
#                assert result is True
#
#    def test_delete_voting_not_found(
#        self,
#        voting_repository: VotingRepository,
#    ):
#        """Test deletion of a voting that is not found"""
#        test_voting_id = str(uuid.uuid4())
#        delete_request = VotingDeleteRequestModel(voting_id=test_voting_id)
#
#        with patch.object(voting_repository, "voting", return_value=None):
#            with patch("app.repositories.repository.Session") as mock_session_class:
#                mock_session = MagicMock()
#                mock_session_class.return_value.__enter__.return_value = mock_session
#
#                result = voting_repository.delete_voting(delete_request)
#
#                voting_repository.voting.assert_called_once_with(test_voting_id)
#                mock_session.delete.assert_not_called()
#                mock_session.commit.assert_not_called()
#                assert result is False
#
#    def test_delete_voting_exception(
#        self,
#        voting_repository: VotingRepository,
#    ):
#        """Test exception during voting deletion"""
#        test_voting_id = str(uuid.uuid4())
#        delete_request = VotingDeleteRequestModel(voting_id=test_voting_id)
#
#        mock_voting = MagicMock()
#        mock_voting.voting_id = test_voting_id
#
#        with patch.object(voting_repository, "voting", return_value=mock_voting):
#            with patch("app.repositories.repository.Session") as mock_session_class:
#                mock_session = MagicMock()
#                mock_session_class.return_value.__enter__.return_value = mock_session
#                mock_session.commit.side_effect = SQLAlchemyError("Test exception")
#
#                with patch(
#                    "app.repositories.repository.__default_error_message__"
#                ) as mock_error_logger:
#                    result = voting_repository.delete_voting(delete_request)
#
#                    voting_repository.voting.assert_called_once_with(test_voting_id)
#                    mock_session.delete.assert_called_once_with(mock_voting)
#                    mock_error_logger.assert_called_once()
#                    assert result is False
#
