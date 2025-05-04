import hashlib

from sqlalchemy import (
    Column,
    String,
    DateTime,
    Date,
    Integer,
    Float,
    Text,
    Table,
    ForeignKey,
    func,
    event,
)
from sqlalchemy.orm import relationship

from app.repositories import Base

movie_genre = Table(
    "movie_genre",
    Base.metadata,
    Column("movie_id", Integer, ForeignKey("movies.id")),
    Column("genre_id", Integer, ForeignKey("genres.id")),
)

streaming_services = Table(
    "movie_streaming",
    Base.metadata,
    Column("movie_id", Integer, ForeignKey("movies.id")),
    Column("streaming_service_id", Integer, ForeignKey("streaming_services.id")),
)


class Genre(Base):
    """ORM Genre Model Class"""

    __tablename__ = "genres"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False, unique=True)


class StreamingServices(Base):
    """ORM Streaming services Class"""

    __tablename__ = "streaming_services"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False, unique=True)


def build_movie_hash(
    movie_id: int,
    title: str,
    description: str,
    poster_path: str,
    vote_average: float,
    streaming_availability: list,
    genres: list,
) -> str:
    """
    methode to generate hash to the movie data

    Args:
        movie_id:
        title:
        description:
        poster_path:
        vote_average:
        streaming_availability:
        genres:
    Returns:
        str
    """

    movie_data = f"{movie_id}{title}{description}{poster_path}{vote_average}{streaming_availability}"
    hash_object = hashlib.sha512(movie_data.encode())
    return hash_object.hexdigest()


class Movie(Base):
    """ORM Movie Model Class"""

    __tablename__ = "movies"
    id = Column(Integer, primary_key=True, autoincrement=False)
    title = Column(String(100), nullable=False)
    searches = Column(Integer, nullable=False, default=0)
    description = Column(Text, nullable=False, default="No description available")
    release_date = Column(Date, nullable=False)
    overview = Column(Text, nullable=False, default="No overview available")
    poster_path = Column(
        String(100), nullable=False
    )  # Maybe add here some default backup when the value is null
    genres = relationship("Genre", secondary=movie_genre, backref="movies")
    runtime = Column(Integer, nullable=False, default=0)
    vote_average = Column(Float, nullable=False, default=0.0)
    streaming_availability = relationship(
        "StreamingServices", secondary=streaming_services, backref="movies"
    )
    last_update = Column(DateTime, nullable=False, default=func.now())
    hash = Column(String(512), nullable=False)


@event.listens_for(Movie, "before_insert")
def generate_movie_hash(target: Movie):
    """Generate the movie hash"""

    target.hash = build_movie_hash(
        target.id,
        target.title,
        target.description,
        target.poster_path,
        target.vote_average,
        target.streaming_availability,
        target.genres,
    )
