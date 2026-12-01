Adds the missing today-inclusive streak endpoint from `docs/TASKS.md`. A habit with check-ins today and yesterday returns a streak of 2; missing today returns 0. Unknown habits return 404. Duplicate days, future days and malformed legacy data do not inflate the streak.

Implementation: [cfe0fc0](https://github.com/Rxd3/week-06-habit-tracker/commit/cfe0fc0b1cdc02542293372a7af0ef595df604b4). The exact one-shot prompt and real command records are in `evidence/streak-*`.

Validation: Black and Ruff passed; pytest passed 19 tests, including streak edge cases and four date-contract regressions. The isolated combined candidate with validation passed 71 tests. GitHub CI and final CodeRabbit checks pass.

Tradeoffs: server-local date defines today; historical rows are loaded for this small starter; response shape is `{habit_id, streak}` because the task does not prescribe keys. Check-in dates must be canonical YYYY-MM-DD calendar strings; previously accepted compact/week dates now return 422. Student line-by-line review and personal reflection are pending.

Independent review: [1b05bfb](https://github.com/Rxd3/week-06-habit-tracker/commit/1b05bfb09ee68cd1cecd3a9fb05cbef303812781) fixes CodeRabbit's accepted-but-uncounted compact-date finding. [The final review](https://github.com/Rxd3/week-06-habit-tracker/pull/1#pullrequestreview-6127114095) notes only the intentional compatibility tradeoff described above. Actual reviews, response and command records are retained in `evidence/`.

The PR stays open until the student's required personal review and reflection are recorded.
