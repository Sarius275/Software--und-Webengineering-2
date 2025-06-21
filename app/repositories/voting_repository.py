import uuid
from datetime import date

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from loguru import logger

from app.models import Group, User
from app.models.movie.requests import MovieRequestModel
from app.models.movie.responses import MovieResponseModel
from app.models.voting.requests import (
    VotingCreateRequestModel,
    VotingRequestModel,
    VotingDeleteRequestModel,
    VotingsByGroupRequestModel,
    VotingsByUserRequestModel,
    VoteUserMovieRequestModel,
    NominateMovieRequestModel,
    DetermineWinningMovieRequestModel,
    VotingUserMovieRequestModel,
    EndEarlyMovieRequestModel,
    VotingProgressRequestModel,
    HaveAllUsersNominatedRequestModel,
    IsMovieAlreadyInVotingRequestModel,
    UserHasNominatedRequestModel,
    UserVotesInVotingRequestModel,
)


from app.models.voting.responses import VotingResponseModel
from app.models.voting.voting import Voting, users_voting, voting_movie_nomination
from app.repositories import DatabaseConnector, Repository
from app.repositories.group_repository import GroupRepository
from app.repositories.movie_repository import MovieRepository


class VotingRepository(Repository):
    """Class to manage votings in the database"""

    _instance = None

    def __new__(
        cls,
        database: DatabaseConnector,
        group_repository: GroupRepository,
        movie_repository: MovieRepository,
    ):
        if cls._instance is None:
            cls._instance = super(VotingRepository, cls).__new__(cls)
            cls._instance.__init__(
                database=database,
                group_repository=group_repository,
                movie_repository=movie_repository,
            )
        return cls._instance

    def __init__(
        self,
        database: DatabaseConnector,
        group_repository: GroupRepository,
        movie_repository: MovieRepository,
    ):
        super().__init__(database)
        self.group_repository = group_repository
        self.movie_repository = movie_repository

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
        return (
            session.query(Voting)
            .options(
                joinedload(Voting.nominators),
                joinedload(Voting.group).joinedload(Group.members),
                joinedload(Voting.nominated_movies),
                joinedload(Voting.voters).joinedload(User.votes_in_votings),
            )
            .filter(Voting.voting_id == str(voting_id))
            .first()
        )

    def voting_with_request_model(
        self, request_model: VotingRequestModel
    ) -> VotingResponseModel | None:
        """Get voting with request model"""
        return VotingResponseModel.convert(
            self._voting(voting_id=request_model.voting_id)
        )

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

    @Repository.with_session(
        error_message="An error occurred while retrieving votings by group",
    )
    def votings_by_group(
        self, request_model: VotingsByGroupRequestModel, session: Session
    ) -> list[VotingResponseModel] | None:
        """Return all votings for a given group.

        The implementation queries the *Voting* table directly instead of
        traversing the relationship from *Group* to avoid detached-instance
        issues when the surrounding session ends.
        """

        logger.info(f"Try to get all votings by group {request_model.group_id}")

        votings = (
            session.query(Voting)
            .filter(Voting.group_id == str(request_model.group_id))
            .all()
        )

        if not votings:
            logger.info(f"No votings found for group {request_model.group_id}")
            return None

        logger.info(f"Found {len(votings)} votings for group {request_model.group_id}")
        return [VotingResponseModel.convert(v) for v in votings]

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

        if votings_by_group is None:
            logger.warning(f"No votings found for group {request_model.group_id}.")
            return None

        active_votings = [
            voting for voting in votings_by_group if voting.end_date > date.today()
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
        if votings_by_user is None:
            logger.warning(f"No active votings found for user {request_model.user_id}.")
            return None

        active_votings = [
            voting for voting in votings_by_user if voting.end_date > date.today()
        ]

        logger.info(
            f"Active votings for user {request_model.user_id} found: {len(active_votings)}"
        )
        return active_votings

    def determine_winning_movie(
        self, request_model: DetermineWinningMovieRequestModel
    ) -> MovieResponseModel | None:
        """
        Determine the winning movie based on the calculated votes of all movies in a group.

        Args:
            request_model (DetermineWinningMovieRequestModel): The request model containing the group ID.

        Returns:
            MovieResponseModel | None: The winning movie or None if no movies are found.
        """

        voting = self._voting(voting_id=request_model.voting_id)

        if not voting:
            logger.warning(f"Voting with ID {request_model.voting_id} not found.")
            return None

        if not voting.nominated_movies:
            logger.warning(
                f"No nominated movies found for voting {request_model.voting_id}"
            )
            return None

        votes_count = self._count_total_votes_for_voting(voting_id=voting.voting_id)
        if votes_count == 0:
            logger.warning(f"No votes cast yet for voting {request_model.voting_id}")
            return None

        movie_votes = {
            movie.id: self._calculate_movie_votes(
                voting_id=voting.voting_id, movie_id=movie.id
            )
            for movie in voting.nominated_movies
        }

        # Find the movie with the highest votes
        winning_movie_id = max(movie_votes, key=movie_votes.get)
        winning_movie = self.movie_repository.search_movie_by_id(
            request_model=MovieRequestModel(movie_id=winning_movie_id)
        )

        if winning_movie:
            logger.info(
                f"Winning movie for voting {request_model.voting_id} is {winning_movie.title} with {movie_votes[winning_movie_id]} votes."
            )

        return winning_movie

    @Repository.with_session(
        error_message="An error occurred when counting votes for voting",
        exception_return_value=0,
    )
    def _count_total_votes_for_voting(self, voting_id: uuid, session: Session) -> int:
        """Count total number of votes cast for a voting session."""
        return session.query(users_voting).filter_by(voting_id=voting_id).count()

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
            logger.warning("Base votes validation failed")
            return False

        voting_id = request_model.votings[0].voting_id
        all_vote_ratings = [voting.vote for voting in request_model.votings]
        expected_number_of_votes = self._expected_number_of_votes(voting_id=voting_id)

        if not self._validate_vote_ratings(
            all_vote_ratings, sum(range(1, expected_number_of_votes + 1))
        ):
            logger.warning("vote rating validation failed")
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
    def _expected_number_of_votes(self, voting_id: uuid, session: Session) -> int:
        """Get expected number of votes for a voting"""
        return (
            session.query(voting_movie_nomination)
            .filter_by(voting_id=voting_id)
            .count()
        )

    def _validate_base_votes(self, votes: list[VoteUserMovieRequestModel]) -> bool:
        voting_ids = {vote.voting_id for vote in votes}
        if len(voting_ids) != 1:
            logger.error("All votes must have the same voting_id.")
            return False

        user_ids = {vote.user_id for vote in votes}
        if len(user_ids) != 1:
            logger.error("All votes must have the same user_id.")
            return False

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

    @Repository.with_session(
        error_message="An error occurred when voting for a movie!",
        exception_return_value=False,
    )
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

    def have_all_users_nominated_movie(
        self, request_model: HaveAllUsersNominatedRequestModel
    ) -> bool:
        """
        Check if all users have nominated a movie for voting.

        Args:
            request_model (HaveAllUsersNominatedRequestModel): The request model containing the voting ID.

        Returns:
            bool: True if all users have nominated a movie, False otherwise.
        """
        logger.info("Checking if all users have nominated a movie for voting")
        voting = self._voting(voting_id=request_model.voting_id)

        if not voting:
            logger.warning(f"Voting with ID {request_model.voting_id} not found.")
            return False

        return len(voting.nominators) == len(voting.group.members) + 1

    def user_has_nominated_for_voting(
        self, request_model: UserHasNominatedRequestModel
    ) -> bool:
        """
        Check if a user has already nominated a movie for a specific voting session.

        Args:
            voting_id (uuid): The ID of the voting session.
            user_id (uuid): The ID of the user to check.

        Returns:
            bool: True if the user has already nominated a movie, False otherwise.
        """
        logger.info(
            f"Checking if user {request_model.user_id} has nominated for voting {request_model.voting_id}"
        )
        count = self._count_user_nominations_by_voting(
            voting_id=request_model.voting_id, user_id=request_model.user_id
        )
        return count > 0

    @Repository.with_session(
        error_message="An error occurred when counting user nominations!"
    )
    def _count_user_nominations_by_voting(
        self, voting_id: uuid, user_id: uuid, session: Session
    ) -> int:
        """
        Count the number of nominations made by a user in a specific voting session.

        Args:
            voting_id (uuid): The ID of the voting session.
            user_id (uuid): The ID of the user to check.
            session (Session): The database session.

        Returns:
            int: The number of nominations made by the user in the voting session.
        """
        return (
            session.query(voting_movie_nomination)
            .filter_by(voting_id=voting_id, user_id=user_id)
            .count()
        )

    @Repository.with_session(
        error_message="An error occurred when checking if movie is already in voting!",
        exception_return_value=False,
    )
    def is_movie_already_in_voting(
        self, request_model: IsMovieAlreadyInVotingRequestModel, session: Session
    ) -> bool:
        """
        Check if a movie is already nominated in a voting session by any user.

        Args:
            voting_id (uuid): The ID of the voting session.
            movie_id (int): The ID of the movie to check.
            session (Session): The database session.

        Returns:
            bool: True if the movie is already nominated in this voting session, False otherwise.
        """
        logger.info(
            f"Checking if movie {request_model.movie_id} is already nominated in voting {request_model.voting_id}"
        )

        nomination = (
            session.query(voting_movie_nomination)
            .filter_by(
                voting_id=request_model.voting_id, movie_id=request_model.movie_id
            )
            .first()
        )

        is_nominated = nomination is not None
        logger.info(
            f"Movie {request_model.movie_id} {'is' if is_nominated else 'is not'} already nominated in voting {request_model.voting_id}"
        )

        return is_nominated

    @Repository.with_session(
        error_message="An error occurred when checking votes!",
        exception_return_value=False,
    )
    def _have_all_users_voted_for_all_movies(
        self, voting: Voting, session: Session
    ) -> bool:
        logger.info("Check if all users have voted for all movies in the voting")

        nominated_count = len(voting.nominated_movies)

        for user in voting.voters:
            voted_count = (
                session.query(users_voting)
                .filter_by(voting_id=voting.voting_id, user_id=user.user_id)
                .count()
            )

            if voted_count != nominated_count:
                logger.info(
                    f"User {user.user_id} has not voted for all nominated movies. Expected: {nominated_count}, Found: {voted_count}"
                )
                return False
        logger.info(
            f"All users have voted for all nominated movies in voting {voting.voting_id}"
        )
        return True

    @Repository.with_session(
        error_message="An error occurred when calculating movie votes!",
        exception_return_value=-1,
    )
    def _calculate_movie_votes(
        self, voting_id: uuid, movie_id: int, session: Session
    ) -> int:
        total_votes = (
            session.query(func.sum(users_voting.c.vote))
            .filter_by(voting_id=voting_id, movie_id=movie_id)
            .scalar()
        )
        return total_votes if total_votes is not None else 0

    @Repository.with_session(
        error_message="An error occurred while calculating voting progress",
        exception_return_value=(0, 0, 0),
    )
    def voting_progress(
        self,
        request_model: VotingProgressRequestModel,
        session: Session,
    ) -> tuple[int, int, int]:
        """
        Return progress information for a specific voting

        Args:
            request_model (VotingProgressRequestModel): The request model containing the voting ID.
            session (Session): The database session.

        Returns:
            tuple[int, int, int]: A tuple containing: (percent_complete, votes_cast, votes_expected)
        """
        voting = self._voting(voting_id=request_model.voting_id)
        if not voting:
            logger.warning(
                f"Voting {request_model.voting_id} not found when calculating progress"
            )
            return 0, 0, 0

        number_movies = len(voting.nominated_movies)
        member_ids = {member.user_id for member in voting.group.members}

        # handels duplicates (dont know)
        if hasattr(voting.group, "creator_id") and voting.group.creator_id:
            member_ids.add(voting.group.creator_id)

        number_members = len(member_ids)
        votes_expected = number_movies * number_members

        votes_cast = (
            session.query(users_voting)
            .filter_by(voting_id=request_model.voting_id)
            .count()
        )

        percent_complete = (
            int((votes_cast / votes_expected) * 100) if votes_expected else 0
        )

        logger.info(
            f"Voting progress for {request_model.voting_id}: {votes_cast}/{votes_expected} votes ({percent_complete}%) - {number_members} members, {number_movies} movies"
        )

        return percent_complete, votes_cast, votes_expected

    @Repository.with_session(
        error_message="An error occurred while retrieving user votes for voting",
        exception_return_value=None,
    )
    def user_votes_in_voting(
        self,
        request_model: UserVotesInVotingRequestModel,
        session: Session,
    ) -> dict[int, int] | None:
        """
        Return the votes of a specific user within a voting
        Args:
            request_model (UserVotesInVotingRequestModel): The request model containing the voting ID and user ID.
            session (Session): The database session.

        Returns:
            dict[int, int] | None: Mapping ``movie_id -> vote`` or *None* if no
            votes are recorded yet.
        """
        rows = (
            session.query(users_voting)
            .filter_by(voting_id=request_model.voting_id, user_id=request_model.user_id)
            .all()
        )

        if not rows:
            return None

        return {row.movie_id: row.vote for row in rows}

    @Repository.with_session(
        error_message="An error occurred when ending voting early",
        exception_return_value=False,
    )
    def end_voting_early(
        self, request_model: EndEarlyMovieRequestModel, session: Session
    ) -> bool:
        """
        End a voting session early by setting the end date to today.

        Args:
            voting_id (uuid): The ID of the voting to end.
            session (Session): The database session.

        Returns:
            bool: True if the voting was successfully ended, False otherwise.
        """
        logger.info(f"Attempting to end voting {request_model.voting_id} early")

        voting = (
            session.query(Voting)
            .filter(Voting.voting_id == str(request_model.voting_id))
            .first()
        )

        if not voting:
            logger.error(f"Voting with ID {request_model.voting_id} not found")
            return False

        votes_count = (
            session.query(users_voting)
            .filter_by(voting_id=request_model.voting_id)
            .count()
        )

        if votes_count == 0:
            logger.error(
                f"Cannot end voting {request_model.voting_id} - no votes have been cast"
            )
            return False

        logger.info(
            f"Current voting end date: {voting.end_date}, setting to today: {date.today()}"
        )

        voting.end_date = date.today()
        session.add(voting)
        session.commit()

        logger.info(
            f"Voting {request_model.voting_id} ended early successfully - new end date: {voting.end_date}"
        )
        return True

    def completed_votings_by_group(
        self, request_model: VotingsByGroupRequestModel
    ) -> list[dict] | None:
        """
        Retrieve all completed votings for a group with their winning movies.

        Args:
            request_model (VotingsByGroupRequestModel): The request model containing the group ID.

        Returns:
            list[dict] | None: A list of dictionaries containing voting and winning movie info.
        """
        logger.info(f"Getting completed votings for group {request_model.group_id}")

        votings_by_group = self.votings_by_group(request_model)
        if not votings_by_group:
            return None

        # end date is in the past or today
        completed_votings = [
            voting for voting in votings_by_group if voting.end_date <= date.today()
        ]

        if not completed_votings:
            return None

        result = []
        for voting in completed_votings:
            winning_movie = self.determine_winning_movie(
                DetermineWinningMovieRequestModel(voting_id=voting.voting_id)
            )

            if winning_movie:
                result.append({"voting": voting, "winning_movie": winning_movie})

        logger.info(
            f"Found {len(result)} completed votings for group {request_model.group_id}"
        )
        return result if result else None
