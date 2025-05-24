import hashlib
import uuid

from sqlalchemy import Column, String, ForeignKey, DateTime, func, event
from sqlalchemy.orm import relationship

from app.repositories import Base


def _build_group_hash(group_id: uuid, title: str, creator_id: uuid) -> str:
    group_data = f"{group_id}{title}{creator_id}"
    hash_object = hashlib.sha512(group_data.encode())
    return hash_object.hexdigest()


class Group(Base):
    """ORM Group Model Class"""

    __tablename__ = "groups"
    group_id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(32), nullable=False)
    creator_id = Column(
        String(64), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False
    )
    hash = Column(String(512), nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())

    creator = relationship("User", back_populates="groups")


@event.listens_for(Group, "before_insert")
def generate_group_hash(mapper, connection, target: Group):
    target.hash = _build_group_hash(target.group_id, target.title, target.creator_id)
