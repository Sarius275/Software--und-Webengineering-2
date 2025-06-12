import uuid

from app.models import Group
from app.models.user.responses import UserResponseModel


class GroupResponseModel:
    def __init__(
        self,
        group_id: uuid,
        title: str,
        creator: UserResponseModel,
        created_at,
        members: list[UserResponseModel] | None = None,
    ):
        self.group_id = group_id
        self.title = title
        self.creator = creator
        self.created_at = created_at
        self.members = members or []

    @property
    def member_count(self) -> int:
        """Return number of members including creator."""
        return len(self.members)

    @staticmethod
    def convert(group: Group) -> "GroupResponseModel":
        if not group:
            return None
        members = [UserResponseModel.convert(u) for u in group.members]
        # include creator as well if not already in list
        # TODO: Review if relevant
        if group.creator not in group.members:
            members.insert(0, UserResponseModel.convert(group.creator))

        return GroupResponseModel(
            group_id=group.group_id,
            title=group.title,
            creator=UserResponseModel.convert(group.creator),
            created_at=group.created_at,
            members=members,
        )
