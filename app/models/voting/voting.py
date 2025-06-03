import uuid

from sqlalchemy import (
    Column,
    Date,
    ForeignKey,
    func,
    String,
)
from sqlalchemy.orm import relationship

from app.repositories import Base


class Voting(Base):
    __tablename__ = "voting"

    voting_id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    group_id = Column(String(64), ForeignKey("groups.group_id"), nullable=False)
    start_date = Column(Date, default=func.now())
    end_date = Column(Date, nullable=True)

    group = relationship("Group", back_populates="votings")
