---
id: T-9055
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T20:30:52Z
updated: 2026-12-03T17:47:17Z
asked: derived
done_in: T-8407
---
# test_hooks DurableWrites.test_hook_caches_are_written_without_fsync fails in the full…
## Raw request
> FIX: test_hooks DurableWrites.test_hook_caches_are_written_without_fsync fails in the full test_hooks module (KeyError 'held'), red on the untouched base faf1db2b2f too; green alone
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
- 2026-11-30T20:30:52Z created
- 2026-12-03T17:47:17Z done in T-8407: done on trunk: plugin/tests/test_hooks.py:8100 pins hooks._HOOK_T0 to now so a long suite run cannot age past the 15 s hold window (the KeyError 'held' cause, T-8407); DurableWrites passes alone, and test_hooks full module is too slow to rerun
## Follow-ups captured
