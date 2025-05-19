class Session:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.users = []

    def add_user(self, session_user):
        self.users.append(session_user)

    def remove_user(self, session_user):
        self.users.remove(session_user)

    def users(self):
        return self.users
