import uuid


class GroupAddMovieSuggestionRequestModel:
    def __init__(self, user_id: uuid, group_id: uuid, movie_id: int):
        self.user_id = user_id
        self.group_id = group_id
        self.movie_id = movie_id
