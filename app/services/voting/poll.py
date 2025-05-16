class Poll:
    def __init__(self, nominees):
        self.nominees = nominees

    def count_votes(self):
        return sum(candidate.votes for candidate in self.nominees)
