# Follow-up CodeRabbit advisory

The review of `1b05bfb` completed successfully and is visible at:
https://github.com/Rxd3/week-06-habit-tracker/pull/1#pullrequestreview-6127114095

It notes a trivial compatibility advisory: clients sending noncanonical dates
that the baseline accepted will now receive a validation error. This observation
is correct, and the API change is intentional. The original README described
ISO date strings, and the assignment explicitly asks for malformed date
rejection. Canonical YYYY-MM-DD strings remain accepted; compact and week-date
strings receive clear 422 responses. Returning success for a day the streak
cannot count was the actual bug fixed by the previous revision.

No compatibility translation was added: silently normalizing extra formats would
weaken the chosen strict contract and diverge from the separate validation PR.
The tradeoff is documented in the PR, writeup and regression tests. This is an
explained design decision, not an unresolved functional finding. Both CodeRabbit
and CI checks succeeded on the final streak head. The student's personal review
is still pending.
