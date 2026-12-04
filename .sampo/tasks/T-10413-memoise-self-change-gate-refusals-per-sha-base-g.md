---
id: T-10413
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:37:41Z
updated: 2026-12-03T15:38:08Z
asked: derived
---
# Memoise self-change gate refusals per (sha, base, gate_key) and let a standing core yes pass recorded false-positive guard rows
## Raw request
> Memoise self-change gate refusals per (sha, base, gate_key) and let a standing core yes pass recorded false-positive guard rows
## Interpretation
Reading 1 (chosen): selfgate.gate re-judges the same (sha, base, gate_key) on every pilot_done hold because only passes are memoised (189 holds, 18.1 h); cache the refusal rows too, and let the standing core yes pass guard rows that a labelled false-positive corpus case backs, in non-destructive categories only. Reading 2 (ruled out): lift QUALITY_ROWS to pass every guard row under the standing yes, because destructive categories must stay user-only.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A second selfgate.gate call on the same sha and base returns the cached refusal in under a second and logs one self_change_refused event — verify with `python3 plugin/tests/run.py test_selfgate -k RefusalMemo`
- [ ] A guard row backed by a labelled false-positive corpus case passes under the standing core yes, a destructive-category row never does — verify with `python3 plugin/tests/run.py test_selfgate -k StandingFalsePositive`
## Non-goals
## Approach (options → choice → why)
Option 1: a signed refusal memo file keyed on (sha, base, gate_key) beside the pass memo, read at the top of gate(), plus a narrow guard-row exception tied to the corpus labels; likely outcome: repeat holds answer in under a second, false-positive lanes land. Option 2: use-what-exists: reuse the existing signed pass-memo store (T-6031) with a verdict field instead of a new file; likely outcome: least new code, same signing, and one reader. Option 3: do-less: memoise refusals only and leave QUALITY_ROWS; fails if the 18 stuck guard false-positive lanes stay deadlocked. Option 4: widen QUALITY_ROWS to all guard rows; fails if a destructive-category guard row is passed without the user. Choice 2 (65%): reuses the signed store, adds a verdict, keeps the corpus-label gate for the standing yes.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests RefusalMemo and StandingFalsePositive in plugin/tests/test_selfgate.py  <- CURRENT
2. [ ] Memoise refusals in selfgate.py (signed, keyed on sha, base, gate_key; expires with the key) and extend the standing-yes row check to corpus-labelled non-destructive guard rows
3. [ ] Read the memo in lanepilot.py before a pilot_done hold re-judges; run the new tests and the selfgate suite
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_selfgate -k RefusalMemo` → ✗ exit 1 · run.py: no test matches test_selfgate with -k RefusalMemo [ran] [world c30dcdb9a4] (2026-12-03T15:38:08Z)
- (ac 2) `python3 plugin/tests/run.py test_selfgate -k StandingFalsePositive` → ✗ exit 1 · run.py: no test matches test_selfgate with -k StandingFalsePositive [ran] [world c30dcdb9a4] (2026-12-03T15:38:08Z)
## Log
- 2026-12-03T15:37:41Z created
## Follow-ups captured
