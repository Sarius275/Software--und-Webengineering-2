from app.models.user.requests import UserRequestModel
import uuid

from app.services.voting.candidate import Candidate
from typing import List


class SessionUser(UserRequestModel):
    """
    Represents a user in a voting session.

    Attributes:
        voting_points (List[int]): A list of voting points available to the user.

    Methods:
        add_voting_points(voting_points: List[int]):
            Adds a list of voting points to the user's available points.

        remove_voting_point(voting_point: int):
            Removes a specific voting point from the user's available points.

        vote(candidate: Candidate, voting_point: int):
            Casts a vote for a candidate using a specific voting point.

        show_voting_points() -> List[int]:
            Returns the list of the user's current voting points.
    """

    def __init__(self, user_id: uuid):
        """
        Initializes a new SessionUser instance.

        Args:
            user_id (uuid): The unique identifier of the user.
        """
        super().__init__(user_id)
        self.voting_points: List[int] = []

    def add_voting_points(self, voting_points: List[int]):
        """
        Adds a list of voting points to the user's available points.

        Args:
            voting_points (List[int]): The voting points to be added.
        """
        self.voting_points.extend(voting_points)

    def remove_voting_point(self, voting_point: int):
        """
        Removes a specific voting point from the user's available points.

        Args:
            voting_point (int): The voting point to be removed.
        """
        self.voting_points.remove(voting_point)

    def vote(self, candidate: Candidate, voting_point: int):
        """
        Casts a vote for a candidate using a specific voting point.

        Args:
            candidate (Candidate): The candidate to vote for.
            voting_point (int): The voting point to be used for the vote.
        """
        if voting_point in self.voting_points:
            candidate.add_vote(self.user_id, voting_point)
            self.remove_voting_point(voting_point)

    def show_voting_points(self) -> List[int]:
        """
        Returns the list of the user's current voting points.

        Returns:
            List[int]: The list of voting points.
        """
        return self.voting_points
