# Guided personal review: Week 6

Review targets: streak PR #1 at `1b05bfb` and validation PR #2 at `e1528ee`.
This guide explains real code and tests. It is not evidence that the student has
reviewed them. Record the student's own response separately after it arrives.

## Streak: PR #1

[PR and diff](https://github.com/Rxd3/week-06-habit-tracker/pull/1/files)

The new route first checks that the habit exists (404 otherwise), then fetches
only that habit's check-ins using bound SQL parameters. It parses dates, skips
malformed/noncanonical/future legacy rows, and uses a set so duplicates count
once. It walks backward from today until the first gap. Without today's
check-in the answer is zero. `current_day()` uses the server's date; tests freeze
it for repeatable results. Loading all history is a documented small-app tradeoff.

CodeRabbit caught an actual mismatch: POST accepted `20261201`, while the streak
ignored it. The final branch rejects such input with 422 using the same strict
validator as PR #2. The compatibility advisory is intentional: the chosen API
accepts canonical YYYY-MM-DD dates, rather than silently normalizing other forms.

[Original finding](https://github.com/Rxd3/week-06-habit-tracker/pull/1#pullrequestreview-6127065424)
and [final follow-up](https://github.com/Rxd3/week-06-habit-tracker/pull/1#pullrequestreview-6127114095).

Tests cover empty/today-missing history, runs and gaps, duplicates, future and
bad legacy dates, 404, habit isolation, leap day/year boundaries, rejected
compact/week-date writes, and successful canonical writes that count. The final
branch has 19 passing tests. Full application and test changes follow.


```diff
diff --git a/main.py b/main.py
index a51566f..ca8d44d 100644
--- a/main.py
+++ b/main.py
@@ -12,10 +12,11 @@ Test:
 
 import sqlite3
 from contextlib import closing
+from datetime import date
 from pathlib import Path
 
 from fastapi import FastAPI, HTTPException
-from pydantic import BaseModel
+from pydantic import BaseModel, StrictStr, field_validator
 
 DB_PATH = Path(__file__).parent / "habits.db"
 
@@ -51,7 +52,19 @@ class HabitIn(BaseModel):
 
 
 class CheckinIn(BaseModel):
-    day: str  # ISO date, e.g. "2026-09-22"
+    day: StrictStr  # ISO date, e.g. "2026-09-22"
+
+    @field_validator("day")
+    @classmethod
+    def validate_day(cls, value: str) -> str:
+        message = "Day must be a valid calendar date in YYYY-MM-DD format"
+        try:
+            parsed = date.fromisoformat(value)
+        except ValueError:
+            raise ValueError(message) from None
+        if parsed.isoformat() != value:
+            raise ValueError(message)
+        return value
 
 
 @app.post("/habits")
@@ -92,3 +105,38 @@ def list_checkins(habit_id: int):
             "SELECT day FROM checkins WHERE habit_id = ? ORDER BY day", (habit_id,)
         ).fetchall()
     return [r["day"] for r in rows]
+
+
+def current_day() -> date:
+    return date.today()
+
+
+@app.get("/habits/{habit_id}/streak")
+def get_streak(habit_id: int):
+    with closing(get_db()) as conn:
+        habit = conn.execute(
+            "SELECT id FROM habits WHERE id = ?", (habit_id,)
+        ).fetchone()
+        if habit is None:
+            raise HTTPException(status_code=404, detail="unknown habit")
+        rows = conn.execute(
+            "SELECT day FROM checkins WHERE habit_id = ?", (habit_id,)
+        ).fetchall()
+
+    today = current_day()
+    checked_days = set()
+    for row in rows:
+        try:
+            day = date.fromisoformat(row["day"])
+        except (TypeError, ValueError):
+            continue
+        # Old data may predate validation. Only canonical calendar dates count.
+        if day.isoformat() == row["day"] and day <= today:
+            checked_days.add(day.toordinal())
+
+    streak = 0
+    cursor = today.toordinal()
+    while cursor in checked_days:
+        streak += 1
+        cursor -= 1
+    return {"habit_id": habit_id, "streak": streak}
diff --git a/test_streak.py b/test_streak.py
new file mode 100644
index 0000000..51c9071
--- /dev/null
+++ b/test_streak.py
@@ -0,0 +1,79 @@
+from datetime import date
+
+import pytest
+from fastapi.testclient import TestClient
+
+import main
+
+client = TestClient(main.app)
+
+
+@pytest.fixture(autouse=True)
+def fixed_today(monkeypatch):
+    monkeypatch.setattr(main, "current_day", lambda: date(2026, 3, 1))
+
+
+@pytest.mark.parametrize(
+    ("days", "expected"),
+    [
+        ([], 0),
+        (["2026-02-28", "2026-02-27"], 0),
+        (["2026-03-01"], 1),
+        (["2026-03-01", "2026-02-28", "2026-02-27"], 3),
+        (["2026-03-01", "2026-02-28", "2026-02-26"], 2),
+        (["2026-03-01", "2026-03-01", "2026-02-28"], 2),
+        (["2026-03-02", "2026-03-03"], 0),
+        (["2026-03-02", "2026-03-01", "2026-02-28"], 2),
+        (
+            [
+                "2026-03-01",
+                "bad-date",
+                "2026-02-30",
+                "20260228",
+                "2026-W09-6",
+                "2026-02-28T00:00:00",
+                " 2026-02-28",
+                "",
+            ],
+            1,
+        ),
+    ],
+)
+def test_streak(days, expected):
+    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]
+    # Insert directly to cover malformed legacy records after validation is added.
+    with main.get_db() as conn:
+        conn.executemany(
+            "INSERT INTO checkins (habit_id, day) VALUES (?, ?)",
+            [(habit_id, day) for day in days],
+        )
+    response = client.get(f"/habits/{habit_id}/streak")
+    assert response.status_code == 200
+    assert response.json() == {"habit_id": habit_id, "streak": expected}
+
+
+def test_streak_unknown_habit():
+    response = client.get("/habits/99999/streak")
+    assert response.status_code == 404
+    assert response.json() == {"detail": "unknown habit"}
+
+
+def test_streak_does_not_count_another_habit():
+    first = client.post("/habits", json={"name": "Read"}).json()["id"]
+    second = client.post("/habits", json={"name": "Run"}).json()["id"]
+    client.post(f"/habits/{first}/checkin", json={"day": "2026-03-01"})
+    client.post(f"/habits/{second}/checkin", json={"day": "2026-02-28"})
+    assert client.get(f"/habits/{first}/streak").json()["streak"] == 1
+    assert client.get(f"/habits/{second}/streak").json()["streak"] == 0
+
+
+def test_streak_crosses_leap_day_and_year_boundary(monkeypatch):
+    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]
+    for today, days in [
+        (date(2024, 3, 1), ["2024-03-01", "2024-02-29", "2024-02-28"]),
+        (date(2026, 1, 1), ["2026-01-01", "2025-12-31", "2025-12-30"]),
+    ]:
+        monkeypatch.setattr(main, "current_day", lambda: today)
+        for day in days:
+            client.post(f"/habits/{habit_id}/checkin", json={"day": day})
+        assert client.get(f"/habits/{habit_id}/streak").json()["streak"] == 3
diff --git a/test_streak_contract.py b/test_streak_contract.py
new file mode 100644
index 0000000..3113cec
--- /dev/null
+++ b/test_streak_contract.py
@@ -0,0 +1,30 @@
+"""Regression for CodeRabbit's accepted-but-uncounted date finding."""
+
+from datetime import date
+
+import pytest
+from fastapi.testclient import TestClient
+
+import main
+
+client = TestClient(main.app)
+
+
+@pytest.mark.parametrize("day", ["20261201", "2026-W49-2", "not-a-date"])
+def test_checkin_rejects_days_the_streak_cannot_count(day):
+    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]
+    response = client.post(f"/habits/{habit_id}/checkin", json={"day": day})
+    assert response.status_code == 422
+    assert "YYYY-MM-DD" in response.json()["detail"][0]["msg"]
+    assert client.get(f"/habits/{habit_id}/checkins").json() == []
+
+
+def test_successful_today_checkin_contributes_to_streak(monkeypatch):
+    monkeypatch.setattr(main, "current_day", lambda: date(2026, 12, 1))
+    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]
+    response = client.post(f"/habits/{habit_id}/checkin", json={"day": "2026-12-01"})
+    assert response.status_code == 200
+    assert client.get(f"/habits/{habit_id}/streak").json() == {
+        "habit_id": habit_id,
+        "streak": 1,
+    }
```


## Validation: PR #2

[PR and diff](https://github.com/Rxd3/week-06-habit-tracker/pull/2/files)

Names are stripped at the edges and rejected if blank. Internal whitespace and
Unicode remain intact. Date input must be a string; parsing rejects impossible
calendar dates, and equality with `isoformat()` rejects compact dates, week
dates, timestamps and surrounding whitespace. Valid future dates remain allowed
because the task does not ban them. Invalid writes return 422 before the route
can modify the database. Default messages cover missing fields/wrong types.

The 55 passing tests check blank/Unicode/type cases, trimmed persistence,
leap-year boundaries, impossible and noncanonical dates, rejected writes, valid
date extremes/future dates, missing fields and unchanged 404 behavior.

[CodeRabbit's actual review](https://github.com/Rxd3/week-06-habit-tracker/pull/2#issuecomment-7304442264)
reported no actionable defect and noted that validation is not authorization.
No defect needs to be invented for the comparison. Full changes follow.


```diff
diff --git a/main.py b/main.py
index a51566f..c63eec4 100644
--- a/main.py
+++ b/main.py
@@ -12,10 +12,11 @@ Test:
 
 import sqlite3
 from contextlib import closing
+from datetime import date
 from pathlib import Path
 
 from fastapi import FastAPI, HTTPException
-from pydantic import BaseModel
+from pydantic import BaseModel, StrictStr, field_validator
 
 DB_PATH = Path(__file__).parent / "habits.db"
 
@@ -49,9 +50,29 @@ init_db()
 class HabitIn(BaseModel):
     name: str
 
+    @field_validator("name")
+    @classmethod
+    def validate_name(cls, value: str) -> str:
+        value = value.strip()
+        if not value:
+            raise ValueError("Habit name must not be blank")
+        return value
+
 
 class CheckinIn(BaseModel):
-    day: str  # ISO date, e.g. "2026-09-22"
+    day: StrictStr  # ISO date, e.g. "2026-09-22"
+
+    @field_validator("day")
+    @classmethod
+    def validate_day(cls, value: str) -> str:
+        message = "Day must be a valid calendar date in YYYY-MM-DD format"
+        try:
+            parsed = date.fromisoformat(value)
+        except ValueError:
+            raise ValueError(message) from None
+        if parsed.isoformat() != value:
+            raise ValueError(message)
+        return value
 
 
 @app.post("/habits")
diff --git a/test_validation.py b/test_validation.py
new file mode 100644
index 0000000..be69004
--- /dev/null
+++ b/test_validation.py
@@ -0,0 +1,119 @@
+import pytest
+from fastapi.testclient import TestClient
+
+from main import app
+
+client = TestClient(app)
+
+
+@pytest.mark.parametrize("name", ["", " ", "\t\n\r", "\u2003\u00a0"])
+def test_blank_habit_names_are_rejected(name):
+    response = client.post("/habits", json={"name": name})
+    assert response.status_code == 422
+    error = response.json()["detail"][0]
+    assert error["loc"] == ["body", "name"]
+    assert "must not be blank" in error["msg"]
+    assert client.get("/habits").json() == []
+
+
+@pytest.mark.parametrize("name", [None, 123, True, [], {}])
+def test_nonstring_habit_names_are_rejected(name):
+    response = client.post("/habits", json={"name": name})
+    assert response.status_code == 422
+    assert client.get("/habits").json() == []
+
+
+def test_valid_habit_name_is_trimmed_and_persisted():
+    response = client.post("/habits", json={"name": " \tRead 20 minutes\n"})
+    assert response.status_code == 200
+    habit = response.json()
+    assert habit["name"] == "Read 20 minutes"
+    assert client.get("/habits").json() == [habit]
+
+
+def test_valid_unicode_habit_name_is_preserved():
+    response = client.post("/habits", json={"name": "قراءة 📚"})
+    assert response.status_code == 200
+    assert response.json()["name"] == "قراءة 📚"
+
+
+@pytest.mark.parametrize(
+    "day",
+    [
+        "",
+        " ",
+        "2026-2-01",
+        "2026-02-1",
+        "20260201",
+        "2026-W05-7",
+        "2026-032",
+        "2026/02/01",
+        "2026-02-29",
+        "1900-02-29",
+        "2024-02-30",
+        "2026-04-31",
+        "2026-00-01",
+        "2026-13-01",
+        "2026-01-00",
+        "2026-01-32",
+        "0000-01-01",
+        "10000-01-01",
+        "2026-02-01T00:00:00",
+        "2026-02-01T00:00:00Z",
+        "2026-02-01 00:00:00",
+        " 2026-02-01",
+        "2026-02-01 ",
+        "2026-02-01\n",
+        "２０２６-０２-０１",
+        None,
+        20260201,
+        1.0,
+        True,
+        [],
+        {},
+    ],
+)
+def test_invalid_checkin_days_are_rejected_without_writing(day):
+    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]
+    response = client.post(f"/habits/{habit_id}/checkin", json={"day": day})
+    assert response.status_code == 422
+    error = response.json()["detail"][0]
+    assert error["loc"] == ["body", "day"]
+    if isinstance(day, str):
+        assert "valid calendar date in YYYY-MM-DD format" in error["msg"]
+    else:
+        assert "valid string" in error["msg"]
+    assert client.get(f"/habits/{habit_id}/checkins").json() == []
+
+
+@pytest.mark.parametrize(
+    "day",
+    [
+        "0001-01-01",
+        "1900-02-28",
+        "2000-02-29",
+        "2024-02-29",
+        "2026-01-01",
+        "2026-12-31",
+        "9999-12-31",
+    ],
+)
+def test_valid_calendar_dates_are_preserved_including_future_dates(day):
+    habit_id = client.post("/habits", json={"name": "Read"}).json()["id"]
+    response = client.post(f"/habits/{habit_id}/checkin", json={"day": day})
+    assert response.status_code == 200
+    assert response.json() == {"habit_id": habit_id, "day": day}
+    assert client.get(f"/habits/{habit_id}/checkins").json() == [day]
+
+
+@pytest.mark.parametrize("endpoint", ["/habits", "/habits/1/checkin"])
+def test_required_fields_cannot_be_omitted(endpoint):
+    response = client.post(endpoint, json={})
+    assert response.status_code == 422
+    assert "required" in response.json()["detail"][0]["msg"].lower()
+
+
+def test_valid_checkin_for_unknown_habit_still_returns_404():
+    response = client.post("/habits/99999/checkin", json={"day": "2026-01-01"})
+    assert response.status_code == 404
+    assert response.json() == {"detail": "unknown habit"}
```


## Student response still required

After inspecting the changes, provide your own observation for each PR, including
whether you agree with the actual CodeRabbit findings, and confirm or edit the
three personal reflection paragraphs supplied in your resume request. No merge
or claim of human review is made until that response is recorded.
