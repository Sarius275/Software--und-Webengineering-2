import uuid
from sqlalchemy import Column, String, DateTime
from app.repository import Base


class User(Base):
    __tablename__ = "users"
    user_id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(32), nullable=False)
    email = Column(String(128), nullable=False)
    password = Column(String(512), nullable=False)
    createdAt = Column(DateTime, nullable=False)
