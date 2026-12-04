**Verdict:** changes needed.

## lens: maintainer
- HIGH — plugin/tests/test_guard.py:7495-7497 — `test_t6002_no_hand_walk_of_a_sampo_verbs_argv_is_allowed` asserts `ShipArgvWalks.ALLOWED` is empty, but ALLOWED (7454-7465) still has nine entries, so the test fails. It also contradicts the logged decision to cut T-6002 to T-10191 — fix: delete the test (or move it to T-10191) and leave ALLOWED as is. Confidence: CONFIRMED (re-read this pass). siblings: none found (grepped `ShipArgvWalks` in this file).

## lens: intent
- MEDIUM — plugin/lib/fmguard.py:399-402 (and the check_bash call site around 11474-11481) — for a merge in a non-lane worktree, the hint says `cd W && git merge` "never from this worktree", but the same `here` predicate (line 399) refuses that merge again when run from the same shell. The user gets advice that still gets refused — fix: name the lane train (`sampo lane merge`) or a `git -C W merge` form that the predicate reads as a worktree target; add a test that runs the hint's own command through check_bash. Confidence: PLAUSIBLE (from prior pass; not re-run). siblings: none found.
- MEDIUM — plugin/lib/sampo/core.py:3193-3194 — the `parent == tmp` branch matches any leaf starting with a CARGO_THROWAWAY_PREFIXES name (e.g. /tmp/sampo-base-mine), so a user's detached worktree directly in the temp folder still gets the gate folder. T-4776's fix only covers the folder-level branch (3197-3198). Fix: apply the same exact-name check (`leaf == prefix` or the `-N` suffix form Sampo actually writes) to the direct branch. Input: `git worktree add --detach /tmp/sampo-base-mine` → cargo_throwaway True. Confidence: CONFIRMED by reading. siblings: none found (grepped `CARGO_THROWAWAY_PREFIXES`, not re-run this pass).
- MEDIUM — plugin/tests/test_guard_diff.py (hand-built Block detail) — no test runs check_bash's hint path at fmguard.py:11477-11481, so the two findings above would pass the suite. Fix: add a test that calls check_bash on the merge command and asserts the advice text it returns.
- LOW — plugin/lib/fmguard.py:7485-7486 — three "run folder" clauses have no `_hint` branch and drop the chain-with-`&&` suffix. Fix: add the branch or the suffix.

## Acceptance criteria
- T-3553/T-3554/T-3682/T-3826: not verifiable (no shell; `test_guard_interp_leftovers.Leftovers` not run). Code paths read, the merge hint is the open gap above.
- T-3835: not verifiable (test-only change, not run).
- T-4776: not met on the direct-temp-folder branch (core.py:3193-3194).
- T-5434: not verifiable (`test_guard_writer_index` not run).

## Implicit decisions
- Prefix match for throwaway worktrees is `startswith`, not exact name.
- The merge hint names the literal folder rather than the lane train.

## Not checked
- Destructive sinks: the two test cleanups (rmtree/remove of computed paths in test_guard.py) not cleared line by line.
- Lane-tree trust anchor for git worktree copies (T-5434), scratch_tree prefix callers, and the Haiku-free test runs.
- Edge, operator and design lenses; no shell to run tests or measure.

Noticed: the T-6002 walks should stay in T-10191 with the ShipArgvWalks allowlist intact; the logged decision names the nine entries.
