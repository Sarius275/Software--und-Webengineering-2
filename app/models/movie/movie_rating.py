from sqlalchemy import (
    Column,
    String,
    DateTime,
    Integer,
    Boolean,
    ForeignKey,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from app.repositories import Base


class MovieRating(Base):
    """ORM Movie Rating Model Class"""

    __tablename__ = "movie_ratings"
    user_id = Column(String(64), ForeignKey("users.user_id"), primary_key=True)
    movie_id = Column(Integer, ForeignKey("movies.id"), primary_key=True)
    rating = Column(Boolean, nullable=False)  # True for like, False for dislike
    timestamp = Column(
        DateTime, nullable=False, default=func.now(), onupdate=func.now()
    )

    # Define relationships with string references to avoid circular imports
    user = relationship(
        "app.models.user.user.User",
        back_populates="movie_ratings",
        foreign_keys=[user_id],
    )
    movie = relationship(
        "app.models.movie.movie.Movie",
        back_populates="user_ratings",
        foreign_keys=[movie_id],
    )

    # Composite primary key Constraint
    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="unique_user_movie_rating"),
    )
