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
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.models.group.group import group_movie_suggestions
from app.repositories import Base

movie_genre = Table(
    "movie_genre",
    Base.metadata,
    Column("movie_id", Integer, ForeignKey("movies.id", ondelete="CASCADE")),
    Column("genre_id", Integer, ForeignKey("genres.id", ondelete="CASCADE")),
    UniqueConstraint("movie_id", "genre_id", name="unique_genre_movie"),
)

streaming_providers = Table(
    "movie_streaming",
    Base.metadata,
    Column("movie_id", Integer, ForeignKey("movies.id", ondelete="CASCADE")),
    Column(
        "streaming_provider_id",
        Integer,
        ForeignKey("streaming_providers.provider_id", ondelete="CASCADE"),
    ),
    UniqueConstraint(
        "movie_id", "streaming_provider_id", name="unique_movie_streaming"
    ),
)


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
    Method to generate hash for the movie data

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

    movie_data = f"{movie_id}{title}{description}{poster_path}{vote_average}{streaming_availability}{genres}"
    hash_object = hashlib.sha512(movie_data.encode())
    return hash_object.hexdigest()


class Movie(Base):
    """ORM Movie Model Class"""

    __tablename__ = "movies"
    id = Column(Integer, primary_key=True, autoincrement=False)
    title = Column(String(512), nullable=False)
    description = Column(Text, nullable=False, default="No description available")
    release_date = Column(Date, nullable=False)
    poster_path = Column(String(512))
    genres = relationship(
        "Genre",
        secondary=movie_genre,
        back_populates="movies",
        cascade="all, delete",
        passive_deletes=True,
    )
    runtime = Column(Integer, nullable=False, default=0)
    vote_average = Column(Float, nullable=False, default=0.0)
    streaming_availability = relationship(
        "StreamingProvider",
        secondary=streaming_providers,
        back_populates="movies",
        cascade="all, delete",
        passive_deletes=True,
    )
    last_update = Column(DateTime, nullable=False, default=func.now())
    hash = Column(String(512), nullable=False)

    suggested_in_groups = relationship(
        "Group",
        secondary=group_movie_suggestions,
        back_populates="movie_suggestions",
        overlaps="movie_suggestions",
    )

    user_ratings = relationship(
        "MovieRating",
        back_populates="movie",
        cascade="all, delete-orphan",
    )

    nominating_votings = relationship(
        "Voting",
        secondary="voting_movie_nomination",  # Stellen Sie sicher, dass der Tabellenname korrekt ist
        back_populates="nominated_movies",
    )

    # Votings, in denen für diesen Film abgestimmt wurde
    ballots_in_votings = relationship(
        "Voting",
        secondary="users_voting",  # Stellen Sie sicher, dass der Tabellenname korrekt ist
        back_populates="movies_voted_on",
    )


@event.listens_for(Movie, "before_insert")
def generate_movie_hash_on_insert(mapper, connection, target: Movie):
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


@event.listens_for(Movie, "before_update")
def generate_movie_hash_on_update(mapper, connection, target: Movie):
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
