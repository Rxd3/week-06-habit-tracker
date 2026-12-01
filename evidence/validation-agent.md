# Validation implementation evidence

The exact task received is retained in `validation-one-shot-prompt.txt`.
Implementation starts from `b425e32` on `feature/validation` and reuses the starter
and its existing isolated database fixture. No streak changes are included.

Habit names are stripped before validation and persistence. Blank names produce
a field-specific 422 error stating that the habit name must not be blank.
Check-in days require a strict string and a real calendar date whose canonical
representation exactly matches YYYY-MM-DD. Invalid dates, timestamps, alternate
ISO forms, surrounding whitespace, and nonstrings produce 422 responses.
Valid date strings retain their original response/storage representation;
future dates remain accepted. Unknown habits with valid payloads still return 404.

Actual commands, UTC timestamps, output, and exit codes are retained in:

- `validation-black.json`: Black checks `main.py`, `conftest.py`, `test_main.py`, and `test_validation.py`; exit 0.
- `validation-ruff.json`: Ruff checks the repository; exit 0.
- `validation-pytest.json`: full suite, 55 tests passed; exit 0.

Black covers application and test sources explicitly. The existing evidence
recorder is outside that formatting command; Ruff excludes evidence according
to the existing configuration. Pytest reports one dependency deprecation warning
about Starlette TestClient's use of httpx, without failing tests.

The 52 new cases cover name whitespace and type boundaries, trimming and Unicode
preservation, date shapes, impossible dates, leap years including century rules,
year limits, timestamps, whitespace, nonstrings, required fields, future dates,
storage behavior, and unknown habits. All three starter tests remain passing.

Review concerns for the parent agent: name trimming changes the stored value as
explicitly requested. Pydantic handles type/missing-field errors using its standard
422 shape, while custom messages identify blank names and malformed date strings.
No external reviewer or human review result is claimed here.
