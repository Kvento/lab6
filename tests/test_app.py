from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

import app.database as database
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):

    test_db = tmp_path / "test.db"

    monkeypatch.setattr(
        database,
        "DB_PATH",
        test_db,
    )

    database.init_db()

    with TestClient(app) as client:
        yield client


def test_create_plant(client):

    response = client.post(
        "/api/plants",
        json={
            "name": "Монстера",
            "watering_interval_days": 7,
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Монстера"

    assert data["watering_interval_days"] == 7

    assert data["next_watering"] == (
        date.today() + timedelta(days=7)
    ).isoformat()


def test_invalid_interval(client):

    response = client.post(
        "/api/plants",
        json={
            "name": "Кактус",
            "watering_interval_days": 0,
        },
    )

    assert response.status_code == 422


def test_water_plant(client):

    create_response = client.post(
        "/api/plants",
        json={
            "name": "Фикус",
            "watering_interval_days": 5,
        },
    )

    plant_id = create_response.json()["id"]

    response = client.post(
        f"/api/plants/{plant_id}/water"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["last_watered"] == date.today().isoformat()

    assert data["next_watering"] == (
        date.today() + timedelta(days=5)
    ).isoformat()


def test_delete_plant(client):

    response = client.post(
        "/api/plants",
        json={
            "name": "Бегония",
            "watering_interval_days": 4,
        },
    )

    plant_id = response.json()["id"]

    delete_response = client.delete(
        f"/api/plants/{plant_id}"
    )

    assert delete_response.status_code == 204

    plants = client.get("/api/plants").json()

    assert plants == []
