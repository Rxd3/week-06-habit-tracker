"""Regression for CodeRabbit's accepted-but-uncounted date finding."""

from datetime import date

import pytest
from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


@pytest.mark.parametrize("day", ["20261201", "2026-W49-2", "not-a-date"])
def test_checkin_rejects_days_the_streak_cannot_count(day):
    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]
    response = client.post(f"/habits/{habit_id}/checkin", json={"day": day})
    assert response.status_code == 422
    assert "YYYY-MM-DD" in response.json()["detail"][0]["msg"]
    assert client.get(f"/habits/{habit_id}/checkins").json() == []


def test_successful_today_checkin_contributes_to_streak(monkeypatch):
    monkeypatch.setattr(main, "current_day", lambda: date(2026, 12, 1))
    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]
    response = client.post(f"/habits/{habit_id}/checkin", json={"day": "2026-12-01"})
    assert response.status_code == 200
    assert client.get(f"/habits/{habit_id}/streak").json() == {
        "habit_id": habit_id,
        "streak": 1,
    }
