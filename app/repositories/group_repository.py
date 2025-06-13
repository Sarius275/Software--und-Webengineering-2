import datetime
import uuid

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError
from sqlalchemy.orm import Session, joinedload, selectinload

from app.config import settings
from app.models import Group
from app.models.group.group import group_movie_suggestions
from app.models.group.requests import (
    GroupCreateRequestModel,
    GroupChangeTitleRequestModel,
    GroupRequestModel,
    GroupsByUserRequestModel,
    GroupAddMemberRequestModel,
    GroupDeleteRequestModel,
    GroupRemoveMemberRequestModel,
    GroupMemberLeaveRequestModel,
    GroupAddMovieSuggestionRequestModel,
    GroupRemoveMovieSuggestionRequestModel,
    GroupMovieSuggestionsRequestModel,
    GroupMovieSuggestionsByUserRequestModel,
    GroupEnterWithInviteRequestModel,
    GroupCreateInviteTokenRequestModel,
)
from app.models.group.responses import GroupResponseModel, MovieSuggestionResponseModel
from app.models.movie.responses import MovieResponseModel
from app.repositories import Repository, DatabaseConnector
from app.repositories.user_repository import UserRepository
from app.repositories.movie_repository import MovieRepository

from loguru import logger


class GroupRepository(Repository):
    """Class to manage the groups in the database"""

    _instance = None

    def __new__(
        cls,
        database: DatabaseConnector,
        user_repository: UserRepository,
        movie_repository: MovieRepository,
    ):
        if cls._instance is None:
            cls._instance = super(GroupRepository, cls).__new__(cls)
            cls._instance.__init__(
                database=database,
                user_repository=user_repository,
                movie_repository=movie_repository,
            )
        return cls._instance

    def __init__(
        self,
        database: DatabaseConnector,
        user_repository: UserRepository,
        movie_repository: MovieRepository,
    ):
        super().__init__(database)
        self.database = database
        self.user_repository = user_repository
        self.movie_repository = movie_repository

    @Repository.with_session(
        error_message="An error has occurred while retrieving the group"
    )
    def _group(self, group_id: uuid, session: Session) -> Group | None:
        return (
            session.query(Group)
            .options(
                joinedload(Group.creator),
                selectinload(Group.members),
                selectinload(Group.movie_suggestions),
            )
            .filter(Group.group_id == str(group_id))
            .first()
        )

    def group_with_request_model(
        self, request_model: GroupRequestModel
    ) -> GroupResponseModel | None:
        """
        Get a specific group

        Args:
             request_model (GroupRequestModel): Request model to get the group
        Returns:
             GroupResponseModel: The requested group as model
        """
        return GroupResponseModel.convert(self._group(group_id=request_model.group_id))

    def groups_by_user(
        self, request_model: GroupsByUserRequestModel
    ) -> list[GroupResponseModel] | None:
        """
        Return a list of groups

        Args:
             request_model (GroupCreateRequestModel): Request model containing group data
        Returns:
             list[GroupResponseModel]: The groups of the users as a list
        """
        logger.info(f"Try to get all groups of the user {request_model.user_id}")
        user = self.user_repository.user(user_id=request_model.user_id)

        if not user:
            logger.warning(
                f"User with the id {request_model.user_id} could not be found"
            )
            return None

        member_groups = set(user.member_of_groups)
        created_groups = set(user.creator_of_groups)

        all_groups = list(member_groups.union(created_groups))

        logger.info(
            f"User found and groups loaded, the user {request_model.user_id} is in {len(all_groups)} groups"
        )
        return [GroupResponseModel.convert(group) for group in all_groups]

    @Repository.with_session(error_message="An error occurred when creating a group")
    def create(
        self, request_model: GroupCreateRequestModel, session: Session
    ) -> GroupResponseModel | None:
        """
        Create a new group

        Args:
             request_model (GroupCreateRequestModel): Request model containing group data
             session (Session): Database session injected by the decorator (not relevant)
        Returns:
             GroupResponseModel: The created group as GroupResponseModel
        """

        logger.info(f"Create new group with the title {request_model.title}")

        creator = self.user_repository.user(user_id=request_model.user_id)

        if creator:
            logger.info("User with the Creator ID found, group creation continues")
            group = Group(title=request_model.title, creator_id=request_model.user_id)

            session.add(group)
            session.commit()
            logger.info(f"Group {group.group_id} successfully created!")

            return GroupResponseModel.convert(group)

        logger.warning(
            f"User with id {request_model.user_id} not found, group creation failed"
        )
        return None

    @Repository.with_session(
        error_message="An error occurred when renaming the group",
        exception_return_value=False,
    )
    def change_title(
        self, request_model: GroupChangeTitleRequestModel, session: Session
    ) -> bool:
        """
        Change title of the group

        Args:
             request_model (GroupChangeTitleRequestModel): Request model to change the title of the group
             session (Session): Database session injected by the decorator (not relevant)
        Returns:
             bool:
        """
        logger.info(f"Try to update the title of the group {request_model.group_id}")
        group = self._group(group_id=request_model.group_id)

        if not group:
            logger.warning(f"The group {request_model.group_id} could not be found")
            return False

        if group.creator_id != request_model.user_id:
            logger.warning(
                f"The user {request_model.user_id} is not allowed to rename the group {group.group_id} because he did not create it"
            )
            return False

        group.title = request_model.title
        session.add(group)
        session.commit()

        logger.info(
            f"The title of the group {group.group_id} was successfully changed to {request_model.title}"
        )
        return True

    @Repository.with_session(
        error_message="An error occurred when deleting the group",
        exception_return_value=False,
    )
    def delete_group(
        self, request_model: GroupDeleteRequestModel, session: Session
    ) -> bool:
        """
        Delete group

        Args:
             request_model (GroupDeleteRequestModel): Request model to delete the group
             session (Session): Database session injected by the decorator (not relevant)
        Returns:
             bool:
        """
        logger.info(
            f"The user {request_model.user_id} try to delete the group {request_model.group_id}"
        )
        group = self._group(group_id=request_model.group_id)

        if not group:
            logger.warning(
                f"The group {request_model.group_id} could not be found when trying to delete it"
            )
            return False

        if group.creator_id != request_model.user_id:
            logger.warning(
                f"The user {request_model.user_id} may not delete the group {group.group_id}"
            )
            return False

        session.delete(group)
        session.commit()

        logger.info(
            f"The group {request_model.group_id} was successfully deleted by the user {request_model.user_id}"
        )
        return True

    @Repository.with_session(
        error_message="An error occurred when trying to add a user to a group",
        exception_return_value=False,
    )
    def add_member(
        self, request_model: GroupAddMemberRequestModel, session: Session
    ) -> bool:
        """
        Add member to a group

        Args:
             request_model (GroupAddMemberRequestModel): Request model to add a member
             session (Session): Database session injected by the decorator (not relevant)
        Returns:
             bool:
        """

        logger.info(
            f"The user {request_model.user_id} tries to enter the group {request_model.group_id}"
        )
        # Retrieve objects (may originate from separate sessions)
        group = self._group(group_id=request_model.group_id)
        user = self.user_repository.user(user_id=request_model.user_id)

        # Ensure both instances are associated with *this* transactional session to
        # avoid "another instance with key already present" errors when we later
        # append the user to the relationship (SQLAlchemy requires same-session
        # instances).
        if group is not None:
            group = session.merge(group, load=False)
        if user is not None:
            user = session.merge(user, load=False)

        if not group:
            logger.warning(
                f"An error occurred when trying to add the user {request_model.user_id} to the group {request_model.group_id} because the specified group does not exist"
            )
            return False

        if not user:
            logger.warning(
                f"The user {request_model.user_id} could not be added to the group {request_model.group_id} because it does not exist"
            )
            return False

        if self._is_user_in_group(user_id=user.user_id, group_id=group.group_id):
            logger.warning(
                f"The user {request_model.user_id} is already in the group {request_model.group_id}"
            )
            return False

        group.members.append(user)
        session.add(group)
        session.commit()

        logger.info(
            f"The user {request_model.user_id} has joined the group {request_model.group_id}"
        )
        return True

    @Repository.with_session(
        error_message="An error occurred when removing a user from the group",
        exception_return_value=False,
    )
    def remove_member(
        self, request_model: GroupRemoveMemberRequestModel, session: Session
    ) -> bool:
        """
        Remove member from a group

        Args:
             request_model (GroupRemoveMemberRequestModel): Request model to remove a member from a group
             session (Session): Database session injected by the decorator (not relevant)
        Returns:
             bool:
        """

        logger.info(
            f"The user {request_model.remover_id} tries to remove the user {request_model.user_id} from the group {request_model.group_id}"
        )

        group = self._group(group_id=request_model.group_id)
        user = self.user_repository.user(user_id=request_model.user_id)
        remover = self.user_repository.user(user_id=request_model.remover_id)

        # Align instances with current session to avoid identity conflicts when
        # calling `group.members.remove`.
        if group is not None:
            group = session.merge(group, load=False)
        if user is not None:
            user = session.merge(user, load=False)
        if remover is not None:
            remover = session.merge(remover, load=False)

        if not group:
            logger.warning(
                f"When removing the user {request_model.user_id} from the group {request_model.group_id}, the problem occurred that the group could not be found"
            )
            return False

        if not user:
            logger.warning(
                f"When removing the user {request_model.user_id} from the group {request_model.group_id}, the problem occurred that the specified user does not exist"
            )
            return False

        if not remover:
            logger.warning(
                f"When removing the user {request_model.user_id} from the group {request_model.group_id}, the problem occurred that the specified user who removed the user does not exist"
            )
            return False

        if not self._is_user_in_group(
            user_id=user.user_id, group_id=group.group_id, check_with_creator=False
        ):
            logger.warning(
                f"The user {request_model.user_id} is not a member of the group {request_model.group_id}, the removal failed"
            )
            return False

        if group.creator_id != remover.user_id:
            logger.warning(
                f"The user {request_model.group_id} trying to remove the other user {request_model.user_id} has no authorisation to do so, the removal has failed"
            )
            return False

        # Locate the actual member instance in the relationship list by
        # primary-key to ensure we remove the correct object even if Python
        # identity differs (can still happen in complex session scenarios).
        target_member = next(
            (m for m in group.members if m.user_id == user.user_id), None
        )
        if target_member is None:
            logger.warning(
                "Attempted to remove user %s from group %s, but no matching "
                "member instance was found in relationship list. Aborting leave.",
                user.user_id,
                group.group_id,
            )
            return False

        group.members.remove(target_member)
        session.add(group)
        session.commit()

        logger.info(
            f"The user {request_model.user_id} was successfully removed from the group {request_model.group_id}"
        )
        return True

    @Repository.with_session(
        error_message="An error occurred when trying to leave the group",
        exception_return_value=False,
    )
    def member_leave(
        self, request_model: GroupMemberLeaveRequestModel, session: Session
    ) -> bool:
        """
        User leave from a group

        Args:
             request_model (GroupMemberLeaveRequestModel): Request model for the user to leave a group
             session (Session): Database session injected by the decorator (not relevant)
        Returns:
             bool:
        """

        logger.info(
            f"The user {request_model.user_id} tries to leave the group {request_model.group_id}"
        )

        group = self._group(group_id=request_model.group_id)
        user = self.user_repository.user(user_id=request_model.user_id)

        if not group:
            logger.warning(
                f"The specified group {request_model.group_id} could not be found, leaving the group failed"
            )
            return False

        if not user:
            logger.warning(
                f"The specified user {request_model.user_id} could not be found, leaving the group failed"
            )
            return False

        if (
            not any(member.user_id == user.user_id for member in group.members)
            and user.user_id != group.creator_id
        ):
            logger.warning(
                f"The user {request_model.user_id} has no referencing to the group {request_model.group_id}, leaving the group failed"
            )
            return False

        if user.user_id == group.creator_id:
            session.add(group)
            session.delete(group)
            session.commit()

            logger.info(
                f"The creator {request_model.user_id} has successfully left the group {request_model.group_id}, so the group has been deleted"
            )
            return True

        # Locate the actual member instance in the relationship list by
        # primary-key to ensure we remove the correct object even if Python
        # identity differs (can still happen in complex session scenarios).
        target_member = next(
            (m for m in group.members if m.user_id == user.user_id), None
        )
        if target_member is None:
            logger.warning(
                "Attempted to remove user %s from group %s, but no matching "
                "member instance was found in relationship list.",
                user.user_id,
                group.group_id,
            )
            return False

        group.members.remove(target_member)
        session.add(group)
        session.commit()

        logger.info(
            f"The user {request_model.user_id} has successfully left the group {request_model.group_id}"
        )
        return True

    @Repository.with_session(
        error_message="An error occurred when proposing a movie for a group"
    )
    def add_movie_suggestion(
        self, request_model: GroupAddMovieSuggestionRequestModel, session: Session
    ) -> MovieSuggestionResponseModel | None:
        """
        Add movie suggestion to group

        Args:
             request_model (GroupAddMovieSuggestionRequestModel): Request model to add a movie suggestion to a group
             session (Session): Database session injected by the decorator (not relevant)
        Returns:
             MovieSuggestionResponseModel:
        """
        logger.info(
            f"The user {request_model.user_id} tries to add the movie {request_model.movie_id} to the suggestions in the group {request_model.group_id}"
        )

        user = self.user_repository.user(user_id=request_model.user_id)
        movie = self.movie_repository._movie(movie_id=request_model.movie_id)
        group = self._group(group_id=request_model.group_id)

        if not user:
            logger.warning(
                f"The specified user {request_model.user_id} could not be found, adding the movie suggestion failed"
            )
            return None

        if not movie:
            logger.warning(
                f"The specified film {request_model.movie_id} could not be found, adding the movie suggestion failed"
            )
            return None

        if not group:
            logger.warning(
                f"The specified group {request_model.group_id} could not be found, adding the movie suggestion failed"
            )
            return None

        if not self._is_user_in_group(user_id=user.user_id, group_id=group.group_id):
            logger.warning(
                f"The user {request_model.user_id} is not in the group {request_model.group_id}, the suggestion of the movie failed"
            )
            return None

        if self._is_movie_already_suggest_in_group(
            movie_id=movie.id, group_id=group.group_id
        ):
            logger.warning(
                f"The movie {request_model.movie_id} has already been suggested in the group {request_model.group_id}, the suggestion failed"
            )
            return None

        statement = group_movie_suggestions.insert().values(
            group_id=group.group_id, user_id=user.user_id, movie_id=movie.id
        )
        session.execute(statement)
        session.commit()

        logger.info(
            f"The user {request_model.user_id} has successfully added the movie {request_model.movie_id} to the suggestions of the group {request_model.group_id}"
        )

        return MovieSuggestionResponseModel(
            group_id=group.group_id,
            user_id=user.user_id,
            movie_response_model=MovieResponseModel.convert(movie),
        )

    @Repository.with_session(
        error_message="An error occurred when a user removed a film suggestion",
        exception_return_value=False,
    )
    def remove_movie_suggestion(
        self, request_model: GroupRemoveMovieSuggestionRequestModel, session: Session
    ) -> bool:
        """
        Remove movie suggestion from a group

        Args:
             request_model (GroupRemoveMovieSuggestionRequestModel): Request model to remove a movie suggestion from a group
             session (Session): Database session injected by the decorator (not relevant)
        Returns:
             bool:
        """
        logger.info(
            f"The user {request_model.user_id} tries to remove the movie {request_model.movie_id} from the group suggestions of the group {request_model.group_id}"
        )

        user = self.user_repository.user(user_id=request_model.user_id)
        group = self._group(group_id=request_model.group_id)
        movie = self.movie_repository._movie(movie_id=request_model.movie_id)

        if not user:
            logger.warning(
                f"The specified user {request_model.user_id} could not be found, removing the movie from the group's suggestions failed"
            )
            return False

        if not group:
            logger.warning(
                f"The specified group {request_model.group_id} could not be found, removing the movie from the group's suggestions failed"
            )
            return False

        if not movie:
            logger.warning(
                f"The specified movie {request_model.movie_id} could not be found, removing the movie from the group's suggestions has failed"
            )
            return False

        if not self._is_user_in_group(user_id=user.user_id, group_id=group.group_id):
            logger.warning(
                f"The user {request_model.user_id} is not in the group {request_model.group_id} the removal of the movie suggestion failed"
            )
            return False

        if not self._is_movie_already_suggest_in_group(
            movie_id=request_model.movie_id, group_id=request_model.group_id
        ):
            logger.warning(
                f"The movie {request_model.movie_id} was not suggested in the group {request_model.group_id}, the removal failed"
            )
            return False

        if not self._is_movie_suggested_by_user(
            movie_id=movie.id, group_id=group.group_id, user_id=user.user_id
        ):
            logger.warning(
                f"The user {request_model.user_id} has not suggested the movie {request_model.movie_id} in the group {request_model.group_id}, the removal failed"
            )
            return False

        statement = group_movie_suggestions.delete().where(
            (group_movie_suggestions.c.group_id == group.group_id)
            & (group_movie_suggestions.c.movie_id == movie.id)
        )
        session.execute(statement)
        session.commit()

        logger.info(
            f"The user {request_model.user_id} has successfully removed the movie {request_model.movie_id} from the group suggestions of the group {request_model.group_id}"
        )
        return True

    def movie_suggestions_by_group(
        self, request_model: GroupMovieSuggestionsRequestModel
    ) -> list[MovieSuggestionResponseModel] | None:
        """
        Get all movie suggestions from a group

        Args:
             request_model (GroupMovieSuggestionsRequestModel): Request model to get all movie suggestions from a group
        Returns:
             list[MovieSuggestionResponseModel]:
        """
        logger.info(
            f"An attempt is made to retrieve all movie suggestions from the group {request_model.group_id}"
        )

        result = self._movie_suggestions(group_id=request_model.group_id)

        if not result:
            return None

        logger.info(
            f"The retrieval of all movie suggestions of the group {request_model.group_id} was successful"
        )
        return result

    def movie_suggestions_for_group_by_user(
        self, request_model: GroupMovieSuggestionsByUserRequestModel
    ):
        """
        Get all movie suggestions from a group

        Args:
             request_model (GroupMovieSuggestionsRequestModel): Request model to get all movie suggestions from a group
        Returns:
             list[MovieSuggestionResponseModel]:
        """
        logger.info(
            f"An attempt is made to retrieve all movie suggestions from the group {request_model.group_id} that originate from the user {request_model.user_id}"
        )

        result = self._movie_suggestions(
            group_id=request_model.group_id, user_id=request_model.user_id
        )

        if not result:
            return None

        logger.info(
            f"The query of all movie suggestions of the group {request_model.group_id} originating from the user {request_model.user_id} was successful"
        )
        return result

    def create_invite_token(
        self, request_model: GroupCreateInviteTokenRequestModel
    ) -> str | None:
        """
        Create a jwt invite link token

        Args:
             request_model (GroupCreateInviteLinkRequestModel): Request model to request a invite token
        Returns:
             str: Returns the jwt token
        """
        logger.info(
            f"Try to create a JWT token for joining the group {request_model.group_id}."
        )

        if not self._group_exists(group_id=request_model.group_id):
            logger.warning(
                f"The creation of the JWT token to join the group {request_model.group_id} failed because the group {request_model.group_id} does not exist"
            )
            return None

        payload = {
            "group_id": request_model.group_id,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(days=7),
        }
        token = jwt.encode(payload=payload, key=settings.SECRET_KEY, algorithm="HS256")

        logger.info(
            f"JWT token for joining the group {request_model.group_id} successfully created."
        )
        return token

    def enter_with_invite_link(
        self, request_model: GroupEnterWithInviteRequestModel
    ) -> bool:
        """
        Allows a logged-in user to enter a group via a token link

        Args:
             request_model (GroupEnterWithInviteRequestModel): Request model to enter the group via the link
        Returns:
             bool: Returns if the user entered the group successfully
        """
        logger.info(
            f"The user {request_model.user_id} tries to join a group via an invite link"
        )

        if not self.user_repository.user(user_id=request_model.user_id):
            logger.warning(
                f"Enter the group via invite link failed, the user {request_model.user_id} does not exists"
            )
            return False
        try:
            payload = jwt.decode(
                request_model.token, settings.SECRET_KEY, algorithms="HS256"
            )
            group_id = payload.get("group_id")
        except ExpiredSignatureError:
            logger.warning(
                f"The user {request_model.user_id} cannot join via the invite link because the token has already expired"
            )
            return False
        except InvalidTokenError:
            logger.warning(
                f"The user {request_model.user_id} cannot join via the invite link because the token is not valid"
            )
            return False

        logger.info(
            f"The JWT token has been successfully decrypted, an attempt is now being made to add the user {request_model.user_id} to the group"
        )

        return self.add_member(
            request_model=GroupAddMemberRequestModel(
                user_id=request_model.user_id, group_id=group_id
            )
        )

    @Repository.with_session(
        error_message="An error occurred when retrieving the movie suggestions of a group"
    )
    def _movie_suggestions(
        self, group_id: uuid, session: Session, user_id: uuid = None
    ) -> list[MovieSuggestionResponseModel] | None:
        group = self._group(group_id=group_id)

        if not group:
            logger.warning(
                f"The specified group {group_id} does not exist, the retrieval of all movie suggestions has failed"
            )
            return None

        suggestions = session.execute(
            group_movie_suggestions.select().where(
                group_movie_suggestions.c.group_id == group.group_id
            )
        ).fetchall()

        user = self.user_repository.user(user_id=user_id)
        if not user and user_id:
            logger.warning(
                f"The specified user {user_id} does not exist, the retrieval of all movie suggestions has failed"
            )
            return None
        elif user:
            if not self._is_user_in_group(group_id=group_id, user_id=user_id):
                logger.warning(
                    f"The specified user {user_id} is not in the group {group_id}, the retrieval of his movie suggestions in this group has failed"
                )
                return None

            suggestions = session.execute(
                group_movie_suggestions.select().where(
                    (group_movie_suggestions.c.group_id == group.group_id)
                    & (group_movie_suggestions.c.user_id == user.user_id)
                )
            ).fetchall()

        result = []
        for suggestions in suggestions:
            movie = self.movie_repository._movie(movie_id=suggestions.movie_id)
            if movie:
                result.append(
                    MovieSuggestionResponseModel(
                        group_id=group.group_id,
                        user_id=suggestions.user_id,
                        movie_response_model=MovieResponseModel.convert(movie),
                    )
                )
        return result

    @Repository.with_session(
        error_message="An error occurred when checking whether the user has added the film to the group",
        exception_return_value=False,
    )
    def _is_movie_suggested_by_user(
        self, movie_id: int, group_id: uuid, user_id: uuid, session: Session
    ) -> bool:
        logger.info(
            f"Check whether the user {user_id} has added the movie {movie_id} to the group {group_id}"
        )
        return (
            session.execute(
                group_movie_suggestions.select().where(
                    (group_movie_suggestions.c.group_id == group_id)
                    & (group_movie_suggestions.c.movie_id == movie_id)
                    & (group_movie_suggestions.c.user_id == user_id)
                )
            ).first()
            is not None
        )

    def _group_exists(self, group_id: uuid) -> bool:
        return self._group(group_id=group_id) is not None

    def _is_movie_already_suggest_in_group(self, movie_id: int, group_id: uuid) -> bool:
        group = self._group(group_id=group_id)
        movie = self.movie_repository._movie(movie_id=movie_id)

        if not group or not movie:
            return False
        return any(suggestion.id == movie.id for suggestion in group.movie_suggestions)

    def _is_user_in_group(
        self, user_id: uuid, group_id: uuid, check_with_creator: bool = True
    ) -> bool:
        user = self.user_repository.user(user_id=user_id)
        group = self._group(group_id=group_id)

        if not user or not group:
            return False
        return any(member.user_id == user.user_id for member in group.members) or (
            user.user_id == group.creator_id if check_with_creator else False
        )
