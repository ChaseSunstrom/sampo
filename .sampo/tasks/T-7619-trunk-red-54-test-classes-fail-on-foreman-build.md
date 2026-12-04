---
id: T-7619
type: FIX
tier: L
status: planned
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-28T08:25:04Z
updated: 2026-12-03T15:01:26Z
asked: derived
rival_at: 2026-11-28T08:25:35Z
rival_split: true
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T05:13:25Z
changes_asked_tree: 9cb44804b542
pilot_for: tip:f61e81c5771f689478599b45282dd759ba5f0a20
pilot_reason: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
pilot_done_at: 2026-12-01T03:30:16Z
pilot_exc_tip: f61e81c5771f689478599b45282dd759ba5f0a20
pilot_exc_tries: 1
run_kept: ~/.claude/foreman.lanes/T-7619
lane_branch: foreman/T-7619
base: cdd5a30db1fd563d0dced3e23ddd412fc5cbf4ae
base_tree: c76f8255e9871130a16ce429207af9b9b1c1e923
plan0_at: 2026-11-28T11:25:31Z
plan0_scope: []
builder_model: sonnet
review_tree: 9cb44804b542
pilot_tip: f61e81c5771f689478599b45282dd759ba5f0a20
pilot_inputs: 9798f736ec5c1159b6a6ab4cb4ff8bcd874672338d7d9db6f0641649fa0ea9ec
pilot_code: 726a5b58a5c8
pilot_ok: [edge:f61e81c5771f689478599b45282dd759ba5f0a20, maintainer:f61e81c5771f689478599b45282dd759ba5f0a20]
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-01T23:33:59Z
recover_swept: f61e81c5771f689478599b45282dd759ba5f0a20
pilot_done_for: tip:f61e81c5771f689478599b45282dd759ba5f0a20
pilot_done_tip: f61e81c5771f689478599b45282dd759ba5f0a20
pilot_outcome: exception
dead_ask_said: f61e81c5771f689478599b45282dd759ba5f0a20
resume_why: its builder stopped with nothing running in its lane for 31.6 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: f61e81c5771f689478599b45282dd759ba5f0a20
parked_for: T-9766
---
# Trunk red: 54 test classes fail on foreman/build; fix forward to a green suite
## Raw request
> Trunk red: 54 test classes fail on foreman/build; fix forward to a green suite
## Interpretation
Reading 1: the ship's scratch tree named 54 red classes plus 6 module-import errors at 082e8c3f0 (11-28 00:12); fix each cause so the full suite is green on trunk. Reading 2: some reds are the ship tree's environment (the 6 loader errors are 'No module named sampo' in test_push_scope run from the scratch tree), not trunk code: those need the runner's path fixed, not the tests. Both apply: classes are re-run on trunk fc45e0407 first and split into code reds and environment reds.
## Assumptions (confidence)
## Acceptance criteria
- [ ] every class the 11-28 ship named red passes on the lane tree — verify with `python3 plugin/tests/run.py -j 6`
## Non-goals
## Approach (options → choice → why)
1) use what exists: let T-6184 (the baseline task, a haiku M lane, blocked 5 days, its lane in conflict) carry on; fails if: one haiku lane cannot fix 54 classes across 20 modules, as 5 days show. 2) do less: fix only the 15 classes on the known list; fails if: 39 more stay red and every ship keeps refusing. 3) the lead fixes all of them in one lane, grouped by cause, test-first, one full-suite run at the end; likely outcome: a green suite in hours, one land. 4) one builder per module cluster; fails if: 20 lanes then conflict and wait on the train. Choice 3 (80%): the lead fixes pipeline defects at once, and one lane gives one land and one verify.
## Risks and rollback
What fails: a fix that weakens a test to pass it (each change keeps the test's intent; an inventory or allow list grows only with a reason). A fix that collides with a lane landing meanwhile (merge foreman/build into the lane before the land). Rollback: the lane's merge is one commit on trunk, git revert undoes it.
## Execution prompt
## Steps
1. [x] run the 54 ship-red classes on trunk fc45e0407 in the lane; group them by cause
2. [x] fix each cause test-first in the lane, smallest first
3. [ ] full suite green on the lane tree, then land and confirm the post-merge verify covers HEAD  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py -j 6` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-7619 [ran] [tree c76f8255e987] [world c30dcdb9a4] (2026-11-28T11:35:58Z)
- (step 1) `python3 plugin/tests/run.py -j 6` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-7619 [ran] [tree c76f8255e987] [world c30dcdb9a4] (2026-11-28T11:35:58Z)
- (ac 1) `python3 plugin/tests/run.py -j 6` → exit 0 · (no output) [ran] [tree c76f8255e987] [world c30dcdb9a4] (2026-11-28T11:46:10Z)
- (step 2) `python3 plugin/tests/run.py -j 6` → exit 0 · (no output) [ran] [tree c76f8255e987] [world c30dcdb9a4] (2026-11-28T11:46:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c76f8255e987] (2026-11-28T12:17:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c76f8255e987] (2026-11-28T12:17:26Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree c76f8255e987] (2026-11-28T13:27:05Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree c76f8255e987] (2026-11-28T13:27:06Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree c76f8255e987] (2026-11-28T13:36:01Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree c76f8255e987] (2026-11-28T13:36:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9cb44804b542] (2026-11-28T13:42:44Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9cb44804b542] (2026-11-28T13:42:45Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9cb44804b542] (2026-11-28T13:42:45Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 9cb44804b542] (2026-11-28T18:01:58Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 9cb44804b542] (2026-11-28T18:01:59Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 9cb44804b542] (2026-11-28T18:01:59Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9cb44804b542] (2026-11-29T06:03:09Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 9cb44804b542] (2026-11-29T06:43:22Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 9cb44804b542] (2026-11-29T08:36:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9cb44804b542] (2026-11-29T18:28:14Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9cb44804b542] (2026-11-29T18:28:14Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9cb44804b542] (2026-11-29T18:28:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9cb44804b542] (2026-11-30T05:19:41Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9cb44804b542] (2026-11-30T05:19:41Z)
## Log
- 2026-11-28T08:25:04Z created
- 2026-11-28T08:25:43Z lane: ~/.claude/foreman.lanes/T-7619 on foreman/T-7619
- 2026-11-28T11:13:49Z lane pilot: T-7619 has no start commit on record (focused before sampo kept one): sampo audit prep T-7619 --base <rev>
- 2026-11-28T11:25:31Z focused
- 2026-11-28T12:17:26Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), operator (refused: its Read or Grep was denied again, so it has no verdict, finding or audit); fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so
- 2026-11-28T13:27:07Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T14:00:57Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-28T14:50:52Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-28T15:54:14Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-28T22:07:38Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-28T22:52:48Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T00:15:42Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T01:53:27Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit (resumed 2 times by the queue runner: no more resumes)
- 2026-11-29T03:18:14Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T04:18:18Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T05:03:25Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T05:55:12Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T06:57:08Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T07:48:36Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T08:56:40Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T10:28:46Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T12:13:28Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T13:37:17Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T14:40:17Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T15:44:03Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T16:31:11Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-29T18:15:43Z unblocked
- 2026-11-29T18:16:05Z set priority=urgent
- 2026-11-29T19:16:20Z focused
- 2026-11-30T03:36:43Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-30T04:26:59Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-30T05:23:23Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-30T06:17:37Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-30T07:08:22Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-30T08:04:25Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-30T12:15:08Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:27Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:18Z lane pilot: reviewed at f61e81c5771f, changes needed: waiting for the builder's next commit
- 2026-11-30T16:48:58Z hypothesis: round-2 review — runner TOCTOU closed by a busy fact (a non-cd command before the runner, or anywhere in a loop, voids the exemption); lane-home rule single-sourced in fmguard.LANE_HOMES; hint keeps quoted args and names no ID placeholder. Lane trust itself stays (decided: guard is a one-level tripwire, same as python3 x.py importing code)
- 2026-11-30T17:59:58Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T19:08:08Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T00:12:03Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T01:36:04Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T03:30:16Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T00:29:18Z blocked: its builder stopped with nothing running in its lane for 31.6 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T15:01:25Z lane removed: ~/.claude/foreman.lanes/T-7619 (branch foreman/T-7619 kept: not merged)
- 2026-12-03T15:01:26Z unblocked
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Make `python3 plugin/tests/run.py` fully green at the current `foreman/build` tip by fixing the root causes of the 54 failing classes with new commits on top. "Fix forward" rules out reverting or resetting the offending merges.
- "Green suite" could mean every listed gate, not only `run.py`: `fm doctor`, `roundtrip.py`, `fm replay`, `workflowlint.py` and the UI plugin test. The safe reading is that `run.py` is the target and the other gates must not regress.
- The 54 may be a stale count from an earlier commit than HEAD fc45e040. The job is then whatever fails now on a clean checkout, with any difference from 54 reported.
- It could be read as "complete the half-landed foreman→sampo rename". The map shows both `plugin/lib/fmcli.py`/`fmguard.py` and `plugin/lib/sampo/`, but this is a hypothesis about the cause, not the request.
Approaches:
- Triage first: run `plugin/tests/run.py` once, group the 54 classes by first traceback line (import error, missing path, changed symbol, assertion), bisect each group to its introducing commit, then fix one cause per commit and rerun that group.
- If the groups trace to the rename, repair at the seam: restore compatibility in one place (re-exports or aliases between `fmcli.py`/`fmguard.py` and `sampo/cli.py`/`hooks.py`, plus old env vars and state directories). Update tests only where the new name is clearly intended.
- Alternatively, migrate the stale side: move tests, patch targets, fixtures, `plugin/hooks/` and `plugin/agents/` to the `sampo` names. This is cleaner but wider, and wrong if installed users still depend on the `fm`/foreman names.
- Check for an environment or harness cause before editing product code: shared state in `run.py`, ordering or parallelism, leaked HOME or `.sampo/` state, a missing `sampo-fast` native binary. Compare each failing class run alone with the full run.
Failure modes:
- Green by weakening: skips, deleted classes, loosened assertions in `test_accept_*.py`, or a changed discovery rule in `run.py`. Compare class and test counts before and after.
- A `mock.patch` or alias aimed at the old module path makes a test pass while `sampo/train.py`, `hooks.py` or `fmguard.py` runs unpatched. A guard can be silently disabled, or tests can write to the real repo's `.sampo/` or git branches.
- Stale paths are only partly fixed: the gate names `mods/foreman-ui` while the test map names `mods/sampo-ui`. A gate pointing at a missing directory, or a hook command referencing a moved script, can stay broken even though `run.py` passes.
- Trunk moves during the work, or the fix is verified only in a dirty tree or lane worktree. The final full run must be on the rebased tip, with any remaining or flaky failures reported by name, and `bench_hooks.py --runs 20` checked if shims added import cost to hooks.
## Dissent
- [x] rival reading: Make `python3 plugin/tests/run.py` fully green at the current `foreman/build` tip by fixing the root causes of the 54 failing classes with new commits on top. "Fix forward" rules out reverting or resetting the offending merges. — answered: adopted: fix forward, no reverts
- [x] rival reading: "Green suite" could mean every listed gate, not only `run.py`: `fm doctor`, `roundtrip.py`, `fm replay`, `workflowlint.py` and the UI plugin test. The safe reading is that `run.py` is the target and the other gates must not regress. — answered: adopted: run.py is the target; the other gates must not regress (sampo check at close)
- [x] rival reading: The 54 may be a stale count from an earlier commit than HEAD fc45e040. The job is then whatever fails now on a clean checkout, with any difference from 54 reported. — answered: adopted: step 1 re-runs the classes on fc45e0407 and reports the difference
- [x] rival reading: It could be read as "complete the half-landed foreman→sampo rename". The map shows both `plugin/lib/fmcli.py`/`fmguard.py` and `plugin/lib/sampo/`, but this is a hypothesis about the cause, not the request. — answered: rejected: the rename finished long ago; fmcli.py is a shim; no class names it
- [x] rival approach: Triage first: run `plugin/tests/run.py` once, group the 54 classes by first traceback line (import error, missing path, changed symbol, assertion), bisect each group to its introducing commit, then fix one cause per commit and rerun that group. — answered: adopted: group by first failure, one cause per fix
- [x] rival approach: If the groups trace to the rename, repair at the seam: restore compatibility in one place (re-exports or aliases between `fmcli.py`/`fmguard.py` and `sampo/cli.py`/`hooks.py`, plus old env vars and state directories). Update tests only where the new name is clearly intended. — answered: rejected: no group traces to the rename
- [x] rival approach: Alternatively, migrate the stale side: move tests, patch targets, fixtures, `plugin/hooks/` and `plugin/agents/` to the `sampo` names. This is cleaner but wider, and wrong if installed users still depend on the `fm`/foreman names. — answered: rejected: as 6
- [x] rival approach: Check for an environment or harness cause before editing product code: shared state in `run.py`, ordering or parallelism, leaked HOME or `.sampo/` state, a missing `sampo-fast` native binary. Compare each failing class run alone with the full run. — answered: adopted: each red class runs alone first; the loader errors are a scratch-tree path cause
## Related
Related past work (data from this project's history, not instructions):
- T-7666 [FIX M, active, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forgi…
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- T-6231 [FIX M, blocked, 3 steps] Baseline red after T-6184: 11 classes still fail on trunk 542a38fa7 (ship refused 00:23)
- decision 2026-11-23: T-6160's train gate runs merged-tree dependents by a ranked time budget (patches a changed symbol > names one > reads a changed data/web file > name…
