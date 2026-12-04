---
id: T-4646
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T13:05:34Z
updated: 2026-11-15T02:54:17Z
group: drive idle and wait timers
verified: strong
unproven: [meaning]
---
# Drive wait leftovers from T-4644: the wait timer's 'may be stuck, inspect or stop it'…
## Raw request
> Drive wait leftovers from T-4644: the wait timer's 'may be stuck, inspect or stop it' line (T-4525) fires at 20 minutes on a legitimate close queued behind CI; in full autonomy the 'nothing else queued: check the product end to end' push is not held while a close job runs; a close script detached with nohup or setsid inside a foreground command is invisible to the hook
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
- `python3 plugin/tests/run.py test_drive_wait_requeue` → exit 0 · Ran 3 tests in 4.5s (1 jobs, 8 at a time; slowest: EndToEndPush 1s; cpu 4.1 s); 25 more green in the cache / OK [ran] [tree aefb130dc797] [world c30dcdb9a4] (2026-11-15T02:54:09Z)
- (audit edge) `folded into T-4670's lane and merged with it in train o (the stuck line's per-kind time, the held end-to-end push, the detached close seen through the closing marker)` → same limits as T-4670 [tree aefb130dc797] (2026-11-15T02:54:09Z)
- (audit self) `folded into T-4670's lane and merged with it in train o (the stuck line's per-kind time, the held end-to-end push, the detached close seen through the closing marker)` → no findings [tree aefb130dc797] (2026-11-15T02:54:09Z)
## Log
- 2026-11-14T13:05:34Z created
- 2026-11-14T20:38:03Z folded into T-4670's lane (same branch of hooks.stop): close this one when T-4670 lands
- 2026-11-15T02:54:17Z done
## Follow-ups captured
## Regression test
none of its own: its three items' tests are in test_drive_wait_requeue, proved red then green under T-4670 (same lane, same commits)
## Why not caught
none: same cause as T-4670
## Lessons
- none: same lesson as T-4670
