from app.models.movie import Movie
from app.models.user import User


# TODO: get user id from response model


class Candidate:
    """
    Represents a candidate in a voting system.

    Attributes:
        dic_voters (dict): A dictionary storing user IDs (keys) and their votes (values).
        movie (Movie): The movie associated with this candidate.
        initial_user (User): The user who initially created the candidate.

    Methods:
        add_vote(user: User, vote: int):
            Adds or updates a vote for a user.

        get_votes() -> int:
            Returns the total number of votes for the candidate.
    """

    dic_voters = {}

    def __init__(self, movie: Movie, initial_user: User):
        """
        Initializes a new Candidate instance.

        Args:
            movie (Movie): The movie associated with this candidate.
            initial_user (User): The user who created the candidate.
        """
        self.movie = movie
        self.initial_user = initial_user

    def add_vote(self, user: User, vote: int):
        """
        Adds or updates a vote for a user.

        Args:
            user (User): The user casting the vote.
            vote (int): The vote value.
        """
        self.dic_voters[user.id] = vote

    def get_votes(self) -> int:
        """
        Calculates the total number of votes for the candidate.

        Returns:
            int: The total number of votes.
        """
        vote_count = 0
        for user in self.dic_voters:
            vote_count += self.dic_voters[user]
        return vote_count
