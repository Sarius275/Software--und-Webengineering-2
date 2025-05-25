from app.models.voting.requests.voting_create_request_model import (
    VotingCreateRequestModel,
)


class VotingUpdateRequestModel:
    """Request model to update an existing voting"""

    def __init__(self, voting_id: int, end_date: str, status: str):
        self.voting_id = voting_id

        self.end_date = end_date
        self.status = status

    @staticmethod
    def convert(create_request: VotingCreateRequestModel) -> "VotingUpdateRequestModel":
        return VotingUpdateRequestModel(
            voting_id=create_request.voting_id,
            end_date=create_request.end_date,
            status=create_request.status,
        )
