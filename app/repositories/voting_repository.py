import uuid
from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Session
from loguru import logger

from app.models.voting.requests import (
    VotingCreateRequestModel,
    VotingRequestModel,
    VotingDeleteRequestModel,
    VotingsByGroupRequestModel,
    VotingsByUserRequestModel,
    VoteUserMovieRequestModel,
    NominateMovieRequestModel,
    DetermineWinningMovieRequestModel,
    AllUsersNominatedMovieRequestModel,
    AllUsersVotedForAllMoviesRequestModel,
    VotingUserMovieRequestModel,
)

from app.models.voting.responses import VotingResponseModel
from app.models.voting.voting import Voting, users_voting, voting_movie_nomination
from app.repositories import DatabaseConnector, Repository
from app.repositories.group_repository import GroupRepository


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
        logger.info(f"Create voting request with end date: {request_model.end_date}")

        voting = Voting(
            group_id=request_model.group_id,
            start_date=request_model.start_date,
            end_date=request_model.end_date,
        )

        session.add(voting)
        session.commit()

        logger.info(
            f"Voting with end date {request_model.end_date} successfully created!"
        )
        return VotingResponseModel.convert(voting)

    @Repository.with_session(error_message="An error occurred when getting the voting!")
    def _voting(self, voting_id: uuid, session: Session) -> Voting | None:
        """
        Retrieve a voting record by its ID.

        Args:
            voting_id (uuid): The ID of the voting record.
            session (Session): The database session.

        Returns:
            Voting | None: The voting record or None if not found.
        """
        # TODO: loading the voting with all relations
        return session.get(Voting, voting_id)

    def voting_with_request_model(
        self, request_model: VotingRequestModel, session: Session
    ) -> Voting | None:
        """
        Retrieve a voting record using a request model.

        Args:
            request_model (VotingRequestModel): The request model containing the voting ID.
            session (Session): The database session.

        Returns:
            Voting | None: The voting record or None if not found.
        """
        return self._voting(voting_id=request_model.voting_id)

    @Repository.with_session(
        error_message="An error occurred when deleting the voting!",
        exception_return_value=False,
    )
    def delete_voting(
        self, request_model: VotingDeleteRequestModel, session: Session
    ) -> bool:
        """
        Delete a voting record from the database.

        Args:
            request_model (VotingDeleteRequestModel): The request model containing the voting ID.
            session (Session): The database session.

        Returns:
            bool: True if the voting record was successfully deleted, False otherwise.
        """
        logger.info(f"Delete voting request for ID {request_model.voting_id}")
        voting = self._voting(voting_id=request_model.voting_id)

        if voting is None:
            logger.error(f"Voting with ID {request_model.voting_id} not found.")
            return False

        session.delete(voting)
        session.commit()
        logger.info(f"Voting with ID {request_model.voting_id} deleted successfully.")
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

        Active voting is defined as voting whose end date is greater than or equal to the current date.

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
        logger.info(f"Active votings found: {str(len(active_votings))}")
        return active_votings

    @Repository.with_session(
        error_message="An error occurred when getting the votings!"
    )
    def votings_by_user(
        self, request_model: VotingsByUserRequestModel, session: Session
    ) -> list[VotingResponseModel] | None:
        """
        Retrieve all votings associated with a specific user.

        Args:
            request_model (VotingsByUserRequestModel): The request model containing the user ID.
            session (Session): The database session.

        Returns:
            list[VotingResponseModel] | None: A list of voting response models or None if no votings are found.
        """
        if not request_model.user_id:
            logger.error("User ID is missing in the request model.")
            return None

        logger.info(f"Fetching votings for user ID: {request_model.user_id}")

        votings_query = (
            session.query(Voting)
            .join(users_voting)
            .filter(users_voting.c.user_id == request_model.user_id)
        )

        if not votings_query.count():
            logger.info(f"No votings found for user ID: {request_model.user_id}")
            return []

        votings = votings_query.all()
        logger.info(
            f"Found {len(votings)} votings for user ID: {request_model.user_id}"
        )

        return [VotingResponseModel.convert(voting) for voting in votings]

    @Repository.with_session(
        error_message="An error occurred when getting the active votings by user!"
    )
    def active_votings_by_user(
        self, request_model: VotingsByUserRequestModel
    ) -> list[VotingResponseModel] | None:
        """
        Retrieve all active votings associated with a specific user.

        Active voting is defined as voting whose end date is greater than or equal to the current date.

        Args:
            request_model (VotingsByUserRequestModel): The request model containing the user ID.

        Returns:
            list[VotingResponseModel] | None: A list of voting response models for active votings or None if no votings are found.
        """
        votings_by_user = self.votings_by_user(request_model)

        active_votings = [
            voting for voting in votings_by_user if voting.end_date >= datetime.now()
        ]

        logger.info(f"Active votings found: {str(len(active_votings))}")
        return active_votings

    @Repository.with_session(error_message="")
    def determine_winning_movie(
        self, request_model: DetermineWinningMovieRequestModel, session: Session
    ) -> int | None:
        """
        Determine the winning movie based on the calculated votes of all movies in a group.

        Args:
            request_model (DetermineWinningMovieRequestModel): The request model containing the group ID.
            session (Session): The database session.

        Returns:
            int | None: The ID of the winning movie or None if no movies are found.
        """

        movies = (
            session.query(users_voting.c.movie_id)
            .join(Voting, Voting.voting_id == users_voting.c.voting_id)
            .filter(Voting.group_id == request_model.group_id)
            .distinct()
            .all()
        )

        if not movies:
            logger.info(f"No movies found for group ID {request_model.group_id}.")
            return None

        movie_votes = {
            movie.movie_id: self._calculate_movie_votes(movie.movie_id)
            for movie in movies
        }

        winning_movie = max(movie_votes, key=movie_votes.get)
        logger.info(
            f"Winning movie for group {request_model.group_id} is movie ID {winning_movie} with {movie_votes[winning_movie]} votes."
        )
        return winning_movie

    @Repository.with_session(error_message="An error occurred when nominating a movie!")
    def nominate_movie(
        self, request_model: NominateMovieRequestModel, session: Session
    ) -> bool:
        """
        Allows a user to nominate a movie for a voting session. If the user has already nominated a movie,
        the existing nomination will be replaced with the new one.

        Args:
            request_model (NominateMovieRequestModel): The request model containing nomination details.
            session (Session): The database session used for the operation.

        Returns:
            bool: True if the nomination was successful.
        """
        existing_nomination = (
            session.query(voting_movie_nomination)
            .filter_by(voting_id=request_model.voting_id, user_id=request_model.user_id)
            .first()
        )

        if existing_nomination:
            logger.info(
                f"User {request_model.user_id} has already nominated a movie for voting {request_model.voting_id}. Replacing nomination."
            )
            existing_nomination.movie_id = request_model.movie_id
        else:
            new_nomination = voting_movie_nomination.insert().values(
                voting_id=request_model.voting_id,
                user_id=request_model.user_id,
                movie_id=request_model.movie_id,
            )
            session.execute(new_nomination)

        session.commit()
        logger.info(
            f"User {request_model.user_id} successfully nominated movie {request_model.movie_id} for voting {request_model.voting_id}."
        )
        return True

    def add_user_voting(self, request_model: VotingUserMovieRequestModel) -> bool:
        """
        Add all votes for a user in a voting session.

        Args:
            request_model (VotingUserMovieRequestModel): The request model with a list with voting details.

        Returns:
            bool: True if the nomination was successful.
        """
        logger.info("Try to add all of the user's votes to the voting session")

        if not self._validate_base_votes(votes=request_model.votings):
            logger.warning("While checking the votes, something unusual was discovered")
            return False

        voting_id = request_model.votings[0].voting_id
        all_vote_ratings = [voting.vote for voting in request_model.votings]
        expected_number_of_votes = self._expected_number_of_votes(voting_id=voting_id)

        if not self._validate_vote_ratings(
            all_vote_ratings, sum(range(1, expected_number_of_votes + 1))
        ):
            logger.warning("A problem occurred while checking the vote rating")
            return False

        if expected_number_of_votes != len(all_vote_ratings):
            logger.warning(
                "The number of expected votes does not match the actual number"
            )
            return False

        for vote in request_model.votings:
            self._vote_for_movie(request_model=vote)

        logger.info("All votes have been successfully added")
        return True

    @Repository.with_session(
        error_message="Error when trying to get the number of expected votes",
        exception_return_value=-1,
    )
    def _expected_number_of_votes(self, voting_id: id, session: Session) -> int:
        return (
            session.query(voting_movie_nomination)
            .filter_by(voting_id=voting_id)
            .count()
        )

    def _validate_base_votes(self, votes: list[VoteUserMovieRequestModel]) -> bool:
        # check if the voting_id is the same for all votes
        voting_ids = {vote.voting_id for vote in votes}
        if len(voting_ids) != 1:
            logger.error("All votes must have the same voting_id.")
            return False

        # check if the user_id is the same for all votes
        user_ids = {vote.user_id for vote in votes}
        if len(user_ids) != 1:
            logger.error("All votes must have the same user_id.")
            return False

        # check if the movie_id is always different
        movie_ids = {vote.movie_id for vote in votes}
        if len(movie_ids) != len(votes):
            logger.error("All votes must have different movie_ids.")
            return False

        return True

    def _validate_vote_ratings(
        self, vote_ratings: list[int], expected_vote_sum: int
    ) -> bool:
        votes_as_set = set(vote_ratings)
        if len(votes_as_set) != len(vote_ratings):
            logger.error("All votes must be unique.")
            return False
        return sum(vote_ratings) == expected_vote_sum

    @Repository.with_session(error_message="An error occurred when voting for a movie!")
    def _vote_for_movie(
        self, request_model: VoteUserMovieRequestModel, session: Session
    ) -> bool:
        """
        Allows a user to vote for a specific movie in a voting session.

        Args:
            request_model (VoteUserMovieRequestModel): The request model containing voting details.
            session (Session): The database session used for the operation.

        Returns:
            bool: True if the vote was successfully recorded or updated.
        """
        existing_vote = (
            session.query(users_voting)
            .filter_by(
                voting_id=request_model.voting_id,
                user_id=request_model.user_id,
                movie_id=request_model.movie_id,
            )
            .first()
        )
        if existing_vote:
            existing_vote.vote = request_model.vote
        else:
            new_vote = users_voting.insert().values(
                voting_id=request_model.voting_id,
                user_id=request_model.user_id,
                movie_id=request_model.movie_id,
                vote=request_model.vote,
            )
            session.execute(new_vote)

        session.commit()
        logger.info(
            f"Vote ({request_model.voting_id}) by User {request_model.user_id} for movie {request_model.movie_id} successfully recorded or updated."
        )
        return True

    @Repository.with_session(
        error_message="An error occurred when checking nominations!"
    )
    def _all_users_nominated_movie(
        self, request_model: AllUsersNominatedMovieRequestModel, session: Session
    ) -> bool:
        """
        Check if all users in a group have nominated a movie.

        Args:
            request_model (AllUsersNominatedMovieRequestModel): The request model containing the group ID.
            session (Session): The database session.

        Returns:
            bool: True if all users have nominated a movie, False otherwise.
        """
        # ToDo: Fix this query to use the correct table and relationships
        user_count = (
            session.query(func.count())
            .select_from(users_voting)
            .join(Voting)
            .filter(Voting.group_id == request_model.group_id)
            .scalar()
        )

        nomination_count = (
            session.query(func.count(voting_movie_nomination.c.user_id))
            .join(Voting, Voting.voting_id == voting_movie_nomination.c.voting_id)
            .filter(Voting.group_id == request_model.group_id)
            .scalar()
        )
        return user_count == nomination_count

    @Repository.with_session(error_message="An error occurred when checking votes!")
    def _all_users_voted_for_all_movies(
        self, request_model: AllUsersVotedForAllMoviesRequestModel, session: Session
    ) -> bool:
        """
        Check if all users in a group have voted for all movies.

        Args:
            request_model (AllUsersVotedForAllMoviesRequestModel): The request model containing the group ID.
            session (Session): The database session.

        Returns:
            bool: True if all users have voted for all movies, False otherwise.
        """
        # ToDo: Fix this query to use the correct table and relationships
        user_count = (
            session.query(func.count())
            .select_from(users_voting)
            .join(Voting)
            .filter(Voting.group_id == request_model.group_id)
            .scalar()
        )

        movie_count = (
            session.query(func.count(users_voting.c.movie_id))
            .join(Voting, Voting.voting_id == users_voting.c.voting_id)
            .filter(Voting.group_id == request_model.group_id)
            .distinct()
            .scalar()
        )
        vote_count = (
            session.query(func.count(users_voting.c.user_id))
            .join(Voting, Voting.voting_id == users_voting.c.voting_id)
            .filter(Voting.group_id == request_model.group_id)
            .scalar()
        )
        return vote_count == user_count * movie_count

    @Repository.with_session(
        error_message="An error occurred when calculating movie votes!"
    )
    def _calculate_movie_votes(self, movie_id: int, session: Session) -> int:
        total_votes = (
            session.query(func.sum(users_voting.c.vote))
            .filter_by(movie_id=movie_id)
            .scalar()
        )
        return total_votes if total_votes is not None else 0
