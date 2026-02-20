from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from src.frameworks.config.settings import settings
'''
Creates the SQLAlchemy engine using DATABASE_URL from settings
Sets up SessionLocal for creating sessions
Defines Base (all future models will inherit from this)
Creates get_db() — the dependency injection function we'll use in routes later
'''
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()