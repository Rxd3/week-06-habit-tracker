import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("name", ["", " ", "\t\n\r", "\u2003\u00a0"])
def test_blank_habit_names_are_rejected(name):
    response = client.post("/habits", json={"name": name})
    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["loc"] == ["body", "name"]
    assert "must not be blank" in error["msg"]
    assert client.get("/habits").json() == []


@pytest.mark.parametrize("name", [None, 123, True, [], {}])
def test_nonstring_habit_names_are_rejected(name):
    response = client.post("/habits", json={"name": name})
    assert response.status_code == 422
    assert client.get("/habits").json() == []


def test_valid_habit_name_is_trimmed_and_persisted():
    response = client.post("/habits", json={"name": " \tRead 20 minutes\n"})
    assert response.status_code == 200
    habit = response.json()
    assert habit["name"] == "Read 20 minutes"
    assert client.get("/habits").json() == [habit]


def test_valid_unicode_habit_name_is_preserved():
    response = client.post("/habits", json={"name": "قراءة 📚"})
    assert response.status_code == 200
    assert response.json()["name"] == "قراءة 📚"


@pytest.mark.parametrize(
    "day",
    [
        "",
        " ",
        "2026-2-01",
        "2026-02-1",
        "20260201",
        "2026-W05-7",
        "2026-032",
        "2026/02/01",
        "2026-02-29",
        "1900-02-29",
        "2024-02-30",
        "2026-04-31",
        "2026-00-01",
        "2026-13-01",
        "2026-01-00",
        "2026-01-32",
        "0000-01-01",
        "10000-01-01",
        "2026-02-01T00:00:00",
        "2026-02-01T00:00:00Z",
        "2026-02-01 00:00:00",
        " 2026-02-01",
        "2026-02-01 ",
        "2026-02-01\n",
        "２０２６-０２-０１",
        None,
        20260201,
        1.0,
        True,
        [],
        {},
    ],
)
def test_invalid_checkin_days_are_rejected_without_writing(day):
    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]
    response = client.post(f"/habits/{habit_id}/checkin", json={"day": day})
    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["loc"] == ["body", "day"]
    if isinstance(day, str):
        assert "valid calendar date in YYYY-MM-DD format" in error["msg"]
    else:
        assert "valid string" in error["msg"]
    assert client.get(f"/habits/{habit_id}/checkins").json() == []


@pytest.mark.parametrize(
    "day",
    [
        "0001-01-01",
        "1900-02-28",
        "2000-02-29",
        "2024-02-29",
        "2026-01-01",
        "2026-12-31",
        "9999-12-31",
    ],
)
def test_valid_calendar_dates_are_preserved_including_future_dates(day):
    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]
    response = client.post(f"/habits/{habit_id}/checkin", json={"day": day})
    assert response.status_code == 200
    assert response.json() == {"habit_id": habit_id, "day": day}
    assert client.get(f"/habits/{habit_id}/checkins").json() == [day]


@pytest.mark.parametrize("endpoint", ["/habits", "/habits/1/checkin"])
def test_required_fields_cannot_be_omitted(endpoint):
    response = client.post(endpoint, json={})
    assert response.status_code == 422
    assert "required" in response.json()["detail"][0]["msg"].lower()


def test_valid_checkin_for_unknown_habit_still_returns_404():
    response = client.post("/habits/99999/checkin", json={"day": "2026-01-01"})
    assert response.status_code == 404
    assert response.json() == {"detail": "unknown habit"}
