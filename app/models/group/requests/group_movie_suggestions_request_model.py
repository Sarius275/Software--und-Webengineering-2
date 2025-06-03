import uuid


class GroupMovieSuggestionsRequestModel:
    def __init__(self, group_id: uuid):
        self.group_id = group_id
