import uuid

from app.models import Group
from app.models.user.responses import UserResponseModel


class GroupResponseModel:
    def __init__(self, group_id: uuid, title: str, creator: UserResponseModel):
        self.group_id = group_id
        self.title = title
        self.creator = creator

    @staticmethod
    def convert(group: Group) -> "GroupResponseModel":
        if not group:
            return None
        return GroupResponseModel(
            group_id=group.group_id,
            title=group.title,
            creator=UserResponseModel.convert(group.creator),
        )
