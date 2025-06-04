import uuid
from datetime import date


class VotingCreateRequestModel:
    """Request model to create a new voting"""

    def __init__(self, group_id: uuid, start_date: date, end_date: date):
        self.group_id = group_id
        self.start_date = start_date
        self.end_date = end_date
