import uuid
from datetime import date

from app.models.voting.voting import Voting


class VotingResponseModel:
    def __init__(self, voting_id: uuid, start_date: date, end_date: date):
        self.voting_id = voting_id
        self.start_date = start_date
        self.end_date = end_date

    @staticmethod
    def convert(voting: Voting) -> "VotingResponseModel":
        if voting is None:
            return None
        return VotingResponseModel(
            voting_id=voting.voting_id,
            start_date=voting.start_date,
            end_date=voting.end_date,
        )
