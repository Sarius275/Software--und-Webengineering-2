from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.models.movie.movie import streaming_services
from app.repositories import Base


class StreamingServices(Base):
    """ORM Streaming services Class"""

    __tablename__ = "streaming_services"
    id = Column(Integer, primary_key=True)
    name = Column(String(150), nullable=False, unique=True)

    movies = relationship(
        "Movie", secondary=streaming_services, back_populates="streaming_availability"
    )
