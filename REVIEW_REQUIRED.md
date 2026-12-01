# Student review still needed

These are real implemented PRs, not completed human review evidence:

- [Streak PR #1](https://github.com/Rxd3/week-06-habit-tracker/pull/1)
- [Validation PR #2](https://github.com/Rxd3/week-06-habit-tracker/pull/2)

Read the Files changed tab line by line. Record your own observations here or in
the PR conversation. The agent's annotated diff notes are in `evidence/` and must
not be presented as your manual review.

For streaks, inspect today's definition (server-local calendar), the zero result
without today's check-in, duplicate/legacy dates, 404, and history-query cost.
For validation, inspect whitespace trimming, calendar-date parsing, canonical
format, 422 messages, preservation of future dates, and rejected-write tests.

After CodeRabbit reviews both PRs, compare at least one concrete point per PR:
what you noticed, what CodeRabbit noticed, whether you agree, and why. If both
found no defect, explain the specific behavior you checked and one limit of the
review. Do not invent findings to fill the comparison.

- [ ] Personally reviewed PR #1; actual observations recorded.
- [ ] Personally reviewed PR #2; actual observations recorded.
- [x] Actual CodeRabbit reviews obtained; streak date-contract finding verified and fixed in 1b05bfb.
- [x] Follow-up CodeRabbit check succeeded; intentional compatibility advisory documented.
- [ ] Personal comparison and 3–5 sentence reflection added to `writeup.md`.
- [ ] All checks passed; features merged after the required reviews.
