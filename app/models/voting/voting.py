import hashlib
import uuid

from sqlalchemy import (
    Column,
    Date,
    ForeignKey,
    func,
    String,
    Integer,
    Table,
    UniqueConstraint,
    event,
)
from sqlalchemy.orm import relationship

from app.repositories import Base


def _build_voting_hash(voting_id: uuid, group_id: uuid) -> str:
    voting_data = f"{voting_id}{group_id}"
    hash_object = hashlib.sha512(voting_data.encode())
    return hash_object.hexdigest()


voting_movie_nomination = Table(
    "voting_movie_nomination",
    Base.metadata,
    Column("voting_id", String(64), ForeignKey("voting.voting_id")),
    Column("movie_id", Integer, ForeignKey("movies.movie_id")),
    Column("user_id", String(64), ForeignKey("users.user_id")),
    UniqueConstraint(
        "voting_id", "movie_id", "user_id", name="unique_voting_movie_nomination"
    ),
)

user_voting = Table(
    "user_voting",
    Base.metadata,
    Column("voting_id", String(64), ForeignKey("voting.voting_id")),
    Column("user_id", String(64), ForeignKey("users.user_id")),
    Column("movie_id", Integer, ForeignKey("movies.movie_id")),
    Column("vote", Integer, nullable=True),
    UniqueConstraint("voting_id", "user_id", "movie_id", name="unique_user_voting"),
)


class Voting(Base):
    __tablename__ = "voting"

    voting_id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    group_id = Column(String(64), ForeignKey("groups.group_id"), nullable=False)
    hash = Column(String(512), nullable=False)
    start_date = Column(Date, default=func.now())
    end_date = Column(Date, nullable=True)

    group = relationship("Group", back_populates="votings")


@event.listens_for(Voting, "before_insert")
def generate_voting_hash(mapper, connection, target: Voting):
    target.hash = _build_voting_hash(target.voting_id, target.group_id)
