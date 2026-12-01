# Week 6: AI Code Review and Testing

Repository: https://github.com/Rxd3/week-06-habit-tracker

## Source, baseline and guardrails

The official Habit Tracker starter was reused from course commit
`2f802da97ea14f98847c8792a301ed9071e321af`. The original suite passed all
three tests before implementation. `6ad874e` is the starter/evidence baseline;
`b425e32` applies consistent Black formatting before the feature branches.

Python 3.12.4 was reused. The complete environment is pinned in
`requirements-lock.txt`; Black 26.10.1 and Ruff 0.17.6 are explicit development
pins. `pyproject.toml` defines the target Python version, lint selection, line
length and strict Pytest options. `conftest.py` gives each test its own temporary
database so previous runs cannot change results.

```powershell
uv venv --python 3.12
uv pip sync --python .venv/Scripts/python.exe requirements-lock.txt
.venv/Scripts/python.exe -m black --check .
.venv/Scripts/python.exe -m ruff check .
.venv/Scripts/python.exe -m pytest -q
```

The recursive Black command works in PowerShell and CI; archived evidence
scripts and the virtual environment are excluded. GitHub Actions uses Python 3.12.
Black rejects formatting drift; Ruff catches selected syntax/import/name errors;
Pytest checks asserted behavior. They do not establish product correctness or
replace a reviewer.

A temporary test containing `assert False, "intentional guardrail probe"` really
failed with exit **1**, then was removed. The restored original suite passed
with exit **0**. Actual commands/output are in `evidence/deliberate-failure.json`
and `restored-tests.json`; the deliberately failing test was not committed.

## Features and pull requests

| Task | PR | Initial implementation | Actual one-shot branch checks |
| --- | --- | --- | --- |
| Today-inclusive streak | [#1](https://github.com/Rxd3/week-06-habit-tracker/pull/1) | [cfe0fc0](https://github.com/Rxd3/week-06-habit-tracker/commit/cfe0fc0b1cdc02542293372a7af0ef595df604b4) | Black/Ruff pass; 15 tests pass |
| Habit/date validation | [#2](https://github.com/Rxd3/week-06-habit-tracker/pull/2) | [d389fc7](https://github.com/Rxd3/week-06-habit-tracker/commit/d389fc790a60a815837efef5155b22fea691def5) | Black/Ruff pass; 55 tests pass |

Each task received a separate one-shot agent prompt in its own branch/worktree.
Exact prompts, real commands, outputs and timestamps are retained under
`evidence/streak-*` and `evidence/validation-*`. PR descriptions explain the
problem, approach, tests, commit and tradeoffs. CI was inherited from main after
the implementation commits. The installed TestClient emits an upstream httpx
deprecation warning; recorded tests pass despite that warning.

Streak counts distinct consecutive calendar days ending today; without a
check-in today it returns zero. Unknown habits return 404. Future and malformed
legacy values do not inflate it. Validation trims names, rejects blank names,
and requires canonical valid YYYY-MM-DD check-in strings with clear 422 errors.
It permits valid future dates, as the task does not prohibit them.

## Diff review and independent AI reviewer

The coordinator inspected both code/test diffs and saved per-added-line
annotations in `evidence/streak-line-review.csv` and
`validation-line-review.csv`, with substantive concerns in `diff-review.md`.
Those notes are coding-agent review, **not my personal manual review**.
The student worksheet is `REVIEW_REQUIRED.md`.

CodeRabbit is the independent reviewer. After the user enabled it, both PRs
received actual completed review summaries stating that no actionable comments
were generated. There were no inline findings to fix. This is not a claim that
the code has no possible defects. The actual comments are visible here:

- [Streak review](https://github.com/Rxd3/week-06-habit-tracker/pull/1#issuecomment-7304442624)
- [Validation review](https://github.com/Rxd3/week-06-habit-tracker/pull/2#issuecomment-7304442264)

Snapshots and separate inline-comment/review API records are in `evidence/`.
CodeRabbit used top-level review comments; an empty GitHub submitted-review
array does not mean the visible bot summaries are absent. Signed sharing-link
tokens in snapshots are redacted; the actual review wording is retained.
The base-only guardrail/documentation update triggered a further incremental
review; current head/check metadata is included in the latest snapshots.

As an agent-to-agent comparison, the coordinator noted server-local dates and
full-history query cost for streaks. CodeRabbit summarized unknown-habit,
duplicate/future/malformed-date behavior and its test coverage, with minimal
merge risk and a separate medium architecture rating based on changed source
areas; it did not request a code change. For validation, both agent reviews
recognized trimming and 422 rejection as intentional API changes. CodeRabbit
also explicitly distinguished input validation from authorization. Neither
review reported a concrete functional defect. These are factual comparisons of
the recorded agent outputs, not a substitute for the student's personal review.

## Personal comparison: student input required

**PR #1:** Record what you noticed in your own line-by-line review, what
CodeRabbit actually noticed, one concrete comparison, and whether its advice
was correct. Do not present the coordinator's notes as personal observations.

**PR #2:** Record the same comparison for validation, using actual comment links
and behavior checked. If neither review finds a bug, explain what was checked
and the limits instead of inventing a finding.

## What I learned: student input required

Add 3–5 personal sentences after reviewing the two PRs and CodeRabbit comments.
Explain how guardrails and AI review differed, give a concrete example from
these PRs, and state your own comfort trusting AI reviews.

Features remain unmerged until required independent and personal review are
recorded and final verification passes. No personal review, comparison or
learning experience has been fabricated.
