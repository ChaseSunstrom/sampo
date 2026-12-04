---
id: T-4840
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-17T01:08:52Z
updated: 2026-12-02T06:08:21Z
done_in: T-6764
---
# A land that parks a lane records only lane_stop with a time; lanes._stop_unchanged then…
## Raw request
> a land that parks a lane records only lane_stop with a time; lanes._stop_unchanged then compares the lane's last commit time with that time, so a fix committed while the land was judging the older sha (T-4827: fix 00:4x, park 00:47 on 6f8e75a08) stays parked forever and land --first calls it 'still building'. Record lane_stop_tip = the sha the land judged whenever it parks a lane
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
- 2026-11-17T01:08:52Z created
- 2026-11-17T01:09:40Z where: train.py:2120 passes tip=tested.get(tid, '') and a self-change-gate hold parks before the lane is in tested, so lane_stop_tip is empty and lanes.parked falls back to the date test (lanes.py:1042)
- 2026-11-26T01:51:05Z batched into T-6764
- 2026-11-26T23:53:09Z follow-ups settled: f-dcf18391 captured T-7018
- 2026-12-02T06:08:21Z done in T-6764 (batch)
## Follow-ups captured
- [captured T-9929] FIX: T-5937 follow-up: stop a train after 3 wedged scratch trees (an environment cause otherwise leaves every lane out without stopping), confirm olds cleanup force-removes a locked wedged tree, reword the comment at train.py:657 (f-fa8f3ea6 discovered)
- [captured T-7018] FIX: detached review pilots have no global cap: the land's _review_ask (train.py ~4127) calls pilotsig.spawn for every lane not reviewed at its tip, and spawn (pilotsig.py 177) is single-flight per lane only; at 17:52 on 2026-11-26 14 review pi… (f-dcf18391 discovered) — whole text: audits/T-4840.finding-dcf18391.md
- [captured T-9930] FIX: a review pilot's fix round on lane T-X is denied a lease that task T-X itself holds under the lead's session (T-7014's pilot was denied pilotsig.py::tick, T-6524's denied train.py::_close, 2026-11-27): a lease taken for a task must not blo… (f-aebed050 discovered) — whole text: audits/T-4840.finding-aebed050.md
