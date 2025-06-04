import uuid


class VotingCreateRequestModel:
    """Request model to create a new voting"""

    def __init__(self, group_id: uuid, start_date: str, end_date: str):
        self.group_id = group_id
        self.start_date = start_date
        self.end_date = end_date
