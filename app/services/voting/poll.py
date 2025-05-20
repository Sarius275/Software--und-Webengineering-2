from app.services.voting.nominees import Nominees


class Poll:
    """
    Represents a poll in the voting system.

    Attributes:
        nominees (Nominees): The collection of nominees participating in the poll.

    Methods:
        show_votes():
            Displays the current votes for each candidate.

        _voting_points():
            Generates a list of voting points based on the number of nominees.

        assert_voting_points(session_users):
            Assigns voting points to all session users.
    """

    def __init__(self, nominees: Nominees):
        """
        Initializes a new Poll instance.

        Args:
            nominees (Nominees): The collection of nominees participating in the poll.
        """
        self.nominees = nominees

    def show_votes(self):
        """
        Displays the current votes for each candidate.

        Returns:
            dict: A dictionary where the keys are candidates and the values are their respective votes.
        """
        result = {}
        for candidate in self.nominees.nominees():
            result[candidate] = candidate.votes
        return result

    def _voting_points(self):
        """
        Generates a list of voting points based on the number of nominees.

        Returns:
            list: A list of integers representing the voting points.
        """
        points = [i for i in range(1, self.nominees.count() + 1)]
        return points

    def assert_voting_points(self, session_users):
        """
        Assigns voting points to all session users.

        Args:
            session_users (list): A list of session users to whom voting points will be assigned.
        """
        _voting_points = self._voting_points()
        for session_user in session_users:
            session_user.add_voting_points(_voting_points)
