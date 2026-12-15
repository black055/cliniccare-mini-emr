from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """One session per request, always closed afterwards."""
    with SessionLocal() as session:
        yield session


def escape_like(term: str) -> str:
    """Escape LIKE wildcards so user input is matched literally (escape char: \\)."""
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
