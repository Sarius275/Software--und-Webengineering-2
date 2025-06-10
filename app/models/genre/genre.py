from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.models.movie.movie import movie_genre
from app.repositories import Base


class Genre(Base):
    """ORM Genre Model Class"""

    __tablename__ = "genres"
    id = Column(Integer, primary_key=True, autoincrement=False)
    name = Column(String(150), nullable=False, unique=True)

    movies = relationship("Movie", secondary=movie_genre, back_populates="genres")
