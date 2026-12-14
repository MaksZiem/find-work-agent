from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from jobagent.models import Offer
from jobagent.web.app import create_app


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    app = create_app(db_path=tmp_path / "test.db")
    with TestClient(app) as test_client:
        yield test_client


def test_home_redirects_to_offers(client: TestClient) -> None:
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/oferty"


@pytest.mark.parametrize("path", ["/oferty", "/firmy", "/profil", "/benchmark", "/ustawienia"])
def test_every_tab_renders(client: TestClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 200
    assert 'aria-current="page"' in response.text


def test_offers_empty_state(client: TestClient) -> None:
    response = client.get("/oferty")
    assert "W bazie: 0 ofert." in response.text
    assert "Brak ofert." in response.text


def test_offers_list_shows_saved_offer(client: TestClient) -> None:
    with Session(client.app.state.engine) as session:
        session.add(
            Offer(
                title="Python Developer",
                company_name="Acme",
                locations=["Warszawa", "Kraków"],
                work_mode="hybrydowo",
            )
        )
        session.commit()

    response = client.get("/oferty")
    assert "W bazie: 1 ofert." in response.text
    assert "Python Developer" in response.text
    assert "Warszawa, Kraków" in response.text


def test_settings_defaults(client: TestClient) -> None:
    response = client.get("/ustawienia")
    assert "Warszawa" in response.text
    assert 'value="10"' in response.text


def test_settings_save_and_reload(client: TestClient) -> None:
    response = client.post(
        "/ustawienia",
        data={"cities": "Warszawa\n  Kraków \n\n", "ai_monthly_limit_usd": "12.5"},
        follow_redirects=False,
    )
    assert response.status_code == 303

    page = client.get("/ustawienia?saved=1").text
    assert "Zapisano." in page
    assert "Warszawa\nKraków</textarea>" in page
    assert 'value="12.5"' in page


def test_settings_rejects_negative_limit(client: TestClient) -> None:
    response = client.post(
        "/ustawienia", data={"cities": "Warszawa", "ai_monthly_limit_usd": "-5"}
    )
    assert response.status_code == 422
