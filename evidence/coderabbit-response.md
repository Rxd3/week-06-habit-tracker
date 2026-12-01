# Actual CodeRabbit finding and response

CodeRabbit's follow-up review of `da604d8` found that CheckinIn accepted compact
dates such as `20261201` while get_streak deliberately counted only canonical
calendar strings. A successful POST could therefore fail to contribute to a
streak. This is a valid standalone-branch integration issue, even though the
separate validation feature already implements the desired date contract.

The response adds the same strict canonical calendar-date validator to the
streak branch. The validation PR still independently adds habit-name validation
and its comprehensive date validation suite. Using identical date-validator
code keeps the two changes consistent when they are eventually merged.

`test_streak_contract.py` rejects compact, week-date and invalid strings without
writing them, and verifies that a successful canonical check-in today contributes
to the streak. Historical malformed rows remain ignored rather than rewritten.
Actual verification output is retained separately in `coderabbit-fix-*.json`.

The original review is preserved in the PR review snapshots, not replaced by
this response. This finding was caught by the independent reviewer after the
coordinator's first diff review did not identify the write/read contract gap.
