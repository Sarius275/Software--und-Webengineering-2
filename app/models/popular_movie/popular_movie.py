from sqlalchemy import Column, Integer, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship

from app.repositories import Base


class PopularMovie(Base):
    __tablename__ = "popular_movies"

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"), nullable=False)
    last_updated = Column(DateTime, default=func.now())

    movie = relationship("Movie")
