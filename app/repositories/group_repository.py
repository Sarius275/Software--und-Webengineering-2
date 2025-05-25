from sqlalchemy.orm import Session

from app.models import Group
from app.models.group.requests import GroupCreateRequestModel
from app.models.group.responses import GroupResponseModel
from app.repositories import Repository, DatabaseConnector
from app.repositories.user_repository import UserRepository

from loguru import logger


class GroupRepository(Repository):
    """Class to manage the groups in the database"""

    _instance = None

    def __new__(cls, database: DatabaseConnector, user_repository: UserRepository):
        if cls._instance is None:
            cls._instance = super(GroupRepository, cls).__new__(cls)
            cls._instance.__init__(database=database, user_repository=user_repository)
        return cls._instance

    def __init__(self, database: DatabaseConnector, user_repository: UserRepository):
        super().__init__(database)
        self.database = database
        self.user_repository = user_repository

    @Repository.with_session(error_message="")
    def create(
        self, request_model: GroupCreateRequestModel, session: Session
    ) -> GroupResponseModel | None:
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
