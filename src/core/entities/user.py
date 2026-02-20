from sqlalchemy import Column, String
from .base import BaseEntity

class User(BaseEntity):
    __tablename__ = "users"

    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

    def __repr__(self):
        return f"<User(username='{self.username}', email='{self.email}')>"