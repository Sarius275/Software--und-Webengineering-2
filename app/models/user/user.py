import uuid

from flask_bcrypt import generate_password_hash
from sqlalchemy import Column, String, DateTime, func, event

from app.repositories import Base


class User(Base):
    """ORM User Model Class"""

    __tablename__ = "users"
    user_id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(32), nullable=False, unique=True)
    email = Column(String(128), nullable=False, unique=True)
    password = Column(String(512), nullable=False)
    createdAt = Column(DateTime, nullable=False, default=func.now())


@event.listens_for(User, "before_insert")
def hash_password(mapper, connection, target):
    target.password = generate_password_hash(target.password).decode("UTF-8")
