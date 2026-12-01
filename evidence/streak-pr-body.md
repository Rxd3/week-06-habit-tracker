Adds the missing today-inclusive streak endpoint from `docs/TASKS.md`. A habit with check-ins today and yesterday returns a streak of 2; missing today returns 0. Unknown habits return 404. Duplicate days, future days and malformed legacy data do not inflate the streak.

Implementation: [cfe0fc0](https://github.com/Rxd3/week-06-habit-tracker/commit/cfe0fc0b1cdc02542293372a7af0ef595df604b4). The exact one-shot prompt and real command records are in `evidence/streak-*`.

Validation: Black and Ruff passed; pytest passed 15 tests, including 12 new streak cases. Original tests passed before development.

Tradeoffs: server-local date defines today; historical rows are loaded for this small starter; response shape is `{habit_id, streak}` because the task does not prescribe keys. Student line-by-line review and independent CodeRabbit review are pending. This description does not claim human observations.

CodeRabbit follow-up: fixed the accepted-but-uncounted compact-date gap in [1b05bfb](https://github.com/Rxd3/week-06-habit-tracker/commit/1b05bfb09ee68cd1cecd3a9fb05cbef303812781). Check-ins now require canonical calendar-date strings; compact/week/invalid values receive clear 422 responses. Four additional regression cases pass, bringing this branch to 19 tests. A separate combined candidate passes all 71 tests. Black, Ruff, GitHub CI and final CodeRabbit checks pass.

The final reviewer advisory about compatibility is accurate and intentional: previously accepted noncanonical dates are rejected rather than normalized, matching the assignment's strict validation contract. Actual review and response evidence is retained. Student personal review/reflection remains pending, so this PR is still open.
