from sqlalchemy import Column, Integer
from src.frameworks.dependencies.database import Base

class BaseEntity(Base):
    __abstract__ = True
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)