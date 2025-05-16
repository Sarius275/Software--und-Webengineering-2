from app.models.movie import Movie
from app.models.user import User


# TODO: get user id from response model


class Candidate:
    dic_voters = {}

    def __init__(self, movie: Movie, user: User):
        self.movie = movie
        self.user = user

    # dcit für jeden user einen vote
    def add_vote(self, user: User, vote: int):
        self.dic_voters[user.id] = vote

    def get_votes(self):
        vote_count = 0
        for user in self.dic_voters:
            vote_count += self.dic_voters[user]
        return vote_count
