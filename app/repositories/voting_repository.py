import uuid

from sqlalchemy.orm import Session

from app.models.voting.requests.voting_create_request_model import (
    VotingCreateRequestModel,
)
from app.models.voting.responses import VotingResponseModel
from app.models.voting.voting import Voting
from app.models.voting.requests.voting_delete_request_model import (
    VotingDeleteRequestModel,
)
from app.repositories import DatabaseConnector, Repository

from loguru import logger


class VotingRepository:
    """Class to manage the users in the database"""

    _instance = None

    def __new__(cls, database: DatabaseConnector):
        if cls._instance is None:
            cls._instance = super(VotingRepository, cls).__new__(cls)
            cls._instance.__init__(database=database)
        return cls._instance

    def __init__(self, database: DatabaseConnector):
        super().__init__(database)

    @Repository.with_session(
        error_message="An error occurred when creating a new voting!"
    )
    def create_voting(
        self, request_model: VotingCreateRequestModel, session: Session
    ) -> VotingResponseModel | None:
        logger.info(f"Create voting request with ID: {request_model.voting_id}")
        voting = Voting()

        session.add(voting)
        session.commit()

        logger.info(f"Create voting with ID: {request_model.voting_id} successfull")
        return VotingResponseModel(voting.voting_id, voting.group_id)

    @Repository.with_session(error_message="An error occurred when getting the voting!")
    def voting(self, voting_id: uuid.UUID, session: Session) -> Voting | None:
        return session.get(Voting, voting_id)

    def voting_with_request_model(
        self, requestmodel: VotingDeleteRequestModel, session: Session
    ) -> Voting | None:
        return self.voting(requestmodel.voting_id, session)

    @Repository.with_session(
        error_message="An error occurred when deleting the voting!",
        exception_return_value=False,
    )
    def delete_voting(
        self, requestmodel: VotingDeleteRequestModel, session: Session
    ) -> bool:
        voting = self.voting(requestmodel.voting_id, session)
        if voting is None:
            logger.error(f"Voting with ID {requestmodel.voting_id} not found.")
            return False

        session.delete(voting)
        session.commit()
        logger.info(f"Voting with ID {requestmodel.voting_id} deleted successfully.")
        return True
