from app.services.voting.session_user import SessionUser


class VotingSession:
    """
    Represents a voting session.

    Attributes:
        session_id (str): The unique identifier for the session.
        users (list): A list of users participating in the session.

    Methods:
        add_user(session_user: SessionUser):
            Adds a user to the session.

        remove_user(session_user: SessionUser):
            Removes a user from the session.

        users() -> list:
            Returns the list of users in the session.
    """

    def __init__(
        self, session_id: str
    ):  # TODo: find better implemenation of Session ID
        """
        Initializes a new Session instance.

        Args:
            session_id (str): The unique identifier for the session.
        """
        self.session_id = session_id
        self.users = []

    def add_user(self, session_user: SessionUser):
        """
        Adds a user to the session.

        Args:
            session_user (SessionUser): The user to be added to the session.
        """
        self.users.append(session_user)

    def remove_user(self, session_user: SessionUser):
        """
        Removes a user from the session.

        Args:
            session_user (SessionUser): The user to be removed from the session.
        """
        self.users.remove(session_user)

    def users(self):
        """
        Returns the list of users in the session.

        Returns:
            list: The list of users in the session.
        """
        return self.users
