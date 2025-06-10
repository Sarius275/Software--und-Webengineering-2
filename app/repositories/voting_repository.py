import uuid
from sqlalchemy.orm import Session
from loguru import logger

from app.models.voting.requests import (
    VotingCreateRequestModel,
    VotingRequestModel,
    VotingDeleteRequestModel,
)
from app.models.voting.responses import VotingResponseModel
from app.models.voting.voting import Voting
from app.repositories import DatabaseConnector, Repository, GroupRepository


class VotingRepository(Repository):
    """Class to manage the users in the database"""

    _instance = None

    def __new__(cls, database: DatabaseConnector, group_repository: GroupRepository):
        if cls._instance is None:
            cls._instance = super(VotingRepository, cls).__new__(cls)
            cls._instance.__init__(database=database, group_repository=group_repository)
        return cls._instance

    def __init__(self, database: DatabaseConnector, group_repository: GroupRepository):
        super().__init__(database)
        self.group_repository = group_repository

    @Repository.with_session(
        error_message="An error occurred when creating a new voting!"
    )
    def create_voting(
        self, request_model: VotingCreateRequestModel, session: Session
    ) -> VotingResponseModel | None:
        """
        Create a new voting record in the database.

        Args:
            request_model (VotingCreateRequestModel): The request model containing voting data.
            session (Session): The database session.

        Returns:
            VotingResponseModel | None: The response model with voting details or None if creation failed.
        """
        logger.info(f"Create voting request with Enddate: {request_model.end_date}")

        voting = Voting(
            group_id=request_model.group_id,
            start_date=request_model.start_date,
            end_date=request_model.end_date,
        )

        session.add(voting)
        session.commit()

        logger.info(
            f"Voting with Enddate {request_model.end_date} successfully created!"
        )
        return VotingResponseModel.convert(voting)

    @Repository.with_session(error_message="An error occurred when getting the voting!")
    def _voting(self, voting_id: uuid.UUID, session: Session) -> Voting | None:
        """
        Retrieve a voting record by its ID.

        Args:
            voting_id (uuid.UUID): The ID of the voting record.
            session (Session): The database session.

        Returns:
            Voting | None: The voting record or None if not found.
        """
        return session.get(Voting, voting_id)

    def voting_with_request_model(
        self, requestmodel: VotingRequestModel, session: Session
    ) -> Voting | None:
        """
        Retrieve a voting record using a request model.

        Args:
            requestmodel (VotingRequestModel): The request model containing the voting ID.
            session (Session): The database session.

        Returns:
            Voting | None: The voting record or None if not found.
        """
        return self._voting(requestmodel.voting_id)

    @Repository.with_session(
        error_message="An error occurred when deleting the voting!",
        exception_return_value=False,
    )
    def delete_voting(
        self, requestmodel: VotingDeleteRequestModel, session: Session
    ) -> bool:
        """
        Delete a voting record from the database.

        Args:
            requestmodel (VotingDeleteRequestModel): The request model containing the voting ID.
            session (Session): The database session.

        Returns:
            bool: True if the voting record was successfully deleted, False otherwise.
        """
        logger.info(f"Delete voting request for ID {requestmodel.voting_id}")
        voting = self._voting(requestmodel.voting_id)

        if voting is None:
            logger.error(f"Voting with ID {requestmodel.voting_id} not found.")
            return False

        session.delete(voting)
        session.commit()
        logger.info(f"Voting with ID {requestmodel.voting_id} deleted successfully.")
        return True
