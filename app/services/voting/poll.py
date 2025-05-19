class Poll:
    def __init__(self, nominees):
        self.nominees = nominees

    def count_votes(self):
        return sum(candidate.votes for candidate in self.nominees)

    def _voting_points(self):
        points = [i for i in range(1, self.nominees.count() + 1)]
        return points

    # pro User einen voting_points - Liste
    def assert_voting_points(self, session_users):  # TODO: add Session to code
        _voting_points = self._voting_points()
        for session_user in session_users:
            session_user.add_voting_points(_voting_points)
