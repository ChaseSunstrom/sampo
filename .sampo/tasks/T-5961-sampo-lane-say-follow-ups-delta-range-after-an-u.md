---
id: T-5961
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: [T-5953]
source: discovered
created: 2026-11-22T19:53:00Z
updated: 2026-12-02T06:08:21Z
asked: derived
done_in: T-6764
---
# sampo lane say follow-ups: delta range after an unaccepted round, conflict fallback by kind, cut park lines, one finding renderer (T-5953 round-2 LOWs)
## Raw request
> sampo lane say follow-ups: delta range after an unaccepted round, conflict fallback by kind, cut park lines, one finding renderer (T-5953 round-2 LOWs)
## Interpretation
T-5953 round-2 review LOWs: (1) lanes.py:1939 reviewed_tip is stamped only by accept (train.py:6265), so delta after a changes-needed round spans the whole lane: stamp the tip when a reviewer's findings are logged; (2) lanes.py:1973 the lane_conflict fallback reads ledger_tail(p, 500) with no kinds: use kinds=('lane_conflict',) over 4000; (3) lanes.py:1906 a park line cut by c.fit(w, 300) ends in an ellipsis on the last file: treat it as cut; (4) lanes.py:1883 fixes() renders findings without _data/defang: call _say_finding.
## Assumptions (confidence)
## Acceptance criteria
- [ ] delta after an unaccepted review round starts at that round's tip; the conflict fallback finds an old lane_conflict on a busy ledger; a cut park line is reported cut; fixes() output is defanged — verify with `python3 plugin/tests/run.py test_lanes -k LaneSay`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first in LaneSay; then the four edits in lanes.py and the findings hook  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T19:53:00Z created
- 2026-11-26T01:51:05Z batched into T-6764
- 2026-12-02T06:08:21Z done in T-6764 (batch)
## Follow-ups captured
