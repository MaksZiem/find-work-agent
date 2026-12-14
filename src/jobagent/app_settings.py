"""Ustawienia użytkownika zapisane w bazie, z wartościami domyślnymi."""

from typing import Any

from sqlmodel import Session

from jobagent.models import Setting

DEFAULTS: dict[str, Any] = {
    "cities": ["Warszawa"],
    "ai_monthly_limit_usd": 10.0,
}


def get_setting(session: Session, key: str) -> Any:
    row = session.get(Setting, key)
    return row.value if row is not None else DEFAULTS[key]


def get_all_settings(session: Session) -> dict[str, Any]:
    return {key: get_setting(session, key) for key in DEFAULTS}


def set_setting(session: Session, key: str, value: Any) -> None:
    if key not in DEFAULTS:
        raise KeyError(f"Nieznane ustawienie: {key}")
    row = session.get(Setting, key)
    if row is None:
        session.add(Setting(key=key, value=value))
    else:
        row.value = value
        session.add(row)
    session.commit()
