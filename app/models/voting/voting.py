from sqlalchemy import (
    Column,
    DateTime,
    Date,
    Integer,
    ForeignKey,
    func,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.repositories import Base


class Voting(Base):
    __tablename__ = "voting"

    id = Column(Integer, primary_key=True, index=True)
    voting_id = Column(Integer, ForeignKey("group.id"), nullable=False)
    start_date = Column(Date, default=func.now())
    end_date = Column(Date, nullable=True)


class VotingMovieNomination(Base):
    __tablename__ = "nomination"
    voting_id = Column(
        Integer, ForeignKey("voting.id"), primary_key=True, nullable=False
    )
    user_id = Column(
        Integer, ForeignKey("users.user_id"), primary_key=True, nullable=False
    )
    movie_id = Column(
        Integer, ForeignKey("movies.id"), primary_key=True, nullable=False
    )

    user = relationship("User", foreign_keys=[user_id])
    voting = relationship("Voting", back_populates="voting", foreign_keys=[voting_id])
    movie = relationship("Movie", foreign_keys=[movie_id])

    # Composite primary key Constraint
    __table_args__ = (
        UniqueConstraint(
            "user_id", "movie_id", "voting_id", name="unique_user_movie_nomination"
        ),
    )


class UserVoting(Base):
    __tablename__ = "user_voting"
    voting_id = Column(
        Integer, ForeignKey("voting.id"), primary_key=True, nullable=False
    )
    user_id = Column(
        Integer, ForeignKey("users.user_id"), primary_key=True, nullable=False
    )
    movie_id = Column(
        Integer, ForeignKey("movies.id"), primary_key=True, nullable=False
    )
    vote = Column(Integer, nullable=True)
    timestamp = Column(DateTime, default=func.now(), onupdate=func.now())

    user = relationship("User", foreign_keys=[user_id])
    voting = relationship("Voting", foreign_keys=[voting_id])
    movie = relationship("Movie", foreign_keys=[movie_id])

    # Composite primary key Constraint
    __table_args__ = (
        UniqueConstraint(
            "user_id", "movie_id", "voting_id", name="unique_user_movie_voting"
        ),
    )
