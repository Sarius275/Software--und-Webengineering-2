from app.models.voting.requests.voting_create_request_model import (
    VotingCreateRequestModel,
)
import uuid


class VotingUpdateRequestModel:
    """Request model to update an existing voting"""

    def __init__(self, voting_id: uuid, end_date: str):
        self.voting_id = voting_id

        self.end_date = end_date

    @staticmethod
    def convert(create_request: VotingCreateRequestModel) -> "VotingUpdateRequestModel":
        return VotingUpdateRequestModel(
            voting_id=create_request.voting_id,
            end_date=create_request.start_date,
        )
