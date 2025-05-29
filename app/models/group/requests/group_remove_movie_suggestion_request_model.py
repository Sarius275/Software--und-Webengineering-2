import uuid


class GroupRemoveMovieSuggestionRequestModel:
    def __init__(self, group_id: uuid, user_id: uuid, movie_id: int):
        self.group_id = group_id
        self.user_id = user_id
        self.movie_id = movie_id
