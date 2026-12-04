---
id: T-8355
type: FIX
tier: S
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanes.py, recover(), merged, list, and, remove();, train.py, _run, mark/ff]
depends_on: []
source: discovered
created: 2026-11-29T23:26:34Z
updated: 2026-12-03T07:39:24Z
asked: derived
---
# FIX: sampo recover removes a lane stamped merged without checking its commits are on…
## Raw request
> FIX: sampo recover removes a lane stamped merged without checking its commits are on trunk: a crash between the lane_merge mark and the fast-forward leaves the lane landed-but-off-trunk (model research/formal, counterexample NoLandedLost)
## Interpretation
Reading 1 (chosen): lanes._recover_apply_locked picks every unclosed lane whose lane_stop is 'merged' and calls remove() on it without asking git whether the lane branch's tip is on trunk. train._run stamps lane_stop='merged' (lane_merge event) BEFORE _fast_forward, so a crash between the mark and the fast-forward leaves a stamped lane whose commits are off trunk, and recover then removes its worktree (formal model research/formal NoLandedLost). Fix: recover removes a merged lane only when lanes.landed(main, b, unknown=True) is True (git positively says the tip is off trunk = False); otherwise it undoes the stale mark (lane_stop='refused <now>: ...' plus a lane_merge event with undone=True, as train._run does on ff failure) so the lane is an ordinary returned lane again, and reports one 'left:' line. Reading 2 (ruled out): make remove() itself refuse stamped-but-off-trunk lanes: remove() already has _done_unmerged for done tasks and is also used by 'sampo lane rm' and tidy where the main thread can drop work deliberately, so the guard belongs at the recover caller.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane stamped merged whose tip is not an ancestor of trunk is not removed by recover_apply and its merged stamp is undone with a lane_merge undone event — verify with `python3 plugin/tests/run.py test_recover -k RecoverMergedOffTrunk`
- [ ] a lane stamped merged whose tip is on trunk is still removed and the existing recover-applies tests stay green — verify with `python3 plugin/tests/run.py test_recover -k RecoverApplies`
## Non-goals
## Approach (options → choice → why)
Option 1: in _recover_apply_locked filter merged by landed(main, b, unknown=True); for the rest call cli.mutate to undo the stamp (same fields as train._run's ff-failure undo) and report 'left: stamped merged but its tip is not on trunk (a crash between the merge mark and the fast-forward); the mark is undone, the lane is back for review/land'; likely outcome: closes NoLandedLost for recover, small (about 15 lines) and local. Option 2: use-what-exists: reuse lanes.landed and train's undo mutate shape, no new helper beyond a tiny _undo_merge_mark; likely outcome: same as option 1 with no new git logic. Option 3: do-less: only refuse removal (leave the stamp): fails if the stale stamp keeps the lane out of the pilot and train forever, so the lane is landed-but-off-trunk and never lands. Option 4: put the check inside remove(): fails if 'sampo lane rm --why' drops and tidy callers get refused or changed behaviour, widening the blast radius. Choice 2 (80%): a filter with landed(unknown=True) plus the same undo train uses, so an unreadable git still removes nothing risky and a positive off-trunk answer repairs the mark.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: in plugin/tests/test_recover.py add class RecoverMergedOffTrunk (reuse RecoverApplies fixture shape; patch lanes.landed to return False for T-1) asserting remove is not called, brief lane_stop no longer starts with 'merged', the out line starts with 'left:', and a lane_merge undone event is written; plus a landed=True case that still removes. Run it red.  <- CURRENT
2. [ ] In plugin/lib/sampo/lanes.py _recover_apply_locked: split merged into on-trunk (landed(main, b, unknown=True)) and off-trunk; remove the first as today; for the second cli.mutate lane_stop=f'refused {c.now()}: merged mark without the commits on trunk' with event 'lane_merge' data {'undone': True}, catching c.LockTimeout like the other branches, and set out[b.id] to a 'left:' line.
3. [ ] Patch lanes.landed to True in RecoverApplies.setUp stubs (its fake lane has no real branch) so the existing tests keep their meaning; run test_recover and test_lanes -k Recover green; update research/formal/README.md Findings line to say recover now undoes the stale mark (T-8355).
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_recover -k RecoverMergedOffTrunk` → ✗ exit 1 · run.py: no test matches test_recover with -k RecoverMergedOffTrunk [ran] [world c30dcdb9a4] (2026-12-03T07:39:24Z)
## Log
- 2026-11-29T23:26:34Z created
## Follow-ups captured
