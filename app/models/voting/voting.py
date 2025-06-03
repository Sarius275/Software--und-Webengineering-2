import hashlib
import uuid

from sqlalchemy import (
    Column,
    Date,
    ForeignKey,
    func,
    String,
    event,
)
from sqlalchemy.orm import relationship

from app.repositories import Base


def _build_voting_hash(voting_id: uuid, group_id: uuid) -> str:
    voting_data = f"{voting_id}{group_id}"
    hash_object = hashlib.sha512(voting_data.encode())
    return hash_object.hexdigest()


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
