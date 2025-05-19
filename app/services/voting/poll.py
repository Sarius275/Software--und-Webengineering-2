from app.services.voting.nominees import Nominees


class Poll:
    def __init__(self, nominees: Nominees):
        self.nominees = nominees

    def show_votes(self):
        result = {}
        for candidate in self.nominees.nominees():
            result[candidate] = candidate.votes
        return result

    def _voting_points(self):
        points = [i for i in range(1, self.nominees.count() + 1)]
        return points

    def assert_voting_points(self, session_users):  # TODO: add Session to code
        _voting_points = self._voting_points()
        for session_user in session_users:
            session_user.add_voting_points(_voting_points)
