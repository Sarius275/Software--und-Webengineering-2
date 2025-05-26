from app.models.voting.voting import Voting


class VotingResponseModel:
    def __init__(
        self, voting_id: int, group_id: int, status="active", nominations: list = None
    ):
        self.voting_id = voting_id
        self.group_id = group_id
        self.status = status

    @staticmethod
    def convert(voting: Voting) -> "VotingResponseModel":
        return VotingResponseModel(
            voting.id,
            voting.group_id,
            voting.status,
            nominations=[
                {
                    "user_id": nomination.user_id,
                    "voting_id": nomination.voting_id,
                    "movie_id": nomination.movie_id,
                }
                for nomination in voting.nominations
            ],
        )
