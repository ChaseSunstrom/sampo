**Verdict:** approve with nits. The gate change does what the blocked case asks, and the new test fails without it. The MEDIUM below widens a residual the owner accepted for done tasks, so it is their call.

## lens: adversary
- MEDIUM — plugin/lib/sampo/hooks.py:5955 — The gate now opens every blocked task's lane to any session that carries FOREMAN_DRIVE_TASK plus the three pilot env vars (the residual T-6521 documented for done). A blocked task is a halt state, so a lane the user blocked to stop work now accepts edits. test_hooks.py:4404-4406 asserts exit 0 for it; before this diff it was refused. Fix: narrow to blocked tasks the pilot itself stamped (its give-up or recovery mark), or use the pilot-issued token the docstring names. Confidence: CONFIRMED mechanics; severity is the owner's call. Siblings: none in the gate (grepped `_drive_lane_brief`, `headless_pilot`).

## lens: edge
- LOW — plugin/lib/sampo/hooks.py:5945-5948 and :5955 — The docstring says "a runnable task is the lane's active task already", but `planned` is runnable and not active. active_brief (core.py:9835) takes only active/verifying, and the gate takes only done/blocked. A done task reopened to planned (core.py:242) keeps its lane. finished_lanes (core.py:9379) still lists it, so the pilot's fix round is refused with "no active task in lane" (fmguard.py:488), the same symptom T-7309 fixes. Captured and deferred lanes with commits behave the same way. Fix: add "planned" to the accepted set with a test, or correct the docstring. Confidence: PLAUSIBLE (read, not run). Siblings: plugin/lib/sampo/pilotsig.py:946 (stale "the lane's done task" wording).

## lens: intent
- LOW — plugin/tests/test_hooks.py:4362-4416 — The criterion's "active but unfocused" case has no test in DriveTaskLane. By reading, the existing active path (hooks.py:5969) passes it, so `-k DriveTaskLane` does not check it. The criterion's "closed" matches no status (core.py:231 CLOSED is done and dropped, and done is allowed). Fix: add an active-unfocused test and reword "closed" to "dropped". Confidence: CONFIRMED. Siblings: none found.

## lens: maintainer
- LOW — plugin/tests/test_hooks.py:4416 — The refusal loop asserts returncode 2 only. The sibling refusal tests (4424, 4435) also assert "no active task", so a refusal of another kind would pass. Fix: `assertIn("no active task", p.stdout, status)`. Confidence: PLAUSIBLE. Siblings: none found.

Per-lens results:
- self: not run; the brief has no builder LENSES line.
- intent: 1 LOW.
- adversary: 1 MEDIUM.
- edge: 1 LOW.
- operator: ok. One tuple check on a pilot-only branch adds no per-call cost; no install or docs change.
- maintainer: 1 LOW.

**Acceptance criteria**
- Blocked passes: met (test_hooks.py:4401-4407).
- Captured, deferred, bogus, and blocked-but-merged refuse: met (4409-4416). Dropped and landed refuse: met by the existing test at 4460.
- Active but unfocused: not verifiable from the tests; passes by code reading.
- Not run: I did not execute the test runner, since I am read-only.

**Implicit decisions**
- Any blocked reason is accepted for the pilot's session, not only the pilot's own park.
- The accepted set is exactly done and blocked; planned, captured and deferred refuse.
- The session leaves the task's status unchanged.

**Not checked**
- Test execution and timing; the change adds no measurable work, so no performance lens.
- The `_fix_mode` probe (pilotsig `_permission_mode`), which now also sees blocked lanes as writable.
- Checklists beyond their first 250 lines.

**Noticed:**
- core.py:9379: finished_lanes reviews every non-dropped task with a lane, wider than the diff's own account of which statuses the pilot reviews.
- The brief has no builder lens pass (named gap).
