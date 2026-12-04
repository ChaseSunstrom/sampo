**Verdict: changes needed.** One HIGH finding: the archived-child fix is incomplete, so a big task can still be blocked from closing after tidy archives a landed child. The destructive-sink lines in the tests are cleared.

## lens: intent: changes needed
- HIGH — plugin/lib/sampo/big.py:1557,1568-1570,1599 — `wave_state` builds `by_id` from the live briefs it is given. `kids_of` now returns an archived landed child (via `_have`, big.py:491-497), but `by_id` lacks it, so the child is reported as "its brief is missing" (a problem). `all_landed` (:1599) stays false, and `_open_children` (:1227, which passes no briefs) feeds `task_close` (big.py:1305-1309), which refuses with "child still open". The T-4354 goal (the archived child counts as done work) is only met for `kids_of` and the tree, not for the wave. Fix: in `wave_state`, treat `kid_id in archived_ids(p)` (or a kid from `_have`) as landed, or pass archive-aware briefs from `_open_children`; add a test that calls `wave_state` after `self.archive(kids["c1"])` and expects `landed`. Confidence: high by code reading; not run. The tests at test_big_run.py:625-632 and :648-653 only check `kids_of` and `_kids`, so they miss this. Pre-existing in part (the old record-based `kids_of` had the same `by_id` gap), but this diff claims to fix it. siblings: big.py:1227 (_open_children), core.py:9881 (wave_line caller), lanes.py:6133 (unmet).
- MEDIUM — plugin/tests/test_big_plan.py:570-580 — T-4299 AC `big_tiers_single_source` checks `hasattr` and a regex only. It does not check the other requested duplicates (`_topo`/`_cycles` vs `big.waves`/`_cycle`), and the findings 8 and 10 (`_weak` lint, `covers:` on children) are not addressed in the diff or the AC. Confidence: high. siblings: none found.

## lens: adversary: ok
- Destructive sinks, cleared: test_big_run.py:620 (`os.replace` of `c.find_brief(...).path`) and :644 (`os.remove` of the same kind of path). Both targets come from `find_brief` on the test's own temp project (`self.p`). If `find_brief` returns None, `.path` raises AttributeError before any filesystem call. No Mock or stub reaches these lines, and the ids come from the `big()` fixture, so no `0`, `-1`, `''` or `/` input is reachable.
- Not checked: the `os.sep` check in `bigview._archived` (bigview.py:205-212) was not re-read in this pass.

## lens: edge: changes needed
- LOW — plugin/lib/sampo/big.py:492 — `archived_ids(p)` walks the archive tree on every `_have` call, even when every recorded child is already live. Cost grows with archive size on each `sampo next`. Reproducer: not run; the walk is unconditional by reading. Fix: compute it lazily, only for recorded keys missing from `have`. siblings: core.py:6658 (the walk itself).
- Environment checks by reading: a missing archive dir yields an empty set (os.walk), and `archived_ids` parses no content, so a corrupt brief cannot break it. An empty briefs list sends every recorded child to the archive check, then to `gone`, which wave_state reports as a problem. Both behave as expected.

## Acceptance criteria
- T-4299 (`-k big_tiers_single_source`): met for tiers only. The levelling and cycle duplicates were judged a false premise, not removed (see implicit decisions). The `_weak` and `covers:` sub-items are not met and not in the AC.
- T-4354 (`-k kids_of_reads_have`): met for `kids_of` and the tree. Not met for the wave, which is the observable the user cares about (see the HIGH above).

## Implicit decisions
- `kids_of(p, b, briefs=None)` with no briefs does a full read including the archive, so callers that omit the list now parse the whole archive.
- Tree views count every live parent-linked child, including `sampo split` parts, while the wave keys on `big_key`.
- `big.waves` and `_cycle` stay separate from `core._topo` and `_cycles`.

## Not checked
- Runtime: no test was run; all findings are from code reading.
- The `lanepilot.py` and `lanes.py` pre-audit `is_big` mentions, and the checklists and touched-functions files.
- `bigview._archived` path handling.

Noticed: the test suite has no `wave_state`-after-archive case (see HIGH above). `test_big_plan.py` `big_tiers_single_source` would pass if a renamed duplicate kept its own tier set.
