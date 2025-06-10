import uuid
from datetime import datetime

from sqlalchemy.orm import Session
from loguru import logger

from app.models.voting.requests import (
    VotingCreateRequestModel,
    VotingRequestModel,
    VotingDeleteRequestModel,
    VotingsByGroupRequestModel,
    VotingsByUserRequestModel,
)
from app.models.voting.responses import VotingResponseModel
from app.models.voting.voting import Voting, users_voting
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

    def votings_by_group(
        self, request_model: VotingsByGroupRequestModel
    ) -> list[VotingResponseModel] | None:
        logger.info(f"Try to get all votings by group {request_model.group_id}")

        group = self.group_repository._group(request_model.group_id)
        all_votings = set(group.votings)
        logger.info(
            f"Group found and votings loaded, group has {len(all_votings)} votings"
        )

        return [VotingResponseModel.convert(voting) for voting in all_votings]

    def active_votings_by_group(
        self, request_model: VotingsByGroupRequestModel
    ) -> list[VotingResponseModel] | None:
        """
        Retrieve all active votings associated with a specific group.

        Active votings are defined as votings whose end date is greater than or equal to the current date.

        Args:
            request_model (VotingsByGroupRequestModel): The request model containing the group ID.

        Returns:
            list[VotingResponseModel] | None: A list of voting response models for active votings or None if no votings are found.
        """
        logger.info(f"Try to get all active votings by group {request_model.group_id}")

        votings_by_group = self.votings_by_group(request_model)

        active_votings = [
            voting for voting in votings_by_group if voting.end_date >= datetime.now()
        ]
        logger.info("active votings found: " + str(len(active_votings)))
        return active_votings

    @Repository.with_session(
        error_message="An error occurred when getting the votings!"
    )
    def votings_by_user(
        self, requestmodel: VotingsByUserRequestModel, session: Session
    ) -> list[VotingResponseModel] | None:
        """
        Retrieve all votings associated with a specific user.

        Args:
            requestmodel (VotingsByUserRequestModel): The request model containing the user ID.
            session (Session): The database session.

        Returns:
            list[VotingResponseModel] | None: A list of voting response models or None if no votings are found.
        """
        if not requestmodel.user_id:
            logger.error("User ID is missing in the request model.")
            return None

        logger.info(f"Fetching votings for user ID: {requestmodel.user_id}")

        try:
            votings_query = (
                session.query(Voting)
                .join(users_voting)
                .filter(users_voting.c.user_id == requestmodel.user_id)
            )

            if not session.query(votings_query.exists()).scalar():
                logger.info(f"No votings found for user ID: {requestmodel.user_id}")
                return []

            votings = votings_query.all()
            logger.info(
                f"Found {len(votings)} votings for user ID: {requestmodel.user_id}"
            )

            return [VotingResponseModel.convert(voting) for voting in votings]
        except Exception as e:
            logger.error(
                f"An error occurred while fetching votings for user ID {requestmodel.user_id}: {e}"
            )
            return None

    def active_votings_by_user(
        self, requestmodel: VotingsByUserRequestModel
    ) -> list[VotingResponseModel] | None:
        """
        Retrieve all active votings associated with a specific user.

        Active votings are defined as votings whose end date is greater than or equal to the current date.

        Args:
            requestmodel (VotingsByUserRequestModel): The request model containing the user ID.

        Returns:
            list[VotingResponseModel] | None: A list of voting response models for active votings or None if no votings are found.
        """
        votings_by_user = self.votings_by_user(requestmodel)

        active_votings = [
            voting for voting in votings_by_user if voting.end_date >= datetime.now()
        ]

        logger.info("active votings found: " + str(len(active_votings)))
        return active_votings
