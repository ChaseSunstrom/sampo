**Verdict:** approve with nits. The diff only changes test code, and I traced the gate path in the code. The acceptance command was not run, so passing is unverified.

## lens: intent
- LOW — plugin/tests/test_lane_brief.py:57-59 — the `real()` docstring says the verify "selects test_real_N", but `python3 -c` ignores the trailing `-k`, so the test checks the gate, not a real run — fix: reword the docstring to say the gate reads the `-k` name and the command prints a canned line — confidence high — siblings: none found (grepped `-k test_real_`)
- LOW — plugin/tests/test_close_gates.py:360-361 — the comment says "a bare `run.py`", but the criterion at line 322 is `run.py test_marked`, a named selection — fix: state the real reason SAMPO_NO_SUITE_SLOT is needed — confidence medium — siblings: none found (grepped SAMPO_NO_SUITE_SLOT)
- LOW — plugin/tests/test_close_gates.py:399 — `{"task": "T-0009"}` only proves "not this task" while the fixture's own id is not T-0009; if fixture numbering reaches it, the own-merge rule fires and the test quietly changes meaning — fix: derive a non-matching id from `tid` — confidence medium — siblings: none found

## lens: adversary
- ok. The diff adds no sink, no subprocess and no env leak: SAMPO_NO_SUITE_SLOT is passed per call, not via os.environ. encode builds its filenames from ints.
- Destructive sinks (louhi.py 2863, 3017, 3022, 3120, 3290, 3343, 3349, 3357, 4338, 5027): none is changed by the diff, and test_lane_brief.py does not call them (its only louhi hits are imports and unrelated tests), so the mechanical link was a name collision. Cleared for temp targets (3022, 3120, 3290, 3349, 3357 use `_copy`/mkdtemp). Not cleared: 2863 and 5027 remove a path built from `s["id"]` under the run folder, so an empty id would remove the run folder. The id comes from louhi.py:522, which I did not read in full. 4338 kills a Popen object, not an int pid. Pre-existing, so out of scope.

## Acceptance criteria
- Met by code trace, not run: the three named groups should pass. `_encodes_change` returns True for real(n) because the encoded commit is after the task's created stamp, `_files_with` finds test_real_n.py at HEAD, and `_TEST_DEF` matches. Not verifiable by running (read-only).

## Implicit decisions
- The gate stays unchanged; fixtures commit a test file instead.
- Encoded commits are dated now+60s.
- real() still prints a canned line, not a test run.
- SAMPO_NO_SUITE_SLOT is set in close() for all cases.
- T-0009 is the non-matching record id.

## Not checked
- Running the acceptance command. The 60s future-dated commit against the gate's stamp comparison in lanes.py:6891-6933 (only partly read). Pre-audit: test_proof_red_on_unfixed.py only lines 1-170. The builder's lens pass (none recorded).

**Noticed:**
- The plan has no step naming test_close_gates.py, test_lane_brief.py or test_proof_red_on_unfixed.py (Files vs steps).
- run.py:953 and :1043: SAMPO_NO_SUITE_SLOT is a user-env knob that disables the machine-wide suite lock (pre-existing).
- louhi.py:2863, 5027: an empty s["id"] would remove the run folder (pre-existing).
