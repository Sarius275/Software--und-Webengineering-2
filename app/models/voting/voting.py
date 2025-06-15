import hashlib
import uuid
from datetime import date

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


def _build_voting_hash(
    voting_id: uuid, group_id: uuid, start_date: date, end_date: date
) -> str:
    voting_data = f"{voting_id}{group_id}{start_date}{end_date}"
    hash_object = hashlib.sha512(voting_data.encode())
    return hash_object.hexdigest()


voting_movie_nomination = Table(
    "voting_movie_nomination",
    Base.metadata,
    Column("voting_id", String(64), ForeignKey("voting.voting_id", ondelete="CASCADE")),
    Column("movie_id", Integer, ForeignKey("movies.id", ondelete="CASCADE")),
    Column("user_id", String(64), ForeignKey("users.user_id", ondelete="CASCADE")),
    UniqueConstraint(
        "voting_id", "movie_id", "user_id", name="unique_voting_movie_nomination"
    ),
)

users_voting = Table(
    "users_voting",
    Base.metadata,
    Column("voting_id", String(64), ForeignKey("voting.voting_id", ondelete="CASCADE")),
    Column("user_id", String(64), ForeignKey("users.user_id", ondelete="CASCADE")),
    Column("movie_id", Integer, ForeignKey("movies.id", ondelete="CASCADE")),
    Column("vote", Integer, nullable=True),
    UniqueConstraint("voting_id", "user_id", "movie_id", name="unique_user_voting"),
)


class Voting(Base):
    __tablename__ = "voting"

    voting_id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    group_id = Column(
        String(64), ForeignKey("groups.group_id", ondelete="CASCADE"), nullable=False
    )
    hash = Column(String(512), nullable=False)
    start_date = Column(Date, default=func.now())
    end_date = Column(Date, nullable=True)

    group = relationship("Group", back_populates="votings")

    # Beziehungen zu nominierten Filmen und Benutzern über voting_movie_nomination
    nominated_movies = relationship(
        "Movie",
        secondary=voting_movie_nomination,
        back_populates="nominating_votings",
        viewonly=True,  # Empfohlen, wenn die Zwischentabelle zusätzliche Spalten hat, die nicht direkt verwaltet werden
    )

    nominators = relationship(
        "User",
        secondary=voting_movie_nomination,
        back_populates="movie_nominations_in_votings",
        viewonly=True,  # Empfohlen, da user_id Teil des Schlüssels in der Zwischentabelle ist
    )

    # Beziehungen zu Benutzern, die abgestimmt haben, und Filmen, für die abgestimmt wurde, über users_voting
    voters = relationship(
        "User",
        secondary=users_voting,
        back_populates="votes_in_votings",
        viewonly=True,  # Empfohlen, da die Zwischentabelle 'vote' enthält
    )

    movies_voted_on = relationship(
        "Movie",
        secondary=users_voting,
        back_populates="ballots_in_votings",
        viewonly=True,  # Empfohlen, da die Zwischentabelle 'vote' enthält
    )


@event.listens_for(Voting, "before_insert")
def generate_voting_hash_on_insert(mapper, connection, target: Voting):
    target.hash = _build_voting_hash(
        target.voting_id, target.group_id, target.start_date, target.end_date
    )


@event.listens_for(Voting, "before_update")
def generate_voting_hash_on_update(mapper, connection, target: Voting):
    """Generate the voting hash before updating the voting."""
    target.hash = _build_voting_hash(
        target.voting_id, target.group_id, target.start_date, target.end_date
    )
