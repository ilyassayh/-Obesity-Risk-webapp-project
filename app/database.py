from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .settings import settings


# Engine + Session factory
engine = create_engine(settings.DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

# Base class for ORM models
Base = declarative_base()


def get_db():
    """
    FastAPI dependency yielding a SQLAlchemy session.
    Ensures proper close after request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
