"""Stała konfiguracja aplikacji: ścieżki i adres serwera.

Ustawienia zmieniane przez użytkownika (miasta, limit AI itp.) są w bazie,
zobacz app_settings.py.
"""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Katalog na bazę, CV i cache. Można go zmienić zmienną środowiskową.
DATA_DIR = Path(os.environ.get("JOBAGENT_DATA_DIR", PROJECT_ROOT / "data"))
DB_PATH = DATA_DIR / "jobagent.db"

HOST = "127.0.0.1"
PORT = int(os.environ.get("JOBAGENT_PORT", "8000"))

PACKAGE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = PACKAGE_DIR / "web" / "templates"
STATIC_DIR = PACKAGE_DIR / "web" / "static"
