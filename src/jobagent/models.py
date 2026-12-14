"""Modele danych.

Na etapie 1 są tu tylko podstawowe tabele. Pola ofert zostaną dopracowane
w etapie 2, gdy będzie wiadomo, co dokładnie zwracają portale.
"""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import JSON, UniqueConstraint
from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Company(SQLModel, table=True):
    """Firma. Kluczem łączącym dane z różnych źródeł jest NIP."""

    id: int | None = Field(default=None, primary_key=True)
    name: str
    normalized_name: str = Field(index=True)
    nip: str | None = Field(default=None, unique=True, index=True)
    krs: str | None = None
    website: str | None = None
    created_at: datetime = Field(default_factory=utcnow)


class Offer(SQLModel, table=True):
    """Oferta pracy po deduplikacji; może mieć kilka źródeł (OfferSource)."""

    id: int | None = Field(default=None, primary_key=True)
    title: str
    company_name: str
    company_id: int | None = Field(default=None, foreign_key="company.id", index=True)
    seniority: str | None = None
    work_mode: str | None = None  # stacjonarnie / hybrydowo / zdalnie
    locations: list[str] = Field(default_factory=list, sa_type=JSON)
    required_skills: list[str] = Field(default_factory=list, sa_type=JSON)
    nice_to_have_skills: list[str] = Field(default_factory=list, sa_type=JSON)
    # Lista widełek, np. {"contract": "b2b", "min": 20000, "max": 26000,
    # "currency": "PLN", "period": "month", "gross": False}
    salaries: list[dict[str, Any]] = Field(default_factory=list, sa_type=JSON)
    language: str | None = None  # język ogłoszenia: pl / en
    description: str | None = None
    apply_url: str | None = None
    published_at: datetime | None = None
    first_seen_at: datetime = Field(default_factory=utcnow)
    last_seen_at: datetime = Field(default_factory=utcnow)
    status: str = "nowa"


class OfferSource(SQLModel, table=True):
    """Wystąpienie oferty na konkretnym portalu."""

    __table_args__ = (UniqueConstraint("source", "external_id"),)

    id: int | None = Field(default=None, primary_key=True)
    offer_id: int = Field(foreign_key="offer.id", index=True)
    source: str  # np. justjoin, nofluffjobs
    external_id: str
    url: str
    fetched_at: datetime = Field(default_factory=utcnow)


class Setting(SQLModel, table=True):
    """Ustawienie użytkownika; wartość zapisana jako JSON."""

    key: str = Field(primary_key=True)
    value: Any = Field(sa_type=JSON)
