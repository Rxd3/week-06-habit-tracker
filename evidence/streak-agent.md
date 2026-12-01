# Streak implementation evidence

The exact task received by this feature agent is retained in `streak-one-shot-prompt.txt`.
This feature reuses the starter and the existing isolated database fixture in `conftest.py`.

`GET /habits/{habit_id}/streak` returns `{"habit_id": 1, "streak": 3}` for a
three-day run ending today. Today uses the server's local calendar date through
`current_day()`. No check-in today yields zero; an unknown habit yields 404.
Duplicate days count once. Future dates and malformed legacy records do not count.
No POST validation behavior was changed.

Actual commands, UTC timestamps, output, and exit codes are retained in:

- `streak-black.json`: Black check of `main.py`, `conftest.py`, `test_main.py`, and `test_streak.py`; exit 0.
- `streak-ruff.json`: Ruff check of the repository; exit 0.
- `streak-pytest.json`: full suite; 15 tests passed, exit 0.

Black checks application/test files explicitly; the existing evidence command
recorder is not part of that formatting check. Ruff excludes evidence according
to the existing project configuration.

The suite covers empty history, missing today, one day, consecutive days,
gaps, duplicates, future dates, malformed legacy data, unknown habits,
habit isolation, leap day, and year boundaries. It retains the three starter tests.
Pytest reports one dependency deprecation warning about Starlette TestClient's
use of httpx; it does not fail the suite.

Review concerns for the parent agent: the response shape was unspecified, so it
uses the existing API's `habit_id` convention plus `streak`. The query loads all
check-in dates for the habit; very large histories may need a bounded/indexed
approach. The calendar follows the server's date rather than a user timezone.
These are agent observations, not a claimed human review or external AI PR review.
