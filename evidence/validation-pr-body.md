Rejects blank habit names and malformed check-in dates as required by `docs/TASKS.md`. Names are trimmed. Dates must be canonical `YYYY-MM-DD` strings and valid calendar dates. Future dates remain accepted because the task does not prohibit them.

Implementation: [d389fc7](https://github.com/Rxd3/week-06-habit-tracker/commit/d389fc790a60a815837efef5155b22fea691def5). The exact one-shot prompt and actual command records are in `evidence/validation-*`.

Validation: Black and Ruff passed; pytest passed 55 tests, including the original three. Cases include whitespace, types, missing values, leap days, impossible dates, timestamps and valid future dates.

Tradeoffs: trimming changes the stored name; duplicates are still permitted; default Pydantic messages handle missing values and type errors. Student line-by-line review and independent CodeRabbit review are pending. This description does not claim human observations.

CodeRabbit review completed with no actionable validation findings. GitHub CI and CodeRabbit checks pass on the current branch. The isolated combined candidate with the streak feature passes 71 tests. Student personal review/reflection remains pending, so this PR is still open.
