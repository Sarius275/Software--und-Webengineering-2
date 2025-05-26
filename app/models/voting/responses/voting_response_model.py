import uuid

from app.models.voting.voting import Voting


class VotingResponseModel:
    def __init__(self, voting_id: uuid, group_id: uuid):
        self.voting_id = voting_id
        self.group_id = group_id

    @staticmethod
    def convert(voting: Voting) -> "VotingResponseModel":
        if voting is None:
            return None
        return VotingResponseModel(
            voting.voting_id,
            voting.group_id,
        )
