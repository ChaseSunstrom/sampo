---
id: T-8827
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T12:57:11Z
updated: 2026-12-03T18:38:09Z
asked: derived
---
# FIX: an audit predates the lane tip, so close refuses 'review it again' (103 refusals):…
## Raw request
> FIX: an audit predates the lane tip, so close refuses 'review it again' (103 refusals): re-run the audit when the tip moves, or re-check it at close (T-8641 count 3a)
## Interpretation
Reading 1 (chosen): the land's close (train._close, 'its audits predate the lane tip') judges an audit fresh only by its timestamp against the lane's last commit time, so a tip that moved after the review (a trunk merge into the lane, a rebase) voids audits that still describe the task's own change (103 refusals, T-8641 count 3a); the close should re-check the audit against the tree it recorded (each audit line carries a (tree ID] mark) and accept it when the tip's moves touched none of the lane's own files, and otherwise name what moved and have the review re-run at the new tip. Reading 2 (ruled out): re-run the audit model call automatically on every tip move; that is the pilot's existing _review_ask path, paid, and T-8633 already owns its pre-flight and spend; the cheap git re-check at close removes most refusals with no model call. Also ruled out: the trunk-merge-only rule of T-8611 (captured, L batch), which this does not wait for: the tree check here subsumes it for audits that carry a tree mark.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane whose audits were recorded at an earlier tip, with the tip since moved only by files outside the lane's own change, closes at the land with those audits counted fresh, while an audit older than a later edit to a lane file still refuses 'audits predate the lane tip' naming the moved files — verify with `python3 plugin/tests/run.py test_lane_land test_close_gates`
- [ ] an audit with no tree mark, a tree id git cannot resolve, or a git failure keeps today's timestamp rule and refusal (never accepts on a doubt) — verify with `python3 plugin/tests/run.py test_lane_land`
- [ ] the new freshness check adds no model call and one bounded git diff per audited lens at close, and the hand-close group text for 'audits predate the lane tip' still clears with sampo task audit — verify with `python3 plugin/tests/run.py test_lane_land test_close_gates`
## Non-goals
## Approach (options → choice → why)
Option 1: at close, an audit with a (tree X] mark counts as fresh when `git diff --name-only X <lane tip tree>` shares no path with the lane's own changed files (merge-base to tip, minus trunk-only changes); others keep the timestamp rule; likely outcome: the common trunk-merge case closes with no new spend, a real later edit to a lane file still refuses. Option 2: use-what-exists: only widen the land's hold() so _review_ask re-asks the pilot whenever audits predate the tip; likely outcome: the pilot already does this and 103 refusals still happened, since it is single-flight, capped and paid. Option 3: do-less: only improve the refusal text to name the files that moved after the audit; fails if the aim is fewer hand closes, the lane still needs a hand audit each time. Option 4: compare by tree equality only (audit tree == lane worktree_id); fails if a trunk merge changes the tree at all, which it always does, so it fixes only amends. Choice 1 (75%): cheap, deterministic, no model spend, and degrades to today's refusal (plus a clearer reason) when the check cannot run (no tree mark, tree object missing, git error).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first in plugin/tests/test_lane_land.py (LandCase helpers): a lane audited with a tree mark, then trunk files merged into the lane (later commit time) lands closed; a later edit to a lane file still gives the hand close with the moved file named; no mark and unresolvable tree keep the old refusal  <- CURRENT
2. [ ] In plugin/lib/sampo/train.py add a helper beside _close_record that, for each audit with a tree mark older than the last commit, runs one bounded git diff --name-only between the mark's tree and the lane tip tree and compares to the lane's own changed files; use it in _close's `fresh` computation (train.py near line 6850); name the moved files in the refusal; fail closed on any error
3. [ ] Run test_lane_land, test_close_gates and test_train; run sampo check --affected; note overlap with T-8611 (captured: the pilot-drafted close fields part stays there) in the task log and the CHANGELOG line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T12:57:11Z created
## Follow-ups captured
