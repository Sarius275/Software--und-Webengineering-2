from app.services.voting.candidate import Candidate
from app.services.voting.voting_session import VotingSession


class Nominees:
    """
    Represents a collection of nominees in a voting system.

    Attributes:
        nominees (list): A list of candidate objects.
        max_count_nominees (int): The maximum number of nominees allowed.

    Methods:
        add(candidate):
            Adds a candidate to the nominees list.

        remove(candidate):
            Removes a candidate from the nominees list.

        get_nominees() -> list:
            Returns the list of current nominees.

        clear():
            Clears all nominees from the list.

        count() -> int:
            Returns the current number of nominees.

        nomination_complete() -> bool:
            Checks if the maximum number of nominees has been reached.

        submit() -> list:
            Submits the nominees if the nomination is complete.
    """

    def __init__(
        self, session: VotingSession, max_count_nominees=5
    ):  # TODO: add session to code
        """
        Initializes a new Nominees instance.

        Args:
            session: The session associated with the nominees.
            max_count_nominees (int): The maximum number of nominees allowed. Default is 5.
        """
        self.nominees = []
        self.max_count_nominees = max_count_nominees

    def add(self, candidate: Candidate):
        """
        Adds a candidate to the nominees list.

        Args:
            candidate: The candidate to be added.
        """
        self.nominees.append(candidate)

    def remove(self, candidate: Candidate):
        """
        Removes a candidate from the nominees list.

        Args:
            candidate: The candidate to be removed.
        """
        self.nominees.remove(candidate)

    def nominees(self):
        """
        Returns the list of current nominees.

        Returns:
            list: The list of nominees.
        """
        return self.nominees

    def clear(self):
        """
        Clears all nominees from the list.
        """
        self.nominees = []

    def count(self):
        """
        Returns the current number of nominees.

        Returns:
            int: The number of nominees.
        """
        return len(self.nominees)

    def nomination_complete(self) -> int:
        """
        Checks if the maximum number of nominees has been reached.

        Returns:
            bool: True if the maximum number of nominees is reached, False otherwise.
        """
        return self.count() >= self.max_count_nominees

    def submit(self) -> list:
        """
        Submits the nominees if the nomination is complete.

        This method checks whether the maximum number of nominees has been reached.
        If the condition is met, it returns the list of nominees. Otherwise, it raises
        a ValueError indicating that more nominees need to be added.

        Returns:
            list: The list of nominees if the nomination is complete.

        Raises:
            ValueError: If the maximum number of nominees has not been reached.
        """
        if self.nomination_complete():
            return self.nominees
        else:
            raise ValueError(
                "The maximum number of nominees has not been reached."
                " Please add more nominees."
            )  # ToDo check for alternative proceedure
