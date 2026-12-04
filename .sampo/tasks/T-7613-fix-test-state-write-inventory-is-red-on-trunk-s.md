---
id: T-7613
type: FIX
tier: M
status: captured
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/wardhead.py]
depends_on: []
source: discovered
created: 2026-11-28T07:53:52Z
updated: 2026-12-01T18:22:41Z
asked: derived
batched_in: T-8408
---
# FIX: test_state_write_inventory is red on trunk: serve.py _hub_sources and wardhead.py…
## Raw request
> FIX: test_state_write_inventory is red on trunk: serve.py _hub_sources and wardhead.py corpus_families/replay_verdict derive the real home (expanduser) without FOREMAN_HOME or XDG_STATE_HOME or a REVIEWED entry (base 82992ef9e; found by T-7592's full check). DONE-WHEN: test_state_write_inventory passes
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
- 2026-11-28T07:53:52Z created
- 2026-11-29T23:27:41Z batched into T-8408
## Follow-ups captured
- [ ] FEATURE: serve.py:2678–2679 `_stop(proc, signal)` ignores `signal` and always SIGKILLs via `c.kill_group(proc)`, against the TERM-first rule at serve.py:1817; callers at serve.py:2248, 2433, 2611, 3202 (pre-e… (f-bcea60af discovered)
