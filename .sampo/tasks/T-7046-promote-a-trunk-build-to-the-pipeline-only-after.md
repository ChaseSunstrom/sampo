---
id: T-7046
type: FEATURE
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/control.py, plugin/lib/sampo/watchdog.py, plugin/tests/test_control.py]
depends_on: [T-7045]
source: discovered
created: 2026-11-27T01:15:58Z
updated: 2026-11-29T23:27:08Z
asked: derived
batched_in: T-8381
---
# Promote a trunk build to the pipeline only after a canary passes; roll back on a health breach
## Raw request
> Promote a trunk build to the pipeline only after a canary passes; roll back on a health breach
## Interpretation
Reading 1: after each land, trunk becomes the pipeline's pinned build (T-7045) only once a bounded canary passes on it, and a health breach after promotion rolls the pin back once and files one task. Reading 2: promote every land and only roll back. Ruled out as the default: the damage is done before the breach is seen.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a land whose canary fails leaves the pin where it was and files one task with the canary's failing class — verify with `python3 plugin/tests/run.py test_control -k Canary`
- [ ] a breach after promotion rolls back to the previous pin once and files one task naming the merges between the pins; a second breach does not loop — verify with `python3 plugin/tests/run.py test_control -k Rollback`
## Non-goals
## Approach (options → choice → why)
1) Canary job after each land (compile smoke, the pipeline's own test classes, a dry land and pilot pass, deadline 10 min), promote on green; watchdog.tick checks breaches (verb crashes, no land within 2x p90, hook error rate) and rolls back once. Fails if: the canary is slow (bounded to the affected pipeline classes). 2) Promote every land, roll back on breach. Fails if: a breach is seen after the damage. 3) Manual promote. Fails if: nobody promotes and the pin goes stale. 4) Do nothing. Fails if: T-7045's pin never moves. Choice 1 (75%). 5) Use what exists: the land's compile smoke and the Livegate front gate (T-5084) already run before a live train; the canary is those two plus the pipeline test classes, reused, not a new runner. Fails if: they skip the pipeline classes (then add those classes only).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests first: test_control -k Canary, Rollback  <- CURRENT
2. [ ] control.canary(p, sha): bounded run of the pipeline classes + dry land/pilot, deadline
3. [ ] land end: run the canary, promote on green; watchdog.tick: breach check and rollback
4. [ ] docs: MASTER.md, CHANGELOG
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T01:15:58Z created
- 2026-11-27T01:16:16Z set priority=urgent
- 2026-11-29T23:27:08Z batched into T-8381
## Follow-ups captured
