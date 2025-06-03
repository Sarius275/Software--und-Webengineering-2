import uuid

from app.models.group.responses import GroupResponseModel
from app.models.voting.voting import Voting


class VotingResponseModel:
    def __init__(self, voting_id: uuid, group: GroupResponseModel):
        self.voting_id = voting_id
        self.group = group

    @staticmethod
    def convert(voting: Voting) -> "VotingResponseModel":
        if voting is None:
            return None
        return VotingResponseModel(
            voting_id=voting.voting_id, group=GroupResponseModel.convert(voting.group)
        )
