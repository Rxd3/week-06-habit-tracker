# Agent review of both feature diffs

This is the coordinating coding agent's review, not the student's manual review
and not the independent CodeRabbit review. The exact patches and an annotation
for each added code/test line are in `streak.diff`, `validation.diff`, and the two
`*-line-review.csv` files. Line numbers match each feature branch's main.py.

## Streak

- Import/helper: date.today gives server-local time. Freezing current_day makes tests deterministic, but a user-timezone policy remains unspecified.
- main.py:101–112: habit existence checked before querying history; all values are bound, and the context closes the connection. Unknown habit returns the existing 404 style.
- main.py:114–124: parse legacy dates defensively; compare canonical representation; ignore future days; set membership deduplicates check-ins.
- main.py:126–131: count ordinal days from today. No check-in today means zero. A gap stops counting. Integer ordinals avoid subtracting below date.min.
- API shape `{habit_id, streak}` is reasonable but not specified by the assignment; student should inspect consistency.
- The full check-in history is loaded, so cost grows with history. Acceptable for the tiny starter; a production service needs a bounded/indexed query.
- Tests cover empty history, absent today, consecutive days, gap, duplicates, future records, invalid legacy records, another habit, 404, leap day and year boundary.
- Test database connections used as context managers commit/roll back but do not explicitly close; this is a test resource-lifetime improvement worth checking. All recorded runs passed.

## Validation

- main.py:53–60: strip outer whitespace before rejecting blank names, including Unicode whitespace. This intentionally normalizes stored names; inner whitespace remains unchanged.
- main.py:64–77: StrictStr rejects numbers and booleans. Calendar parsing catches impossible dates; roundtrip equality rejects compact/week-date/timestamp/whitespace variants.
- Valid future dates and years 0001/9999 remain permitted because the task only requires valid date syntax. No length/uniqueness policy was invented for names.
- Custom ValueErrors become clear 422 responses through Pydantic. Missing and wrong-type values use standard Pydantic errors.
- Tests inspect field paths, messages, no persisted rejected writes, normalization, Unicode, leap-year boundaries, future dates and unchanged unknown-habit behavior.

No known functional defect was identified in this review. The independent review
may identify additional issues; actual comments and responses must be retained.
The student still needs to inspect every changed line and record personal notes.
