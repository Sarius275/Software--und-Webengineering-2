from app.models.voting.requests import VoteUserMovieRequestModel


class VotingUserMovieRequestModel:
    def __init__(self, votings: list[VoteUserMovieRequestModel]):
        self.votings = votings
