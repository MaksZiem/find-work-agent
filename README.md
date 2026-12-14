# Find Work Agent

Osobisty asystent szukania pracy w IT. Założenia: [zamysl-projektu.md](zamysl-projektu.md), postęp prac: [PLAN.md](PLAN.md).

## Instalacja (raz)

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

## Uruchomienie

```bash
.venv/bin/jobagent
```

Aplikacja startuje pod adresem http://127.0.0.1:8000 i otwiera przeglądarkę. Ctrl+C kończy.

Opcje: `--port 8001` (inny port), `--no-browser` (bez otwierania przeglądarki).

Dane (baza SQLite, CV) są w katalogu `data/`, który nie trafia do gita.

## Testy

```bash
.venv/bin/pytest
```
