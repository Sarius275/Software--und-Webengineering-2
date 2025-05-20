from app.services.voting.session_user import SessionUser


class Session:
    def __init__(
        self, session_id: str
    ):  # TODo: find better implemenation of Session ID
        self.session_id = session_id
        self.users = []

    def add_user(self, session_user: SessionUser):
        self.users.append(session_user)

    def remove_user(self, session_user: SessionUser):
        self.users.remove(session_user)

    def users(self):
        return self.users
