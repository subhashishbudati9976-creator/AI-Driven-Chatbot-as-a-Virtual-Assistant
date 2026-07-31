from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings

# SQLite requires check_same_thread=False for FastAPI multi-threading
connect_args = (
    {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
)

# Use StaticPool when using an in-memory SQLite database so that the same
# connection (and therefore the same in-memory database) is reused across
# threads and sessions. Without this, each new connection gets a fresh
# in-memory database which causes "no such table" errors during tests.
use_static_pool = (
    settings.DATABASE_URL == "sqlite:///:memory:" 
    or settings.DATABASE_URL.startswith("sqlite") and ":memory:" in settings.DATABASE_URL
)

if use_static_pool:
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args=connect_args,
        poolclass=StaticPool,
        echo=False,
    )
else:
    engine = create_engine(settings.DATABASE_URL, connect_args=connect_args, echo=False)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI Dependency that provides a transactional database session.
    Closes the session automatically after request completion.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)
