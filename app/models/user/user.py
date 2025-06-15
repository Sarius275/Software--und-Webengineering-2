import uuid

from flask_bcrypt import generate_password_hash
from sqlalchemy import Column, String, DateTime, func, event
from sqlalchemy.orm import relationship

from app.models.group.group import group_member
from app.repositories import Base
from app.utils.enums import ProfilePicture


class User(Base):
    """ORM User Model Class"""

    __tablename__ = "users"
    user_id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(32), nullable=False, unique=True)
    email = Column(String(128), nullable=False, unique=True)
    password = Column(String(512), nullable=False)
    profile_picture = Column(
        String(20), nullable=False, default=ProfilePicture.DEFAULT.value
    )
    createdAt = Column(DateTime, nullable=False, default=func.now())

    creator_of_groups = relationship(
        "Group", back_populates="creator", cascade="all, delete-orphan"
    )
    member_of_groups = relationship(
        "Group", secondary=group_member, back_populates="members"
    )

    movie_ratings = relationship(
        "MovieRating", back_populates="user", cascade="all, delete-orphan"
    )

    movie_nominations_in_votings = relationship(
        "Voting",
        secondary="voting_movie_nomination",  # Stellen Sie sicher, dass der Tabellenname korrekt ist
        back_populates="nominators",
    )

    # Votings, in denen dieser Benutzer abgestimmt hat
    votes_in_votings = relationship(
        "Voting",
        secondary="users_voting",  # Stellen Sie sicher, dass der Tabellenname korrekt ist
        back_populates="voters",
    )


@event.listens_for(User, "before_insert")
def hash_password_on_insert(mapper, connection, target):
    target.password = generate_password_hash(target.password).decode("UTF-8")


@event.listens_for(User, "before_update")
def hash_password_on_update(mapper, connection, target):
    if target.password and not target.password.startswith("$2b$"):
        target.password = generate_password_hash(target.password).decode("UTF-8")
