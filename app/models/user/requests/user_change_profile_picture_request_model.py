import uuid


class UserChangeProfilePictureRequestModel:
    def __init__(self, user_id: uuid, profile_picture: str):
        self.user_id = user_id
        self.profile_picture = profile_picture
