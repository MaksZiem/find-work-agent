"""Aplikacja FastAPI: trasy i szablony."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, col, func, select

from jobagent import config
from jobagent.app_settings import get_all_settings, set_setting
from jobagent.db import get_session, init_db, make_engine
from jobagent.models import Offer

templates = Jinja2Templates(directory=config.TEMPLATES_DIR)

SessionDep = Annotated[Session, Depends(get_session)]

# Zakładki w nawigacji: (adres, nazwa)
NAV = [
    ("/oferty", "Oferty"),
    ("/firmy", "Firmy"),
    ("/profil", "Profil"),
    ("/benchmark", "Benchmark"),
    ("/ustawienia", "Ustawienia"),
]

# Zakładki, które powstaną w kolejnych etapach.
PLACEHOLDERS = {
    "/firmy": ("Firmy", "Lista firm IT z Google Maps, KRS i stron firm powstanie w etapie 7."),
    "/profil": ("Profil", "Formularz profilu i wywiad z AI powstaną w etapie 3."),
    "/benchmark": ("Benchmark", "Benchmark CV powstanie w etapie 6."),
}


def render(request: Request, template: str, **context) -> HTMLResponse:
    return templates.TemplateResponse(
        request, template, {"nav": NAV, "path": request.url.path, **context}
    )


def create_app(db_path: Path | None = None) -> FastAPI:
    engine = make_engine(db_path or config.DB_PATH)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        init_db(engine)
        yield
        engine.dispose()

    app = FastAPI(title="Find Work Agent", lifespan=lifespan)
    app.state.engine = engine
    app.mount("/static", StaticFiles(directory=config.STATIC_DIR), name="static")

    @app.get("/")
    def home() -> RedirectResponse:
        return RedirectResponse("/oferty")

    @app.get("/oferty", response_class=HTMLResponse)
    def offers(request: Request, session: SessionDep) -> HTMLResponse:
        total = session.exec(select(func.count()).select_from(Offer)).one()
        items = session.exec(
            select(Offer).order_by(col(Offer.first_seen_at).desc()).limit(100)
        ).all()
        return render(request, "offers.html", offers=items, total=total)

    @app.get("/ustawienia", response_class=HTMLResponse)
    def settings_page(request: Request, session: SessionDep, saved: bool = False) -> HTMLResponse:
        return render(request, "settings.html", settings=get_all_settings(session), saved=saved)

    @app.post("/ustawienia")
    def settings_save(
        session: SessionDep,
        cities: Annotated[str, Form()] = "",
        ai_monthly_limit_usd: Annotated[float, Form(ge=0)] = 0.0,
    ) -> RedirectResponse:
        city_list = [c.strip() for c in cities.splitlines() if c.strip()]
        set_setting(session, "cities", city_list)
        set_setting(session, "ai_monthly_limit_usd", ai_monthly_limit_usd)
        return RedirectResponse("/ustawienia?saved=1", status_code=303)

    for path, (title, message) in PLACEHOLDERS.items():
        app.add_api_route(
            path, _placeholder_view(title, message), methods=["GET"], response_class=HTMLResponse
        )

    return app


def _placeholder_view(title: str, message: str):
    def view(request: Request) -> HTMLResponse:
        return render(request, "placeholder.html", title=title, message=message)

    return view
