**Verdict: changes needed.** Two gate paths in `lanes.py` look fail-open when the lane dir or base is missing, and one hold can stick forever. No tests were run, and the adversary lens did not clear the Destructive sinks.

## lens: intent: changes needed
- MEDIUM — plugin/lib/sampo/cli.py (heredoc hint, not in diff) — T-5537's `cat > .fm-scratch/... <<EOF` PreToolUse hint pointing to Write is not in the diff and has no AC — add the hint or record the split to a new task — confidence PLAUSIBLE (not checked against hooks.py) — siblings: none found (not grepped)

## lens: adversary: changes needed
- MEDIUM — plugin/lib/sampo/lanes.py:8591-8592 — `_security_reason` returns "" (not a security lane) when the lane dir is missing or base/tip is empty, so `_security_hold` passes. Repro: a SECURITY lane whose `lane` path was removed, then `_review_hold(b, tip)` with no stamp gives "" if the type check does not fire first — fix: when the type is SECURITY, hold regardless of path; never return "" on a missing path — confidence PLAUSIBLE (type-check order not confirmed) — siblings: lanes.py:8619-8621, lanes.py:8553-8554
- Destructive sinks: not cleared (see Not checked).

## lens: edge: changes needed
- MEDIUM — plugin/lib/sampo/lanes.py:8553-8554 — `if tip in (accepted_tip, reviewed_tip): return ""` runs before the running check; a stamp from an earlier review releases a lane whose review is running at the same tip — fix: check `running` before the stamp release — confidence PLAUSIBLE — siblings: train.py:7829-7867 (stamp writer)
- LOW — plugin/lib/sampo/lanes.py:8593, 8603 — unresolvable base says "run it again", which is wrong because re-running cannot fix a bad base — fix: name the base as the cause — confidence CONFIRMED — siblings: none found (not grepped)

## lens: operator: changes needed
- MEDIUM — plugin/lib/sampo/lanes.py:8555-8578 and serve.py:2571 — an aborted review that never writes a verdict keeps `_review_running` true (mtime newer than `builder_returned`), so the lane is held forever. Repro: a pilot killed after touching `audits/ID.review.md` — fix: add a staleness bound on the review file mtime — confidence PLAUSIBLE — siblings: lanes.py:3909 (same hold, no memo)
- LOW — plugin/lib/sampo/serve.py:2571, lanes.py:3909 — `review_hold` runs two uncached `git diff` calls per lane per use; the brief has no NUMBERS line, so the cost is unmeasured — fix: record a NUMBERS line, or memo at these call sites — confidence PLAUSIBLE — siblings: train.py:1502 (memoized)

## lens: maintainer: ok
- LOW — plugin/lib/sampo/lanes.py:8570-8572 — `_review_running` ignores `_builder_returned` (the T-4661 stale-mark rule) and the S tier, so it is inconsistent with `finished_lanes` — fix: use `lanes._builder_returned` — confidence PLAUSIBLE — siblings: core.py finished_lanes (already fixed)

**Acceptance criteria** (by code reading; no test was run)
- T-5537 UnknownVerbHints: met by code (cli.py choices include "list"; FOLDED and FLAG_HINTS entries added; concerns.py:1583 maps list to open). Not verified by running.
- T-5540 FinishedLanesRelaunch: met by code (core.py finished_lanes uses `_lanes._builder_returned`). Not verified by running.
- T-5757 ReviewBeforeLand: partly met; the hold exists, but the lanes.py:8553 stamp order and the aborted-review hold are open. Not verified by running.
- T-6537 SecurityLandGate: partly met; the adversary-only self audit is rejected and a missing tree is held, but the path-missing fail-open (above) is open. Not verified by running.

**Implicit decisions**
- A running review is detected by `audits/ID.review.md` mtime newer than `builder_returned`, with no process probe.
- A lane whose review is owed stays held; "review owed" landing is not used.
- Unreadable lane or tree fails closed, except the missing-path case above.
- A base starting with "-" is treated as unreadable and never passed to git.
- `review_hold` memo is 30 s (REVIEW_MEMO_S).
- `concerns list` is an alias for `open`.

**Not checked**
- Did not run any verify commands (read-only).
- Destructive sinks (pilotsig.py:286/306/309, release.py:711/1999/2326) were not cleared for stub/Mock pids.
- Siblings for the `os.path.isdir` guard pattern were not grepped.
- Serve loop frequency for finding serve.py:2571 is unconfirmed.
- Checklists file and past-findings classes were not systematically compared.

**Noticed:**
- Serve-loop cost of `review_hold` should get a NUMBERS line.
- The heredoc PreToolUse hint from T-5537 needs its own task if it is out of scope.
