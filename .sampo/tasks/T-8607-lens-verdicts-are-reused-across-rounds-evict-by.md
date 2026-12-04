---
id: T-8607
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-11-30T06:55:24Z
asked: verbatim
batched_in: T-8620
---
# Lens verdicts are reused across rounds: evict by last use, key by tree, and re-run only…
## Raw request
> FIX: Lens verdicts are reused across rounds: evict by last use, key by tree, and re-run only the lenses that asked for changes
>   2,417 pilot_lens runs, 2,174 uncached; 522 same-tip repeats: 151 blank first verdicts (rightly not stored), 139 evicted, 124 fix-round misses logged under the same tip, 14 brief changes, 94 unexplained.
>   Cause: lanepilot.py:55 CACHE_MAX 200 with _store (lanepilot.py:324-332) evicting by write time and no refresh on a hit; pilot_lens logs the tip, not the tree; review_cached skips the lookup when worktree_tree (core.py:903) returns None; every lens re-runs each fix round (lanepilot.py:2535).
>   Fix: evict by last use and refresh on a hit; log the tree id; derive the tree from git when worktree_tree is None; a fix round re-runs only the lenses that asked for changes, plus a delta check of the new commits.
>   Member: T-6094. Overlaps: T-8420 T-7438.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a cache hit refreshes its entry, and a fix round re-runs only the asking lenses :: python3 plugin/tests/run.py test_lanepilot
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T05:46:34Z created
- 2026-11-30T05:47:06Z batched into T-8620
- 2026-11-30T06:55:24Z overlap: T-8683 (in T-8690) cites a test node per report claim; a fix round that closes no finding should stop on the same table (brainstorm T-8623)
## Follow-ups captured
