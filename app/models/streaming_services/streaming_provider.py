from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.models.movie.movie import streaming_providers
from app.repositories import Base


class StreamingProvider(Base):
    """ORM Streaming services Class"""

    __tablename__ = "streaming_providers"
    provider_id = Column(Integer, primary_key=True, autoincrement=False)
    provider_name = Column(String(150), nullable=False, unique=True)
    logo_path = Column(String(150), nullable=True)
    display_priority = Column(Integer, nullable=True, default=0)

    movies = relationship(
        "Movie", secondary=streaming_providers, back_populates="streaming_availability"
    )
