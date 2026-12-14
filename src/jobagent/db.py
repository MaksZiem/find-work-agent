"""Połączenie z bazą SQLite i tworzenie tabel."""

from collections.abc import Iterator
from pathlib import Path

from fastapi import Request
from sqlalchemy import Engine
from sqlmodel import Session, SQLModel, create_engine

from jobagent import models  # noqa: F401  (rejestruje tabele w metadanych)


def make_engine(db_path: Path) -> Engine:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return create_engine(
        f"sqlite:///{db_path}",
        # Serwer obsługuje zapytania w wielu wątkach; każde ma własną sesję.
        connect_args={"check_same_thread": False},
    )


def init_db(engine: Engine) -> None:
    SQLModel.metadata.create_all(engine)


def get_session(request: Request) -> Iterator[Session]:
    """Zależność FastAPI: sesja bazy na czas jednego zapytania."""
    with Session(request.app.state.engine) as session:
        yield session
