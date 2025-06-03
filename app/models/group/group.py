import hashlib
import uuid

from sqlalchemy import (
    Column,
    String,
    ForeignKey,
    DateTime,
    func,
    event,
    Table,
    UniqueConstraint,
    Integer,
)
from sqlalchemy.orm import relationship

from app.repositories import Base


def _build_group_hash(group_id: uuid, title: str, creator_id: uuid) -> str:
    group_data = f"{group_id}{title}{creator_id}"
    hash_object = hashlib.sha512(group_data.encode())
    return hash_object.hexdigest()


group_member = Table(
    "group_member",
    Base.metadata,
    Column("group_id", String(64), ForeignKey("groups.group_id")),
    Column("user_id", String(64), ForeignKey("users.user_id")),
    Column("enter_date", DateTime, default=func.now()),
    UniqueConstraint("group_id", "user_id", name="unique_group_member"),
)

group_movie_suggestions = Table(
    "group_movie_suggestions",
    Base.metadata,
    Column("group_id", String(64), ForeignKey("groups.group_id")),
    Column("user_id", String(64), ForeignKey("users.user_id")),
    Column("movie_id", Integer, ForeignKey("movies.id")),
    UniqueConstraint("group_id", "movie_id", name="unique_group_movie"),
)

group_voting = Table(
    "group_voting",
    Base.metadata,
    Column("group_id", String(64), ForeignKey("groups.group_id")),
    Column("voting_id", String(64), ForeignKey("votings.voting_id")),
    UniqueConstraint("group_id", "voting_id", name="unique_group_voting"),
)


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

    creator = relationship("User", back_populates="creator_of_groups")
    members = relationship(
        "User", secondary=group_member, back_populates="member_of_groups"
    )
    movie_suggestions = relationship(
        "Movie", secondary=group_movie_suggestions, back_populates="suggested_in_groups"
    )
    votings = relationship(
        "Voting", back_populates="group", cascade="all, delete-orphan"
    )


@event.listens_for(Group, "before_insert")
def generate_group_hash(mapper, connection, target: Group):
    target.hash = _build_group_hash(target.group_id, target.title, target.creator_id)
