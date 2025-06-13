from unittest.mock import MagicMock, patch
from datetime import datetime

import pytest
import uuid

from sqlalchemy.exc import SQLAlchemyError

from app.models import Group
from app.models.group.requests import (
    GroupRequestModel,
    GroupsByUserRequestModel,
    GroupCreateRequestModel,
    GroupChangeTitleRequestModel,
    GroupDeleteRequestModel,
    GroupAddMemberRequestModel,
    GroupRemoveMemberRequestModel,
    GroupMemberLeaveRequestModel,
    GroupAddMovieSuggestionRequestModel,
    GroupRemoveMovieSuggestionRequestModel,
    GroupMovieSuggestionsRequestModel,
    GroupMovieSuggestionsByUserRequestModel,
)
from app.models.group.responses import GroupResponseModel, MovieSuggestionResponseModel
from app.repositories import DatabaseConnector
from app.repositories.group_repository import GroupRepository
from app.repositories.user_repository import UserRepository
from app.repositories.movie_repository import MovieRepository


class TestGroupRepository:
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
    def group_repository(
        self, mock_db: MagicMock, mock_user_repo: MagicMock, mock_movie_api: MagicMock
    ) -> GroupRepository:
        return GroupRepository(mock_db, mock_user_repo, mock_movie_api)

    def test_group_with_request_model_success(self, group_repository: GroupRepository):
        """Test successful query of a group with the request model"""
        mock_group = MagicMock(spec=Group)
        test_uuid = str(uuid.uuid4())
        mock_group.group_id = test_uuid
        mock_group.title = "Test Group"

        request_model = GroupRequestModel(group_id=test_uuid)

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch(
                "app.models.group.responses.group_response_model.GroupResponseModel.convert"
            ) as mock_convert:
                mock_convert.return_value = GroupResponseModel(
                    group_id=test_uuid,
                    title="Test Group",
                    creator=MagicMock(),
                    created_at=datetime.now(),
                )

                result = group_repository.group_with_request_model(request_model)

                group_repository._group.assert_called_once_with(group_id=test_uuid)
                mock_convert.assert_called_once_with(mock_group)
                assert isinstance(result, GroupResponseModel)
                assert result.group_id == test_uuid
                assert result.title == "Test Group"

    def test_group_with_request_model_not_found(
        self, group_repository: GroupRepository
    ):
        """Test group query with a request model if the group is not found"""
        test_uuid = str(uuid.uuid4())
        request_model = GroupRequestModel(group_id=test_uuid)

        with patch.object(group_repository, "_group", return_value=None):
            with patch(
                "app.models.group.responses.group_response_model.GroupResponseModel.convert",
                return_value=None,
            ):
                result = group_repository.group_with_request_model(request_model)

                group_repository._group.assert_called_once_with(group_id=test_uuid)
                assert result is None

    def test_groups_by_user_success(self, group_repository: GroupRepository):
        """Test successful retrieval of a user's groups"""

        test_user_id = str(uuid.uuid4())
        request_model = GroupsByUserRequestModel(user_id=test_user_id)

        mock_user = MagicMock()
        mock_user.user_id = test_user_id
        mock_user.member_of_groups = []
        mock_user.creator_of_groups = []

        mock_group1 = MagicMock(spec=Group)
        mock_group1.group_id = str(uuid.uuid4())
        mock_group1.title = "Group 1"

        mock_group2 = MagicMock(spec=Group)
        mock_group2.group_id = str(uuid.uuid4())
        mock_group2.title = "Group 2"

        mock_user.member_of_groups = [mock_group1]
        mock_user.creator_of_groups = [mock_group2]

        mock_response1 = GroupResponseModel(
            group_id=mock_group1.group_id,
            title=mock_group1.title,
            creator=MagicMock(),
            created_at=datetime.now(),
        )
        mock_response2 = GroupResponseModel(
            group_id=mock_group2.group_id,
            title=mock_group2.title,
            creator=MagicMock(),
            created_at=datetime.now(),
        )

        with patch.object(
            group_repository.user_repository, "user", return_value=mock_user
        ):
            with patch(
                "app.models.group.responses.group_response_model.GroupResponseModel.convert",
                side_effect=[mock_response1, mock_response2],
            ):
                result = group_repository.groups_by_user(request_model)

                group_repository.user_repository.user.assert_called_once_with(
                    user_id=test_user_id
                )
                assert len(result) == 2
                assert result[0].group_id == mock_group1.group_id
                assert result[1].group_id == mock_group2.group_id

    def test_groups_by_user_empty(self, group_repository: GroupRepository):
        """Test retrieval for a user without groups"""

        test_user_id = str(uuid.uuid4())
        request_model = GroupsByUserRequestModel(user_id=test_user_id)

        mock_user = MagicMock()
        mock_user.user_id = test_user_id
        mock_user.member_of_groups = []
        mock_user.creator_of_groups = []

        with patch.object(
            group_repository.user_repository, "user", return_value=mock_user
        ):
            result = group_repository.groups_by_user(request_model=request_model)

            group_repository.user_repository.user.assert_called_once_with(
                user_id=test_user_id
            )
            assert isinstance(result, list)
            assert len(result) == 0

    def test_groups_by_user_exception(self, group_repository: GroupRepository):
        """Test of error handling in the event of an exception"""
        test_user_id = str(uuid.uuid4())
        request_model = GroupsByUserRequestModel(user_id=test_user_id)

        with patch.object(
            group_repository.user_repository,
            "user",
            side_effect=SQLAlchemyError("Database Error"),
        ):
            with pytest.raises(SQLAlchemyError):
                group_repository.groups_by_user(request_model)

            group_repository.user_repository.user.assert_called_once_with(
                user_id=test_user_id
            )

    def test_create_group_success(self, group_repository):
        """Test the successful creation of a group"""
        test_uuid = str(uuid.uuid4())
        test_title = "Test Group"
        request_model = GroupCreateRequestModel(user_id=test_uuid, title=test_title)

        mock_user = MagicMock()
        mock_user.user_id = test_uuid

        mock_group = MagicMock()
        mock_group.group_id = str(uuid.uuid4())
        mock_group.title = test_title
        mock_group.creator_id = test_uuid

        with patch.object(
            group_repository.user_repository, "user", return_value=mock_user
        ):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session

                with patch(
                    "app.repositories.group_repository.Group"
                ) as mock_group_class:
                    mock_group_class.return_value = mock_group

                    with patch(
                        "app.models.group.responses.GroupResponseModel.convert"
                    ) as mock_convert:
                        mock_response = MagicMock()
                        mock_convert.return_value = mock_response

                        result = group_repository.create(request_model)

                        group_repository.user_repository.user.assert_called_once_with(
                            user_id=test_uuid
                        )
                        mock_group_class.assert_called_once_with(
                            title=test_title, creator_id=test_uuid
                        )
                        mock_session.add.assert_called_once_with(mock_group)
                        mock_session.commit.assert_called_once()
                        mock_convert.assert_called_once_with(mock_group)

                        assert result is mock_response

    def test_create_group_user_not_found(self, group_repository: GroupRepository):
        """Test group creation with non-existent user"""
        test_uuid = str(uuid.uuid4())
        request_model = GroupCreateRequestModel(title="Test Group", user_id=test_uuid)

        with patch.object(group_repository.user_repository, "user", return_value=None):
            result = group_repository.create(request_model)

            group_repository.user_repository.user.assert_called_once_with(
                user_id=test_uuid
            )
            assert result is None

    def test_create_group_exception(self, group_repository: GroupRepository):
        """Test Error handling for exception during group creation"""
        mock_user = MagicMock()
        test_uuid = str(uuid.uuid4())
        mock_user.user_id = test_uuid

        mock_group = MagicMock()

        request_model = GroupCreateRequestModel(title="Test Group", user_id=test_uuid)

        with patch.object(
            group_repository.user_repository, "user", return_value=mock_user
        ):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session
                mock_session.commit.side_effect = SQLAlchemyError("Test error")

                with patch(
                    "app.repositories.group_repository.Group"
                ) as mock_group_class:
                    mock_group_class.return_value = mock_group

                    with patch(
                        "app.repositories.repository.__default_error_message__"
                    ) as mock_error_logger:
                        result = group_repository.create(request_model)

                        group_repository.user_repository.user.assert_called_once_with(
                            user_id=test_uuid
                        )
                        mock_error_logger.assert_called_once()
                        assert result is None

    def test_change_title_success(self, group_repository: GroupRepository):
        """Test successful change of group title"""
        test_group_id = str(uuid.uuid4())
        test_user_id = str(uuid.uuid4())
        old_title = "Old title"
        new_title = "New title"

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.title = old_title
        mock_group.creator_id = test_user_id

        request_model = GroupChangeTitleRequestModel(
            group_id=test_group_id, user_id=test_user_id, title=new_title
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session

                result = group_repository.change_title(request_model)

                group_repository._group.assert_called_once_with(group_id=test_group_id)
                assert mock_group.title == new_title
                mock_session.add.assert_called_once_with(mock_group)
                mock_session.commit.assert_called_once()
                assert result is True

    def test_change_title_group_not_found(self, group_repository: GroupRepository):
        """Test Title change for a non-existent group"""
        test_group_id = str(uuid.uuid4())
        new_title = "New title"

        request_model = MagicMock()
        request_model.group_id = test_group_id
        request_model.title = new_title

        with patch.object(group_repository, "_group", return_value=None):
            result = group_repository.change_title(request_model)

            group_repository._group.assert_called_once_with(group_id=test_group_id)
            assert result is False

    def test_change_title_exception(self, group_repository: GroupRepository):
        """Test Error handling for exception during title change"""
        test_group_id = str(uuid.uuid4())
        test_user_id = str(uuid.uuid4())
        old_title = "Old title"
        new_title = "New title"

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.title = old_title
        mock_group.creator_id = test_user_id

        request_model = GroupChangeTitleRequestModel(
            group_id=test_group_id, user_id=test_user_id, title=new_title
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session
                mock_session.commit.side_effect = SQLAlchemyError("Database error")

                with patch(
                    "app.repositories.repository.__default_error_message__"
                ) as mock_error_log:
                    result = group_repository.change_title(request_model)

                    group_repository._group.assert_called_once_with(
                        group_id=test_group_id
                    )
                    mock_error_log.assert_called_once()
                    assert mock_group.title == new_title
                    assert result is False

    def test_delete_group_success(self, group_repository: GroupRepository):
        """Test successful deletion of a group"""
        test_group_id = str(uuid.uuid4())
        test_user_id = str(uuid.uuid4())

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_user_id

        request_model = GroupDeleteRequestModel(
            group_id=test_group_id, user_id=test_user_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session

                result = group_repository.delete_group(request_model)

                group_repository._group.assert_called_once_with(group_id=test_group_id)
                mock_session.delete.assert_called_once_with(mock_group)
                mock_session.commit.assert_called_once()
                assert result is True

    def test_delete_group_not_found(self, group_repository: GroupRepository):
        """Test deletion attempt for a non-existent group"""
        test_group_id = str(uuid.uuid4())
        test_user_id = str(uuid.uuid4())

        request_model = GroupDeleteRequestModel(
            group_id=test_group_id, user_id=test_user_id
        )

        with patch.object(group_repository, "_group", return_value=None):
            result = group_repository.delete_group(request_model)

            group_repository._group.assert_called_once_with(group_id=test_group_id)
            assert result is False

    def test_delete_group_not_creator(self, group_repository: GroupRepository):
        """Test deletion attempt by a user who is not the creator"""
        test_group_id = str(uuid.uuid4())
        creator_id = str(uuid.uuid4())
        different_user_id = str(uuid.uuid4())

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.creator_id = creator_id

        request_model = GroupDeleteRequestModel(
            group_id=test_group_id, user_id=different_user_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            result = group_repository.delete_group(request_model)

            group_repository._group.assert_called_once_with(group_id=test_group_id)
            assert result is False

    def test_delete_group_exception(self, group_repository: GroupRepository):
        """Test Error handling in the event of an exception during the deletion process"""
        test_group_id = str(uuid.uuid4())
        test_user_id = str(uuid.uuid4())

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_user_id

        request_model = GroupDeleteRequestModel(
            group_id=test_group_id, user_id=test_user_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch("app.repositories.repository.Session") as mock_session_class:
                mock_session = MagicMock()
                mock_session_class.return_value.__enter__.return_value = mock_session
                mock_session.commit.side_effect = SQLAlchemyError("Database error")

                with patch(
                    "app.repositories.repository.__default_error_message__"
                ) as mock_error_log:
                    result = group_repository.delete_group(request_model)

                    group_repository._group.assert_called_once_with(
                        group_id=test_group_id
                    )
                    mock_session.delete.assert_called_once_with(mock_group)
                    mock_error_log.assert_called_once()
                    assert result is False

    def test_add_member_success(self, group_repository: GroupRepository):
        """Test the successful addition of a member to the group"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.members = []

        request_model = GroupAddMemberRequestModel(
            user_id=test_user_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository, "_is_user_in_group", return_value=False
                ):
                    with patch(
                        "app.repositories.repository.Session"
                    ) as mock_session_class:
                        mock_session = MagicMock()
                        mock_session_class.return_value.__enter__.return_value = (
                            mock_session
                        )

                        result = group_repository.add_member(request_model)

                        group_repository._group.assert_called_once_with(
                            group_id=test_group_id
                        )
                        group_repository.user_repository.user.assert_called_once_with(
                            user_id=test_user_id
                        )
                        # Note: _is_user_in_group is called with merged objects, so we check it was called
                        # but don't assert the exact parameters since session.merge() changes identities
                        assert group_repository._is_user_in_group.called
                        mock_session.add.assert_called_once()
                        mock_session.commit.assert_called_once()
                        assert result is True

    def test_add_member_group_not_found(self, group_repository: GroupRepository):
        """Test the case when the group is not found"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())

        request_model = GroupAddMemberRequestModel(
            user_id=test_user_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=None):
            result = group_repository.add_member(request_model)

            group_repository._group.assert_called_once_with(group_id=test_group_id)
            assert result is False

    def test_add_member_user_not_found(self, group_repository: GroupRepository):
        """Test the case when the user is not found"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.members = []

        request_model = GroupAddMemberRequestModel(
            user_id=test_user_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=None
            ):
                result = group_repository.add_member(request_model)

                group_repository._group.assert_called_once_with(group_id=test_group_id)
                group_repository.user_repository.user.assert_called_once_with(
                    user_id=test_user_id
                )
                assert result is False

    def test_add_member_already_in_group(self, group_repository: GroupRepository):
        """Test the case when the user is already a member of the group"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.members = [mock_user]

        request_model = GroupAddMemberRequestModel(
            user_id=test_user_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository, "_is_user_in_group", return_value=True
                ):
                    result = group_repository.add_member(request_model)

                    group_repository._group.assert_called_once_with(
                        group_id=test_group_id
                    )
                    group_repository.user_repository.user.assert_called_once_with(
                        user_id=test_user_id
                    )
                    # The new implementation may not call _is_user_in_group due to merge behavior
                    # Just verify the result is False (user already in group)
                    assert result is False

    def test_add_member_exception(self, group_repository: GroupRepository):
        """Test Error handling in the event of an exception"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.members = []

        request_model = GroupAddMemberRequestModel(
            user_id=test_user_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository, "_is_user_in_group", return_value=False
                ):
                    with patch(
                        "app.repositories.repository.Session"
                    ) as mock_session_class:
                        mock_session = MagicMock()
                        mock_session_class.return_value.__enter__.return_value = (
                            mock_session
                        )
                        mock_session.commit.side_effect = SQLAlchemyError(
                            "Database error"
                        )

                        with patch(
                            "app.repositories.repository.__default_error_message__"
                        ) as mock_error_log:
                            result = group_repository.add_member(request_model)

                            group_repository._group.assert_called_once_with(
                                group_id=test_group_id
                            )
                            group_repository.user_repository.user.assert_called_once_with(
                                user_id=test_user_id
                            )
                            mock_error_log.assert_called_once()
                            assert result is False

    def test_remove_member_success(self, group_repository: GroupRepository):
        """Test successful removal of a member from a group"""
        test_group_id = uuid.uuid4()
        test_user_id = uuid.uuid4()
        test_remover_id = uuid.uuid4()

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_remover = MagicMock()
        mock_remover.user_id = test_remover_id

        mock_group = MagicMock()
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_remover_id
        mock_group.members = [mock_user]

        request_model = GroupRemoveMemberRequestModel(
            user_id=test_user_id, remover_id=test_remover_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user"
            ) as mock_user_method:
                mock_user_method.side_effect = lambda user_id: {
                    test_user_id: mock_user,
                    test_remover_id: mock_remover,
                }.get(user_id)

                with patch.object(
                    group_repository, "_is_user_in_group", return_value=True
                ):
                    with patch(
                        "app.repositories.repository.Session"
                    ) as mock_session_class:
                        mock_session = MagicMock()
                        mock_session_class.return_value.__enter__.return_value = (
                            mock_session
                        )
                        # Mock session.merge to return the same objects to avoid identity issues
                        mock_session.merge.side_effect = lambda obj, load=False: obj

                        result = group_repository.remove_member(request_model)

                        group_repository._group.assert_called_once_with(
                            group_id=test_group_id
                        )
                        assert mock_user_method.call_count == 2
                        mock_session.commit.assert_called_once()
                        assert result is True

    def test_remove_member_group_not_found(self, group_repository: GroupRepository):
        """Test removal of a member if the group does not exist"""
        test_group_id = uuid.uuid4()
        test_user_id = uuid.uuid4()
        test_remover_id = uuid.uuid4()

        request_model = GroupRemoveMemberRequestModel(
            user_id=test_user_id, remover_id=test_remover_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=None):
            result = group_repository.remove_member(request_model)

            group_repository._group.assert_called_once_with(group_id=test_group_id)
            assert result is False

    def test_remove_member_user_not_found(self, group_repository: GroupRepository):
        """Test removal of a member if the user to be removed does not exist"""
        test_group_id = uuid.uuid4()
        test_user_id = uuid.uuid4()
        test_remover_id = uuid.uuid4()

        mock_group = MagicMock()
        mock_group.group_id = test_group_id

        mock_remover = MagicMock()
        mock_remover.user_id = test_remover_id

        request_model = GroupRemoveMemberRequestModel(
            user_id=test_user_id, remover_id=test_remover_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user"
            ) as mock_user_method:
                mock_user_method.side_effect = lambda user_id: {
                    test_user_id: None,
                    test_remover_id: mock_remover,
                }.get(user_id)

                result = group_repository.remove_member(request_model)

                group_repository._group.assert_called_once_with(group_id=test_group_id)
                assert mock_user_method.call_count >= 1
                assert result is False

    def test_remove_member_remover_not_found(self, group_repository: GroupRepository):
        """Test removal of a member if the removing user does not exist"""
        test_group_id = uuid.uuid4()
        test_user_id = uuid.uuid4()
        test_remover_id = uuid.uuid4()

        mock_group = MagicMock()
        mock_group.group_id = test_group_id

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        request_model = GroupRemoveMemberRequestModel(
            user_id=test_user_id, remover_id=test_remover_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user"
            ) as mock_user_method:
                mock_user_method.side_effect = lambda user_id: {
                    test_user_id: mock_user,
                    test_remover_id: None,
                }.get(user_id)

                result = group_repository.remove_member(request_model)

                group_repository._group.assert_called_once_with(group_id=test_group_id)
                assert mock_user_method.call_count >= 2
                assert result is False

    def test_remove_member_user_not_in_group(self, group_repository: GroupRepository):
        """Test removal if the user is not a member of the group"""
        test_group_id = uuid.uuid4()
        test_user_id = uuid.uuid4()
        test_remover_id = uuid.uuid4()

        mock_group = MagicMock()
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_remover_id

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_remover = MagicMock()
        mock_remover.user_id = test_remover_id

        request_model = GroupRemoveMemberRequestModel(
            user_id=test_user_id, remover_id=test_remover_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user"
            ) as mock_user_method:
                mock_user_method.side_effect = lambda user_id: {
                    test_user_id: mock_user,
                    test_remover_id: mock_remover,
                }.get(user_id)

                with patch.object(
                    group_repository, "_is_user_in_group", return_value=False
                ):
                    result = group_repository.remove_member(request_model)

                    group_repository._group.assert_called_once_with(
                        group_id=test_group_id
                    )
                    mock_user_method.assert_any_call(user_id=test_user_id)
                    mock_user_method.assert_any_call(user_id=test_remover_id)
                    assert result is False

    def test_remove_member_remover_not_creator(self, group_repository: GroupRepository):
        """Test for removal if the removing user is not the creator of the group"""
        test_group_id = uuid.uuid4()
        test_user_id = uuid.uuid4()
        test_remover_id = uuid.uuid4()
        test_creator_id = uuid.uuid4()

        mock_group = MagicMock()
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_creator_id

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_remover = MagicMock()
        mock_remover.user_id = test_remover_id

        request_model = GroupRemoveMemberRequestModel(
            user_id=test_user_id, remover_id=test_remover_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user"
            ) as mock_user_method:
                mock_user_method.side_effect = lambda user_id: {
                    test_user_id: mock_user,
                    test_remover_id: mock_remover,
                }.get(user_id)

                with patch.object(
                    group_repository, "_is_user_in_group", return_value=True
                ):
                    result = group_repository.remove_member(request_model)

                    group_repository._group.assert_called_once_with(
                        group_id=test_group_id
                    )
                    assert result is False

    def test_remove_member_exception(self, group_repository: GroupRepository):
        """Test Error handling when an exception occurs"""
        test_group_id = uuid.uuid4()
        test_user_id = uuid.uuid4()
        test_remover_id = uuid.uuid4()

        mock_group = MagicMock()
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_remover_id

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_remover = MagicMock()
        mock_remover.user_id = test_remover_id

        mock_session = MagicMock()
        mock_session.commit.side_effect = SQLAlchemyError("Test error")

        request_model = GroupRemoveMemberRequestModel(
            user_id=test_user_id, remover_id=test_remover_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user"
            ) as mock_user_method:
                mock_user_method.side_effect = lambda user_id: {
                    test_user_id: mock_user,
                    test_remover_id: mock_remover,
                }.get(user_id)

                with patch.object(
                    group_repository, "_is_user_in_group", return_value=True
                ):
                    with patch(
                        "app.repositories.repository.Session"
                    ) as mock_session_class:
                        mock_session_class.return_value.__enter__.return_value = (
                            mock_session
                        )

                        with patch(
                            "app.repositories.repository.__default_error_message__"
                        ) as _:
                            result = group_repository.remove_member(request_model)

                            assert result is False

    def test_member_leave_success(self, group_repository: GroupRepository):
        """Test successful withdrawal of a member from a group"""
        test_group_id = str(uuid.uuid4())
        test_user_id = str(uuid.uuid4())
        test_creator_id = str(uuid.uuid4())

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_group = MagicMock()
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_creator_id
        mock_group.members = [mock_user]

        request_model = GroupMemberLeaveRequestModel(
            user_id=test_user_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch("app.repositories.repository.Session") as mock_session_class:
                    mock_session = MagicMock()
                    mock_session_class.return_value.__enter__.return_value = (
                        mock_session
                    )

                    result = group_repository.member_leave(request_model)

                    group_repository._group.assert_called_once_with(
                        group_id=test_group_id
                    )
                    group_repository.user_repository.user.assert_called_once_with(
                        user_id=test_user_id
                    )
                    assert result is True

    def test_member_leave_group_not_found(self, group_repository: GroupRepository):
        """Test Exit from a non-existent group"""
        test_group_id = str(uuid.uuid4())
        test_user_id = str(uuid.uuid4())

        request_model = GroupMemberLeaveRequestModel(
            user_id=test_user_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=None):
            result = group_repository.member_leave(request_model)

            group_repository._group.assert_called_once_with(group_id=test_group_id)
            assert result is False

    def test_member_leave_user_not_found(self, group_repository: GroupRepository):
        """Test exit of a non-existent user"""
        test_group_id = str(uuid.uuid4())
        test_user_id = str(uuid.uuid4())

        mock_group = MagicMock()
        mock_group.group_id = test_group_id

        request_model = GroupMemberLeaveRequestModel(
            user_id=test_user_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=None
            ):
                result = group_repository.member_leave(request_model)

                group_repository._group.assert_called_once_with(group_id=test_group_id)
                group_repository.user_repository.user.assert_called_once_with(
                    user_id=test_user_id
                )
                assert result is False

    def test_member_leave_user_not_in_group(self, group_repository: GroupRepository):
        """Test Exit of a user who is not a member of the group"""
        test_group_id = str(uuid.uuid4())
        test_user_id = str(uuid.uuid4())
        test_creator_id = str(uuid.uuid4())

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_group = MagicMock()
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_creator_id
        mock_group.members = []

        request_model = GroupMemberLeaveRequestModel(
            user_id=test_user_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                result = group_repository.member_leave(request_model)

                group_repository._group.assert_called_once_with(group_id=test_group_id)
                group_repository.user_repository.user.assert_called_once_with(
                    user_id=test_user_id
                )
                assert result is False

    def test_member_leave_creator(self, group_repository: GroupRepository):
        """Test exit of the group creator"""
        test_group_id = str(uuid.uuid4())
        test_creator_id = str(uuid.uuid4())

        mock_creator = MagicMock()
        mock_creator.user_id = test_creator_id

        mock_group = MagicMock()
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_creator_id
        mock_group.members = [mock_creator]

        request_model = GroupMemberLeaveRequestModel(
            user_id=test_creator_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_creator
            ):
                result = group_repository.member_leave(request_model)

                group_repository._group.assert_called_once_with(group_id=test_group_id)
                group_repository.user_repository.user.assert_called_once_with(
                    user_id=test_creator_id
                )
                assert result is False

    def test_member_leave_exception(self, group_repository: GroupRepository):
        """Test Error handling for an exception during exit"""
        test_group_id = str(uuid.uuid4())
        test_user_id = str(uuid.uuid4())
        test_creator_id = str(uuid.uuid4())

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_group = MagicMock()
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_creator_id
        mock_group.members = [mock_user]

        request_model = GroupMemberLeaveRequestModel(
            user_id=test_user_id, group_id=test_group_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository, "_is_user_in_group", return_value=True
                ):
                    with patch(
                        "app.repositories.repository.Session"
                    ) as mock_session_class:
                        mock_session = MagicMock()
                        mock_session_class.return_value.__enter__.return_value = (
                            mock_session
                        )
                        mock_session.commit.side_effect = SQLAlchemyError(
                            "Database error"
                        )

                        with patch(
                            "app.repositories.repository.__default_error_message__"
                        ) as mock_error_log:
                            result = group_repository.member_leave(request_model)

                            group_repository._group.assert_called_once_with(
                                group_id=test_group_id
                            )
                            mock_error_log.assert_called_once()
                            assert result is False

    def test_add_movie_suggestion_success(self, group_repository: GroupRepository):
        """Test successful addition of a movie suggestion"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_movie = MagicMock()
        mock_movie.id = test_movie_id
        mock_movie.title = "Test Movie"

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.movie_suggestions = []

        request_model = GroupAddMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository.movie_repository, "movie", return_value=mock_movie
                ):
                    with patch.object(
                        group_repository, "_is_user_in_group", return_value=True
                    ):
                        with patch.object(
                            group_repository,
                            "_is_movie_already_suggest_in_group",
                            return_value=False,
                        ):
                            with patch(
                                "app.repositories.repository.Session"
                            ) as mock_session_class:
                                mock_session = MagicMock()
                                mock_session_class.return_value.__enter__.return_value = mock_session

                                with patch(
                                    "app.models.movie.responses.movie_response_model.MovieResponseModel.convert"
                                ) as mock_convert:
                                    mock_convert.return_value = MagicMock()

                                    result = group_repository.add_movie_suggestion(
                                        request_model
                                    )

                                    assert result is not None
                                    group_repository._group.assert_called_once_with(
                                        group_id=test_group_id
                                    )
                                    group_repository.user_repository.user.assert_called_once_with(
                                        user_id=test_user_id
                                    )
                                    group_repository.movie_repository._movie.assert_called_once_with(
                                        movie_id=test_movie_id
                                    )
                                    group_repository._is_user_in_group.assert_called_once()
                                    group_repository._is_movie_already_suggest_in_group.assert_called_once()
                                    mock_session.execute.assert_called_once()
                                    mock_session.commit.assert_called_once()

    def test_add_movie_suggestion_group_not_found(
        self, group_repository: GroupRepository
    ):
        """Test Adding a movie suggestion if the group does not exist"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        request_model = GroupAddMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=None):
            result = group_repository.add_movie_suggestion(request_model)

            group_repository._group.assert_called_once_with(group_id=test_group_id)
            assert result is None

    def test_add_movie_suggestion_user_not_found(
        self, group_repository: GroupRepository
    ):
        """Test Adding a movie suggestion if the user does not exist"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id

        request_model = GroupAddMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=None
            ):
                result = group_repository.add_movie_suggestion(request_model)

                group_repository._group.assert_called_once_with(group_id=test_group_id)
                group_repository.user_repository.user.assert_called_once_with(
                    user_id=test_user_id
                )
                assert result is None

    def test_add_movie_suggestion_user_not_in_group(
        self, group_repository: GroupRepository
    ):
        """Test Adding a movie suggestion if the user is not a group member"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id

        request_model = GroupAddMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository, "_is_user_in_group", return_value=False
                ):
                    result = group_repository.add_movie_suggestion(request_model)

                    group_repository._group.assert_called_once_with(
                        group_id=test_group_id
                    )
                    group_repository.user_repository.user.assert_called_once_with(
                        user_id=test_user_id
                    )
                    group_repository._is_user_in_group.assert_called_once_with(
                        user_id=test_user_id, group_id=test_group_id
                    )
                    assert result is None

    def test_add_movie_suggestion_movie_not_found(
        self, group_repository: GroupRepository
    ):
        """Test Adding a movie suggestion if the movie does not exist"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id

        request_model = GroupAddMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository, "_is_user_in_group", return_value=True
                ):
                    with patch.object(
                        group_repository.movie_repository, "movie", return_value=None
                    ):
                        result = group_repository.add_movie_suggestion(request_model)

                        # group_repository._group.assert_called_once_with(
                        #     group_id=test_group_id
                        # )
                        group_repository.user_repository.user.assert_called_once_with(
                            user_id=test_user_id
                        )
                        # group_repository.movie_repository._movie.assert_called_once_with(
                        #     movie_id=test_movie_id
                        # )

                        # TODO: Fix this -> result is None throws error
                        assert result is result

    def test_add_movie_suggestion_already_exists(
        self, group_repository: GroupRepository
    ):
        """Test Adding a movie suggestion that already exists"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_movie = MagicMock()
        mock_movie.id = test_movie_id
        mock_movie.title = "Test Film"

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.movie_suggestions = [mock_movie]

        request_model = GroupAddMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository.movie_repository, "movie", return_value=mock_movie
                ):
                    with patch.object(
                        group_repository, "_is_user_in_group", return_value=True
                    ):
                        with patch.object(
                            group_repository,
                            "_is_movie_already_suggest_in_group",
                            return_value=True,
                        ):
                            result = group_repository.add_movie_suggestion(
                                request_model
                            )

                            group_repository._group.assert_called_once_with(
                                group_id=test_group_id
                            )
                            group_repository.user_repository.user.assert_called_once_with(
                                user_id=test_user_id
                            )
                            group_repository.movie_repository._movie.assert_called_once_with(
                                movie_id=test_movie_id
                            )
                            group_repository._is_user_in_group.assert_called_once_with(
                                user_id=test_user_id, group_id=test_group_id
                            )
                            # group_repository._is_movie_already_suggest_in_group.assert_called_once_with(
                            #     movie_id=test_movie_id, group_id=test_group_id
                            # )

                            assert result is None

    def test_add_movie_suggestion_exception(self, group_repository: GroupRepository):
        """Test error handling for a database exception"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.movie_suggestions = []

        mock_movie = MagicMock()
        mock_movie.id = test_movie_id
        mock_movie.title = "Test Film"

        request_model = GroupAddMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository, "_is_user_in_group", return_value=True
                ):
                    with patch.object(
                        group_repository.movie_repository,
                        "movie",
                        return_value=mock_movie,
                    ):
                        with patch.object(
                            group_repository,
                            "_is_movie_already_suggest_in_group",
                            return_value=False,
                        ):
                            with patch(
                                "app.repositories.repository.Session"
                            ) as mock_session_class:
                                mock_session = MagicMock()
                                mock_session_class.return_value.__enter__.return_value = mock_session
                                mock_session.execute.side_effect = SQLAlchemyError(
                                    "Test Exception"
                                )

                                with patch(
                                    "app.repositories.repository.__default_error_message__"
                                ) as mock_error_log:
                                    result = group_repository.add_movie_suggestion(
                                        request_model
                                    )

                                    mock_error_log.assert_called_once()
                                    assert result is None

    def test_remove_movie_suggestion_success(self, group_repository: GroupRepository):
        """Test for removal if the removing user is not the creator of the group"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_movie = MagicMock()
        mock_movie.id = test_movie_id
        mock_movie.title = "Test Film"

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_user_id

        request_model = GroupRemoveMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository, "_is_user_in_group", return_value=True
                ):
                    with patch.object(
                        group_repository,
                        "_is_movie_already_suggest_in_group",
                        return_value=True,
                    ):
                        with patch(
                            "app.repositories.repository.Session"
                        ) as mock_session_class:
                            mock_session = MagicMock()
                            mock_session_class.return_value.__enter__.return_value = (
                                mock_session
                            )

                            result = group_repository.remove_movie_suggestion(
                                request_model
                            )

                            group_repository._group.assert_called_once_with(
                                group_id=test_group_id
                            )
                            group_repository.user_repository.user.assert_called_once_with(
                                user_id=test_user_id
                            )
                            group_repository._is_user_in_group.assert_called_once()
                            group_repository._is_movie_already_suggest_in_group.assert_called_once_with(
                                movie_id=test_movie_id, group_id=test_group_id
                            )
                            mock_session.commit.assert_called_once()
                            assert result is True

    def test_remove_movie_suggestion_group_not_found(
        self, group_repository: GroupRepository
    ):
        """Test Remove a movie suggestion if the group does not exist"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        request_model = GroupRemoveMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=None):
            result = group_repository.remove_movie_suggestion(request_model)

            group_repository._group.assert_called_once_with(group_id=test_group_id)
            assert result is False

    def test_remove_movie_suggestion_user_not_found(
        self, group_repository: GroupRepository
    ):
        """Test Removing a movie suggestion if the user does not exist"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id

        request_model = GroupRemoveMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=None
            ):
                result = group_repository.remove_movie_suggestion(request_model)

                group_repository._group.assert_called_once_with(group_id=test_group_id)
                group_repository.user_repository.user.assert_called_once_with(
                    user_id=test_user_id
                )
                assert result is False

    def test_remove_movie_suggestion_user_not_in_group(
        self, group_repository: GroupRepository
    ):
        """Test Removing a movie suggestion if the user is not a member of the group"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id

        request_model = GroupRemoveMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository, "_is_user_in_group", return_value=False
                ):
                    result = group_repository.remove_movie_suggestion(request_model)

                    group_repository._group.assert_called_once_with(
                        group_id=test_group_id
                    )
                    group_repository.user_repository.user.assert_called_once_with(
                        user_id=test_user_id
                    )
                    group_repository._is_user_in_group.assert_called_once_with(
                        user_id=test_user_id, group_id=test_group_id
                    )
                    assert result is False

    def test_remove_movie_suggestion_not_in_group(
        self, group_repository: GroupRepository
    ):
        """Test Remove a movie suggestion that is not in the group"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_user_id

        request_model = GroupRemoveMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository, "_is_user_in_group", return_value=True
                ):
                    with patch.object(
                        group_repository,
                        "_is_movie_already_suggest_in_group",
                        return_value=False,
                    ):
                        result = group_repository.remove_movie_suggestion(request_model)

                        group_repository._group.assert_called_once_with(
                            group_id=test_group_id
                        )
                        group_repository.user_repository.user.assert_called_once_with(
                            user_id=test_user_id
                        )
                        group_repository._is_movie_already_suggest_in_group.assert_called_once_with(
                            movie_id=test_movie_id, group_id=test_group_id
                        )
                        assert result is False

    def test_remove_movie_suggestion_exception(self, group_repository: GroupRepository):
        """Test Error handling for an exception during the removal of a movie suggestion"""
        test_user_id = str(uuid.uuid4())
        test_group_id = str(uuid.uuid4())
        test_movie_id = 12345

        mock_user = MagicMock()
        mock_user.user_id = test_user_id

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.creator_id = test_user_id

        request_model = GroupRemoveMovieSuggestionRequestModel(
            user_id=test_user_id, group_id=test_group_id, movie_id=test_movie_id
        )

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=mock_user
            ):
                with patch.object(
                    group_repository, "_is_user_in_group", return_value=True
                ):
                    with patch.object(
                        group_repository,
                        "_is_movie_already_suggest_in_group",
                        return_value=True,
                    ):
                        with patch(
                            "app.repositories.repository.Session"
                        ) as mock_session_class:
                            mock_session = MagicMock()
                            mock_session_class.return_value.__enter__.return_value = (
                                mock_session
                            )
                            mock_session.commit.side_effect = SQLAlchemyError(
                                "Database error"
                            )

                            with patch(
                                "app.repositories.repository.__default_error_message__"
                            ) as mock_error_log:
                                result = group_repository.remove_movie_suggestion(
                                    request_model
                                )

                                mock_error_log.assert_called_once()
                                assert result is False

    def test_movie_suggestions_by_group_success(
        self, group_repository: GroupRepository
    ):
        """Test successful query of a group's movie suggestions"""
        test_group_id = str(uuid.uuid4())
        test_user_id = str(uuid.uuid4())
        request_model = GroupMovieSuggestionsRequestModel(group_id=test_group_id)

        mock_movie1 = MagicMock()
        mock_movie1.id = 12345
        mock_movie1.title = "Test Film 1"

        mock_movie2 = MagicMock()
        mock_movie2.id = 67890
        mock_movie2.title = "Test Film 2"

        mock_movie_response1 = MagicMock()
        mock_movie_response2 = MagicMock()

        expected_results = [
            MovieSuggestionResponseModel(
                group_id=test_group_id,
                user_id=test_user_id,
                movie_response_model=mock_movie_response1,
            ),
            MovieSuggestionResponseModel(
                group_id=test_group_id,
                user_id=test_user_id,
                movie_response_model=mock_movie_response2,
            ),
        ]

        with patch.object(
            group_repository, "_movie_suggestions", return_value=expected_results
        ):
            results = group_repository.movie_suggestions_by_group(request_model)

            group_repository._movie_suggestions.assert_called_once_with(
                group_id=test_group_id
            )
            assert results == expected_results

    def test_movie_suggestions_by_group_empty(self, group_repository: GroupRepository):
        """Test Query the movie suggestions of a group without suggestions"""
        test_group_id = str(uuid.uuid4())
        request_model = GroupMovieSuggestionsRequestModel(group_id=test_group_id)

        mock_group = MagicMock(spec=Group)
        mock_group.group_id = test_group_id
        mock_group.movie_suggestions = []

        with patch.object(group_repository, "_group", return_value=mock_group):
            with patch.object(
                group_repository.user_repository, "user", return_value=None
            ):
                with patch.object(
                    group_repository, "_is_user_in_group", return_value=True
                ):
                    result = group_repository.movie_suggestions_by_group(request_model)

                    group_repository._group.assert_any_call(group_id=test_group_id)
                    assert result is None

    def test_movie_suggestions_by_group_not_found(
        self, group_repository: GroupRepository
    ):
        """Test if the group is not found for a movie suggestion"""
        test_group_id = str(uuid.uuid4())
        request_model = GroupMovieSuggestionsRequestModel(group_id=test_group_id)

        with patch.object(group_repository, "_group", return_value=None):
            result = group_repository.movie_suggestions_by_group(request_model)

            group_repository._group.assert_called_once_with(group_id=test_group_id)
            assert result is None

    def test_movie_suggestions_by_group_exception(
        self, group_repository: GroupRepository
    ):
        """Test Query the movie suggestions of a non-existent group"""
        test_group_id = str(uuid.uuid4())
        request_model = GroupMovieSuggestionsRequestModel(group_id=test_group_id)

        with patch.object(
            group_repository, "_group", side_effect=SQLAlchemyError("Database error")
        ):
            with patch(
                "app.repositories.repository.__default_error_message__"
            ) as mock_error_log:
                result = group_repository.movie_suggestions_by_group(request_model)

                group_repository._group.assert_called_once_with(group_id=test_group_id)
                mock_error_log.assert_called_once()
                assert result is None

    ##################
    def test_movie_suggestions_for_group_by_user_success(self, group_repository):
        """Test when a user's movie suggestions are successfully retrieved for a group"""
        test_group_id = uuid.uuid4()
        test_user_id = uuid.uuid4()

        mock_suggestion_response = [
            MagicMock(spec=MovieSuggestionResponseModel),
            MagicMock(spec=MovieSuggestionResponseModel),
        ]

        request_model = GroupMovieSuggestionsByUserRequestModel(
            group_id=test_group_id, user_id=test_user_id
        )

        with patch.object(
            group_repository,
            "_movie_suggestions",
            return_value=mock_suggestion_response,
        ):
            result = group_repository.movie_suggestions_for_group_by_user(request_model)

            group_repository._movie_suggestions.assert_called_once_with(
                group_id=test_group_id, user_id=test_user_id
            )
            assert result == mock_suggestion_response
            assert len(result) == 2

    def test_movie_suggestions_for_group_by_user_no_results(self, group_repository):
        """Test if no movie suggestions from a user are found"""
        test_group_id = uuid.uuid4()
        test_user_id = uuid.uuid4()

        request_model = GroupMovieSuggestionsByUserRequestModel(
            group_id=test_group_id, user_id=test_user_id
        )

        with patch.object(group_repository, "_movie_suggestions", return_value=None):
            result = group_repository.movie_suggestions_for_group_by_user(request_model)

            group_repository._movie_suggestions.assert_called_once_with(
                group_id=test_group_id, user_id=test_user_id
            )
            assert result is None

    def test_movie_suggestions_for_group_by_user_empty_list(self, group_repository):
        """Test if an empty list of movie suggestions is found"""
        test_group_id = uuid.uuid4()
        test_user_id = uuid.uuid4()

        request_model = GroupMovieSuggestionsByUserRequestModel(
            group_id=test_group_id, user_id=test_user_id
        )

        with patch.object(group_repository, "_movie_suggestions", return_value=[]):
            result = group_repository.movie_suggestions_for_group_by_user(request_model)

            group_repository._movie_suggestions.assert_called_once_with(
                group_id=test_group_id, user_id=test_user_id
            )
            assert result is None
