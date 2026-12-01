from datetime import date

import pytest
from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def fixed_today(monkeypatch):
    monkeypatch.setattr(main, "current_day", lambda: date(2026, 3, 1))


@pytest.mark.parametrize(
    ("days", "expected"),
    [
        ([], 0),
        (["2026-02-28", "2026-02-27"], 0),
        (["2026-03-01"], 1),
        (["2026-03-01", "2026-02-28", "2026-02-27"], 3),
        (["2026-03-01", "2026-02-28", "2026-02-26"], 2),
        (["2026-03-01", "2026-03-01", "2026-02-28"], 2),
        (["2026-03-02", "2026-03-03"], 0),
        (["2026-03-02", "2026-03-01", "2026-02-28"], 2),
        (
            [
                "2026-03-01",
                "bad-date",
                "2026-02-30",
                "20260228",
                "2026-W09-6",
                "2026-02-28T00:00:00",
                " 2026-02-28",
                "",
            ],
            1,
        ),
    ],
)
def test_streak(days, expected):
    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]
    # Insert directly to cover malformed legacy records after validation is added.
    with main.get_db() as conn:
        conn.executemany(
            "INSERT INTO checkins (habit_id, day) VALUES (?, ?)",
            [(habit_id, day) for day in days],
        )
    response = client.get(f"/habits/{habit_id}/streak")
    assert response.status_code == 200
    assert response.json() == {"habit_id": habit_id, "streak": expected}


def test_streak_unknown_habit():
    response = client.get("/habits/99999/streak")
    assert response.status_code == 404
    assert response.json() == {"detail": "unknown habit"}


def test_streak_does_not_count_another_habit():
    first = client.post("/habits", json={"name": "Read"}).json()["id"]
    second = client.post("/habits", json={"name": "Run"}).json()["id"]
    client.post(f"/habits/{first}/checkin", json={"day": "2026-03-01"})
    client.post(f"/habits/{second}/checkin", json={"day": "2026-02-28"})
    assert client.get(f"/habits/{first}/streak").json()["streak"] == 1
    assert client.get(f"/habits/{second}/streak").json()["streak"] == 0


def test_streak_crosses_leap_day_and_year_boundary(monkeypatch):
    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]
    for today, days in [
        (date(2024, 3, 1), ["2024-03-01", "2024-02-29", "2024-02-28"]),
        (date(2026, 1, 1), ["2026-01-01", "2025-12-31", "2025-12-30"]),
    ]:
        monkeypatch.setattr(main, "current_day", lambda: today)
        for day in days:
            client.post(f"/habits/{habit_id}/checkin", json={"day": day})
        assert client.get(f"/habits/{habit_id}/streak").json()["streak"] == 3
