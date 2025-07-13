import uuid


class VotingUpdateEndTimeRequestModel:
    def __init__(self, voting_id: uuid, end_date: str):
        self.voting_id = voting_id

        self.end_date = end_date
