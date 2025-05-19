from app.models.user.requests import UserRequestModel
import uuid


class SessionUser(UserRequestModel):
    def __init__(self, user_id: uuid):
        super().__init__(user_id)
        self.voting_points = []
