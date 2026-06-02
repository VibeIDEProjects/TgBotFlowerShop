from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import get_settings

settings = get_settings()

connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI dependency: отдаёт сессию и гарантированно её закрывает."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    # Импорт моделей, чтобы они зарегистрировались в metadata
    from . import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
