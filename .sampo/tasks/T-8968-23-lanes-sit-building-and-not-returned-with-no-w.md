---
id: T-8968
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T17:46:09Z
updated: 2026-12-03T18:42:39Z
asked: derived
---
# 23 lanes sit building and not returned with no worker, pilot or session on them…
## Raw request
> FIX: 23 lanes sit building and not returned with no worker, pilot or session on them (2026-11-30 census); a sweep should resume each from its branch or release it to the queue after a staleness deadline
## Interpretation
Reading 1 (chosen): a lane whose builder was stamped (meta builder) but whose builder_proc record is missing, with the lane folder present, no builder_return and nothing parked, is invisible to lanes.stop_causes today (its candidate filter keeps only proc_state 'stopped' or 'alive'; None is skipped). So sampo lane recover --all, the sweep-lanes routine and recover_apply never resume it; the lane list only prints DORMANT after STALL_QUIET_H (6 h). Fix: after that same deadline stop_causes names it (cause stalled, one predicate with _stalled_ids), so the existing sweep resumes it from its branch, with the RECOVERIES_MAX cap that blocks the task for a person on a third stop; a lane with nothing built is already released by lane land --merged --drop-empty. Reading 2 (ruled out): a new release verb that deletes or requeues every silent lane, because a lane with commits would lose built work and the resume path (recover from the branch) already exists and is capped.
## Assumptions (confidence)
## Acceptance criteria
- [ ] stop_causes names a lane with a builder stamp, no builder_proc, a present lane folder and 6 h of silence as stalled, and recover --all resumes it — verify with `python3 plugin/tests/run.py test_lanes -k NoProcessStall`
- [ ] a lane with no builder_proc but a commit, file edit or brief change inside 6 h, a blocked task, or a returned builder is not named — verify with `python3 plugin/tests/run.py test_lanes -k NoProcessStall`
- [ ] the other-host (unknown) and alive paths of stop_causes are unchanged — verify with `python3 plugin/tests/run.py test_lanes -k LaneRecovery`
## Non-goals
## Approach (options → choice → why)
Option 1: in lanes.stop_causes widen the candidate filter to proc_state None (no record) when the lane folder exists, and report ('stalled', '') only when _stalled_ids(p, [b]) names it (6 h without a commit, file edit or brief change); everything else (alive, stopped, other-host 'unknown') keeps its present path. likely outcome: recover --all, recover_apply and the sweep-lanes routine resume each such lane from its branch; the cap blocks a lane that stops again. Option 2: use-what-exists: tell the lead to run sampo lane recover ID per DORMANT lane by hand; likely outcome: a hand chore that repeats every night, the 23-lane pile comes back. Option 3: do-less: only print the DORMANT label and count in the watchdog; fails if the pile stays unresumed (it is the defect). Option 4: a new release-to-queue verb after the deadline; fails if a lane with commits loses its branch work or the task loops build and release without the recovery cap. Choice 1 (80%): smallest change on the one predicate the lane list, recover and the slot count already share; resume is capped, release of empty lanes already exists.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first in plugin/tests/test_lanes.py (class NoProcessStall): a lane with builder stamped, no builder_proc, 7 h silent is named stalled; the same lane 1 h silent, blocked, or returned is not; an unknown-host proc stays unnamed.  <- CURRENT
2. [ ] In plugin/lib/sampo/lanes.py stop_causes, admit proc_state None into the candidate set and report stalled only through _stalled_ids(p, [b]); keep the cached key and fresh path as they are, and confirm recover (line ~2682) and recover_apply accept it (agent_stopped path needs no TaskStop when dormant).
3. [ ] Run the affected test classes (test_lanes, test_watchdog, test_recover) and sampo check --affected; add a one-line CHANGELOG entry and note in the lane docs that the sweep resumes a silent no-process lane after STALL_QUIET_H.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k NoProcessStall` → ✗ exit 1 · run.py: no test matches test_lanes with -k NoProcessStall [ran] [world c30dcdb9a4] (2026-12-03T18:42:39Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k NoProcessStall` → ✗ exit 1 · run.py: no test matches test_lanes with -k NoProcessStall [ran] [world c30dcdb9a4] (2026-12-03T18:42:39Z)
## Log
- 2026-11-30T17:46:09Z created
## Follow-ups captured
