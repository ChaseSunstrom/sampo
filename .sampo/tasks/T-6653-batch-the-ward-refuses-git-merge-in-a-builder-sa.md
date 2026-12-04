---
id: T-6653
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_guard.py, plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/tests/test_cli.py, plugin/tests/test_lane_brief.py, plugin/tests/test_lane_guard_agent.py, plugin/tests/test_evidence_lane.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:07Z
updated: 2026-12-04T00:45:30Z
asked: derived
batch: [T-3475, T-3702, T-3732, T-6115, T-6210, T-6370, T-6391, T-6392]
inferred_deps: [T-6159]
inferred_why: T-6159: named in its request
rival_at: 2026-12-02T11:15:11Z
rival_split: true
planned_by: run-plan
lane: ~/.claude/foreman.lanes/T-6653
lane_branch: foreman/T-6653
base: 484e4284ee4e9432b8038fae2a5d806af3378981
base_tree: 9c9d40b95df46181e8b1b0441d8fedc6d1b41b56
lane_born: 2026-12-02T21:43:01Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T21:43:04Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_guard.py]
lane_started: 2026-12-02T21:43:11Z
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T22:43:14Z]
review_tree: 10c38e22a5c7
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T23:20:17Z
changes_asked_tree: 10c38e22a5c7
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_lane_guard_agent.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_lane_guard_agent.py
verified: strong
unproven: [meaning]
builder_returned: 2026-12-04T00:43:44Z
returned_tip: 1efa8ea0a9de61218e6a665fb7aba0b9c1511d7f
lane_passed: {"tree": "d865ac0efb7b59d2cc99f2db070465544a86a786", "cmds": ["python3 plugin/tests/run.py test_cli -k WorktreeExclude", "python3 plugin/tests/run.py test_guard -k BuilderMerge"]}
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_tip: d240fb44732955f923a7c79b42bdbb76f3cc0f80
pilot_inputs: 57c6cb8c74aa706bf2436b8c4acf5669a31375a01aa794983c903d4dc07e1066
pilot_code: 28620667a58d
pilot_ok: [operator:d240fb44732955f923a7c79b42bdbb76f3cc0f80, maintainer:d240fb44732955f923a7c79b42bdbb76f3cc0f80]
pilot_relayed: 2026-12-02T23:20:19Z
dead_ask_said: d240fb44732955f923a7c79b42bdbb76f3cc0f80
pilot_started: 1796344835
resolves: [changes_asked@2026-12-03T00:14:23Z, changes_asked@2026-12-03T00:14:42Z, merge_conflict@2026-12-04T00:40:38Z]
run_kept: ~/.claude/foreman.lanes/T-6653
resume_why: the lane pilot gave up resolving its park; open findings: (intent): MEDIUM plugin/lib/fmguard.py:1807 T-3475/T-3732 want conflicts resolved in place in a builder lane, but the merge exemption only lets `git merge` through: `_in_ / +26 more findings (sampo task show T-6653); the pilot's findings: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_for: 2026-12-04T00:43:44Z
reviewed_tip: e165c4dd675d21fd551c1c01d2197379bc2254d9
accepted_tip: e165c4dd675d21fd551c1c01d2197379bc2254d9
accepted_at: 1796328719.1
pilot_pid: 1877974
---
# Batch: The Ward refuses git merge in a builder…; Sampo init (and the first lane in a rep…; The main session settling a …
## Raw request
> T-3475: The Ward refuses git merge in a builder worktree under the main checkout (.claude/worktrees/agent-*) whatever the lane's focus, and in a lane beside the repo whenever the main checkout has an active task, so a train's left-out lanes can't have their conflicts resolved in place by me or a fixer agent; today 16 lanes had to be moved (lane rm --why, lane new) to merge their old branches (guard design: for the user)
> T-3702: sampo init (and the first lane in a repo) adds .claude/worktrees/ to the repo's .git/info/exclude, so builder worktrees never show as untracked files in the main checkout: a yeerr session had to edit .git/info/exclude by hand and Sampo refused it for having no task (2026-11-07 19:25)
> T-3732: FIX: the main session settling a builder lane's merge in that lane's own worktree (cd …/.claude/worktrees/agent-X && git merge main …, to clear a conflict) is refused for having no active task, though the lane belongs to a task (yeerr T-0019, 2026-11-07 22:12, twice). A write inside a registered lane's worktree should count as briefed by that lane's task, or the refusal should name the verb that settles it (sampo lane recover ID / sampo focus ID)
> T-6115: FIX: sampo lane brief prints a launch line for a task that sampo lane start then refuses ('missing a cold rival read'), so a builder is spent on a refusal (T-6112's Haiku builder, 13 s, 16k tokens): brief runs the same planning gate as lane start, and runs the missing rival read itself (local model first, Haiku) instead of refusing later
> T-6210: The backlog gate prints 'briefed past the land backlog' and then refuses the same brief ('land them first') in the next line: past the hard bar, print only the refusal
> T-6370: FIX: sampo lane resume --force stops the builder and removes the lane's worktree first, then refuses at the load gate ('the host is loaded … no new lane'), leaving the task with no builder and no lane; the next resume says 'has no builder to resume (fm lane brief)'. Seen 2026-11-25 10:04Z on T-6331 and T-6159. Check every refusal (load, backlog, leases) before any destructive step, or roll back
> T-6391: FIX: sampo task evidence ended in a Python traceback 263 times in 129 sessions, mostly foreman (mined 2026-11-25 from every project's transcripts, T-6388): pull each exception's last line from the transcripts, reproduce every still-live one as a red test, fix it.
> T-6392: FIX: builders in lanes were refused 'no active task in lane' 217 times in 80 sessions (Edit 128, Write 89; kith and foreman; mined 2026-11-25 from every project's transcripts, T-6388): a lane's worktree has its task in focus from creation, so its builder's first edit passes the brief gate.
## Interpretation
Reading 1: do T-3475, T-3702, T-3732, T-6115, T-6210, T-6370, T-6391, T-6392 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6653. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3475 git merge is allowed in a builder worktree under the main checkout — verify with `python3 plugin/tests/run.py test_guard -k BuilderMerge`
- [x] T-3702 sampo init excludes .claude/worktrees from git status — verify with `python3 plugin/tests/run.py test_cli -k WorktreeExclude`
- [x] T-3732 a lane's own worktree counts as briefed by its task — verify with `python3 plugin/tests/run.py test_lane_guard_agent -k LaneWorktree`
- [x] T-6115 lane brief runs the cold rival read or refuses like lane start — verify with `python3 plugin/tests/run.py test_lane_brief -k ColdRival`
- [x] T-6210 the backlog gate prints only the refusal past the hard bar — verify with `python3 plugin/tests/run.py test_lanes -k BacklogRefusal`
- [x] T-6370 lane resume --force checks the gates before it stops the builder — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k ResumeGates`
- [x] T-6391 task evidence never ends in a traceback — verify with `python3 plugin/tests/run.py test_evidence_lane -k NoTraceback`
- [x] T-6392 a lane worktree has its task in focus from creation — verify with `python3 plugin/tests/run.py test_lane_guard_agent -k InFocus`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: one fix per member in the file that owns it, test-first in the module that covers it: test_guard for the merge refusal (T-3475), test_cli for the worktree exclude (T-3702), test_lane_guard_agent for the lane worktree focus (T-3732, T-6392), test_lane_brief for the cold rival read and the brief refusal (T-6115), test_lanes for the backlog line (T-6210), test_lanepilot_fix for the resume order (T-6370), test_evidence_lane for the traceback (T-6391). Likely outcome: eight small fixes, most in lanes.py and lanepilot.py. 2) Rewrite the Ward guard for all lane writes in one pass. Fails if: the rewrite changes which writes need a task and breaks every builder session. 3) Do less: fix only the refusal-text members (T-6210, T-6391) and leave the guard members to a later batch. Fails if: the builders in lanes keep being refused 217 times per 80 sessions (T-6392). Choice 1 (72%): each member has its own module and check, and the guard change stays narrow.
## Risks and rollback
The Ward and lane focus gate every Edit and Write in every session: a wrong grant opens writes outside a lane, a wrong refusal blocks builders. T-6370 must check the load, backlog and lease gates before it stops a builder, so a refused resume keeps the lane. T-6115 runs a model call inside lane brief, so it must not block the brief for long. Rollback: revert the batch's merge commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, CHANGELOG.md, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; past FIXes T-10000, T-3538, T-5906, T-5907, T-6188.
## Execution prompt
## Steps
1. [x] Write the failing class for each member first, in the module named for it, and run only that class with -k
2. [x] Fix the Ward and focus members (T-3475, T-3732, T-6392) in the guard and lanes code, then the lane brief and resume members
3. [x] Fix T-3702 in the init path and T-6391 in the evidence path
4. [x] Run the eight criterion commands once together
## Resume here
<!-- auto -->
- 2026-12-02T22:53:29Z steps 4/4 done
- git: foreman/T-6653; 12 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_cli.py, plugin/tests/test_evidence_lane.py, plugin/tests/test_guard.py, plugin/tests/test_lane_brief.py, plugin/tests/test_lane_guard_agent.py
- touched since last checkpoint: plugin/tests/test_lanepilot_fix.py, plugin/tests/test_guard.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py
- ruled out: writes (merge-only flag). Verified: BuilderMerge, LaneWorktree, LaneGuardAgent green.
- failures met: terminated timeout 0 grep -rh -a0 "traceback (most recent call last)" --include=*.jsonl .…
## Docs impact
none: internal refusal order for lane resume and the Ward merge exemption; no user-facing doc describes either
## Verification evidence
- (ac 7) `timeout 600 python3 plugin/tests/run.py test_evidence_lane -k NoTraceback 2>&1 | tail -80` → exit 0 · Ran 11 tests in 24.1s (1 jobs, 14 at a time; slowest: NoTraceback 2s; cpu 7.2 s; waited 15 s of 24 s wall for a slot (64%), 15 s summed over jobs) / OK [ran] [tree 15d9554c2066] [world c30dcdb9a4] (2026-12-02T21:50:20Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_evidence_lane -k NoTraceback 2>&1 | tail -80` → exit 0 · Ran 11 tests in 24.1s (1 jobs, 14 at a time; slowest: NoTraceback 2s; cpu 7.2 s; waited 15 s of 24 s wall for a slot (64%), 15 s summed over jobs) / OK [ran] [tree 15d9554c2066] [world c30dcdb9a4] (2026-12-02T21:50:20Z)
- (ac 7) `timeout 600 python3 plugin/tests/run.py test_evidence_lane -k NoTraceback 2>&1 | grep -v "^run.py" | tail -60` → ✗ exit 1 · Ran 13 tests in 12.1s (1 jobs, 14 at a time; slowest: NoTraceback 3s; cpu 3.4 s; left free slots to others: a priority run 1 s of 12 s wall) / FAILED (1 classes: test_evidence_lane.NoTraceback) [ran] [tree bd7965edc9dd] [world c30dcdb9a4] (2026-12-02T21:53:57Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_guard -k BuilderMerge 2>&1 | grep -v "^run.py" | tail -30` → ✗ exit 1 · Ran 2 tests in 2.5s (1 jobs, 14 at a time; slowest: BuilderMerge 0s; cpu 1.4 s) / FAILED (1 classes: test_guard.BuilderMerge) [ran] [tree a8926cf4307b] [world c30dcdb9a4] (2026-12-02T21:54:23Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_guard -k BuilderMerge 2>&1 | grep -v "^run.py" | tail -30` → ✗ exit 1 · Ran 2 tests in 3.9s (1 jobs, 14 at a time; slowest: BuilderMerge 1s; cpu 1.8 s) / FAILED (1 classes: test_guard.BuilderMerge) [ran] [tree a3d9424d887c] [world c30dcdb9a4] (2026-12-02T21:54:51Z)
- (step 1) `python3 plugin/tests/run.py test_guard test_cli test_lane_guard_agent test_lane_brief test_lanes test_lanepilot_fix test_evidence_lane -k BuilderMerge -k WorktreeExclude -k LaneWorktree -k InFocus -k ColdRival -k BacklogRefusal -k ResumeGates -k NoTraceback` → red as expected (exit 1) · Ran 25 tests in 6.9s (8 jobs, 14 at a time; slowest: NoTraceback 2s, LaneWorktree 2s, ResumeGates 1s; cpu 7.1 s) / FAILED (8 classes: test_evidence_lane.NoTraceback, test_cli.WorktreeExclude, test_lane_guard_agent.LaneWorktree, test_guard.BuilderMerge, test_lane_brief.ColdRival, +3 more) [ran] [tree 79205b2723be] [world c30dcdb9a4] (2026-12-02T21:59:38Z)
- (step 2) `python3 plugin/tests/run.py test_guard test_lane_guard_agent -k BuilderMerge -k LaneWorktree -k InFocus -k LaneGuardAgent -k ColdRival` → exit 0 · Ran 27 tests in 51.4s (24 jobs, 14 at a time; slowest: LaneWorktree 6s, LaneGuardAgent.test_agent_lane_planned_task_is_focused_by_the_main_sessions_edit 6s, LaneGuardAgent.test_what_a_lane_task_never_frees 5s; cpu 17.9 s; waited 46 s of 51 s wall for a slot (89%), 310 s summed over jobs) / OK [ran] [tree 68dbe76c5f5d] [world c30dcdb9a4] (2026-12-02T22:07:27Z)
- (step 3) `python3 plugin/tests/run.py test_cli test_evidence_lane test_lanes -k WorktreeExclude -k NoTraceback -k BacklogRefusal` → exit 0 · Ran 17 tests in 9.3s (3 jobs, 14 at a time; slowest: NoTraceback 6s, WorktreeExclude 2s, BacklogRefusal 1s; cpu 4.5 s) / OK [ran] [tree 68dbe76c5f5d] [world c30dcdb9a4] (2026-12-02T22:07:39Z)
- (step 4) `python3 plugin/tests/run.py test_guard test_cli test_lane_guard_agent test_lane_brief test_lanes test_lanepilot_fix test_evidence_lane -k BuilderMerge -k WorktreeExclude -k LaneWorktree -k ColdRival -k BacklogRefusal -k ResumeGates -k NoTraceback -k InFocus` → exit 0 · Ran 26 tests in 19.3s (8 jobs, 14 at a time; slowest: NoTraceback 6s, LaneWorktree 5s, InFocus 2s; cpu 8.6 s; waited 12 s of 19 s wall for a slot (64%), 47 s summed over jobs) / OK [ran] [tree 68dbe76c5f5d] [world c30dcdb9a4] (2026-12-02T22:08:11Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k BuilderMerge` → exit 0 · Ran 2 tests in 6.7s (1 jobs, 14 at a time; slowest: BuilderMerge 2s; cpu 1.8 s) / OK [ran] [tree 68dbe76c5f5d] [world c30dcdb9a4] (2026-12-02T22:08:31Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k WorktreeExclude` → exit 0 · Ran 3 tests in 6.8s (1 jobs, 14 at a time; slowest: WorktreeExclude 2s; cpu 1.9 s) / OK [ran] [tree 68dbe76c5f5d] [world c30dcdb9a4] (2026-12-02T22:08:41Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_guard_agent -k LaneWorktree` → exit 0 · Ran 3 tests in 8.3s (1 jobs, 14 at a time; slowest: LaneWorktree 4s; cpu 2.6 s) / OK [ran] [tree 68dbe76c5f5d] [world c30dcdb9a4] (2026-12-02T22:08:52Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_brief -k ColdRival` → exit 0 · Ran 2 tests in 6.0s (1 jobs, 14 at a time; slowest: ColdRival 3s; cpu 2.1 s) / OK [ran] [tree 68dbe76c5f5d] [world c30dcdb9a4] (2026-12-02T22:09:01Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k BacklogRefusal` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 14 at a time; slowest: BacklogRefusal 1s; cpu 1.6 s) / OK [ran] [tree 68dbe76c5f5d] [world c30dcdb9a4] (2026-12-02T22:09:10Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot_fix -k ResumeGates` → exit 0 · Ran 1 tests in 4.9s (1 jobs, 14 at a time; slowest: ResumeGates 2s; cpu 2.0 s) / OK [ran] [tree 68dbe76c5f5d] [world c30dcdb9a4] (2026-12-02T22:09:17Z)
- (ac 7) `python3 plugin/tests/run.py test_evidence_lane -k NoTraceback` → exit 0 · Ran 13 tests in 7.9s (1 jobs, 14 at a time; slowest: NoTraceback 6s; cpu 3.4 s) / OK [ran] [tree 68dbe76c5f5d] [world c30dcdb9a4] (2026-12-02T22:09:27Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_guard_agent -k InFocus` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 14 at a time; slowest: InFocus 2s; cpu 1.9 s) / OK [ran] [tree 68dbe76c5f5d] [world c30dcdb9a4] (2026-12-02T22:09:33Z)
- (audit intent) `read the T-6370 criterion ("resume --force checks the gates before it stops the builder") against resume's order of operations; found the plan, door, rival, holds and verify refusals raised after the stop; moved them before it (_resume_gaps, _resume_capacity, _launch_holds). Oversize refusal left (needs brief text), captured as T-10250. Result: 2 HIGH (resume refusals after stop) fixed; holds and verify now precede the stop; oversize residual captured T-10250. Fixes verified by test runs (ResumeGates incl. new rival-gate test, BacklogRefusal, test_lane_brief 78 OK, test_lanes -k resume 47 OK), not by a third review pass.` → clean [tree 4d8b85a3a3b1] (2026-12-02T22:58:55Z)
- (audit adversary) `read the merge exemption in hooks._merge_lane_briefed and fmguard._lane_merge; tried a bare agent-* folder under .claude/worktrees with no .git link as the merge cwd. Result: 1 HIGH (bare folder trusted by path shape) fixed: the .git file must link into <main>/.git/worktrees; test_guard BuilderMerge bare-folder test now red without the fix and green with it. Trunk-check skip for linked worktrees predates this diff (T-5077 design), not new.` → clean [tree 4d8b85a3a3b1] (2026-12-02T22:58:55Z)
- (audit edge) `the .. climb guard in fmguard.findings with lane lists; negative and non-finite --timeout values. Result: clean for the lane lists. The --timeout bound (run_limit, T-6391) rejects inf, nan and values past a day; negative values not traced.` → clean [tree 4d8b85a3a3b1] (2026-12-02T22:58:56Z)
- (audit operator) `sampo init writing /.claude/worktrees/ to .git/info/exclude on every run (core.py SCRATCH_EXCLUDES). Result: clean; cost negligible, matches T-3702.` → clean [tree 4d8b85a3a3b1] (2026-12-02T22:58:57Z)
- (audit maintainer) `read the new tests for coverage and the moved holds for duplication. Result: 2 LOW: the bare-folder test asserts only nonzero exit (captured T-10251); no resume-path backlog test (captured T-10251). The verify check and holds are now one helper each (_need_verify, _launch_holds), shared by builder_brief and resume.` → clean [tree 4d8b85a3a3b1] (2026-12-02T22:58:58Z)
- `python3 plugin/tests/run.py test_guard -k BuilderMerge` → ✗ exit 1 · Ran 3 tests in 6.3s (1 jobs, 14 at a time; slowest: BuilderMerge 1s; cpu 5.3 s) / FAILED (1 classes: test_guard.BuilderMerge) (start tree + this task's tests) [ran] [tree 4d8b85a3a3b1] [world c30dcdb9a4] (2026-12-02T22:59:43Z)
- `python3 plugin/tests/run.py test_guard -k BuilderMerge` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 14 at a time; slowest: BuilderMerge 1s; cpu 1.3 s) / OK [ran] [tree 4d8b85a3a3b1] [world c30dcdb9a4] (2026-12-02T22:59:43Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k BuilderMerge` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T22:59:43Z [ran] [tree 4d8b85a3a3b1] [world c30dcdb9a4] (2026-12-02T23:01:04Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k WorktreeExclude` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 14 at a time; slowest: WorktreeExclude 0s; cpu 1.1 s) / OK [ran] [tree 4d8b85a3a3b1] [world c30dcdb9a4] (2026-12-02T23:01:04Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_guard_agent -k LaneWorktree` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 14 at a time; slowest: LaneWorktree 1s; cpu 1.7 s) / OK [ran] [tree 4d8b85a3a3b1] [world c30dcdb9a4] (2026-12-02T23:01:04Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_brief -k ColdRival` → exit 0 · Ran 2 tests in 5.5s (1 jobs, 14 at a time; slowest: ColdRival 1s; cpu 1.7 s) / OK [ran] [tree 4d8b85a3a3b1] [world c30dcdb9a4] (2026-12-02T23:01:04Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k BacklogRefusal` → exit 0 · Ran 1 tests in 22.4s (1 jobs, 14 at a time; slowest: BacklogRefusal 1s; cpu 1.5 s; waited 20 s of 22 s wall for a slot (89%), 20 s summed over jobs) / OK [ran] [tree 4d8b85a3a3b1] [world c30dcdb9a4] (2026-12-02T23:01:04Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot_fix -k ResumeGates` → exit 0 · Ran 2 tests in 6.8s (1 jobs, 14 at a time; slowest: ResumeGates 3s; cpu 2.2 s) / OK [ran] [tree 4d8b85a3a3b1] [world c30dcdb9a4] (2026-12-02T23:01:04Z)
- (ac 7) `python3 plugin/tests/run.py test_evidence_lane -k NoTraceback` → exit 0 · Ran 13 tests in 11.3s (1 jobs, 14 at a time; slowest: NoTraceback 8s; cpu 3.5 s) / OK [ran] [tree 4d8b85a3a3b1] [world c30dcdb9a4] (2026-12-02T23:01:04Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_guard_agent -k InFocus` → exit 0 · Ran 1 tests in 7.8s (1 jobs, 14 at a time; slowest: InFocus 2s; cpu 2.0 s) / OK [ran] [tree 4d8b85a3a3b1] [world c30dcdb9a4] (2026-12-02T23:01:04Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k BuilderMerge` → exit 0 · Ran 3 tests in 3.4s (1 jobs, 14 at a time; slowest: BuilderMerge 1s; cpu 1.9 s) / OK [ran] [tree b2293cb9c9457e389c43f7f5df036a5d3f0df474] [world c30dcdb9a4] (2026-12-02T23:03:38Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k WorktreeExclude` → exit 0 · Ran 3 tests in 2.4s (1 jobs, 14 at a time; slowest: WorktreeExclude 0s; cpu 1.6 s) / OK [ran] [tree b2293cb9c9457e389c43f7f5df036a5d3f0df474] [world c30dcdb9a4] (2026-12-02T23:03:38Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_guard_agent -k LaneWorktree` → exit 0 · Ran 3 tests in 8.5s (1 jobs, 14 at a time; slowest: LaneWorktree 2s; cpu 2.4 s; waited 5 s of 9 s wall for a slot (62%), 5 s summed over jobs) / OK [ran] [tree b2293cb9c9457e389c43f7f5df036a5d3f0df474] [world c30dcdb9a4] (2026-12-02T23:03:38Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_brief -k ColdRival` → exit 0 · Ran 2 tests in 8.5s (1 jobs, 14 at a time; slowest: ColdRival 2s; cpu 2.2 s) / OK [ran] [tree b2293cb9c9457e389c43f7f5df036a5d3f0df474] [world c30dcdb9a4] (2026-12-02T23:03:38Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k BacklogRefusal` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: BacklogRefusal 0s; cpu 1.6 s) / OK [ran] [tree b2293cb9c9457e389c43f7f5df036a5d3f0df474] [world c30dcdb9a4] (2026-12-02T23:03:38Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot_fix -k ResumeGates` → exit 0 · Ran 2 tests in 3.2s (1 jobs, 14 at a time; slowest: ResumeGates 1s; cpu 2.0 s) / OK [ran] [tree b2293cb9c9457e389c43f7f5df036a5d3f0df474] [world c30dcdb9a4] (2026-12-02T23:03:38Z)
- (ac 7) `python3 plugin/tests/run.py test_evidence_lane -k NoTraceback` → exit 0 · Ran 13 tests in 5.2s (1 jobs, 14 at a time; slowest: NoTraceback 3s; cpu 3.2 s) / OK [ran] [tree b2293cb9c9457e389c43f7f5df036a5d3f0df474] [world c30dcdb9a4] (2026-12-02T23:03:38Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_guard_agent -k InFocus` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 14 at a time; slowest: InFocus 1s; cpu 1.6 s) / OK [ran] [tree b2293cb9c9457e389c43f7f5df036a5d3f0df474] [world c30dcdb9a4] (2026-12-02T23:03:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b2293cb9c945] (2026-12-02T23:10:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b2293cb9c945] (2026-12-02T23:17:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b2293cb9c945] (2026-12-02T23:17:19Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b2293cb9c945] (2026-12-02T23:17:19Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k BuilderMerge` → exit 0 · Ran 3 tests in 7.2s (1 jobs, 14 at a time; slowest: BuilderMerge 1s; cpu 6.5 s) / OK [ran] [tree 10c38e22a5c7c5c5bb38980b2625e79efcefdc13] [world c30dcdb9a4] (2026-12-02T23:18:30Z)
- (ac 2) `python3 plugin/tests/run.py test_cli -k WorktreeExclude` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 14 at a time; slowest: WorktreeExclude 1s; cpu 1.6 s) / OK [ran] [tree 10c38e22a5c7c5c5bb38980b2625e79efcefdc13] [world c30dcdb9a4] (2026-12-02T23:18:30Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_guard_agent -k LaneWorktree` → exit 0 · Ran 3 tests in 3.9s (1 jobs, 14 at a time; slowest: LaneWorktree 2s; cpu 2.6 s) / OK [ran] [tree 10c38e22a5c7c5c5bb38980b2625e79efcefdc13] [world c30dcdb9a4] (2026-12-02T23:18:30Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_brief -k ColdRival` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 14 at a time; slowest: ColdRival 1s; cpu 2.0 s) / OK [ran] [tree 10c38e22a5c7c5c5bb38980b2625e79efcefdc13] [world c30dcdb9a4] (2026-12-02T23:18:30Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k BacklogRefusal` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: BacklogRefusal 0s; cpu 1.6 s) / OK [ran] [tree 10c38e22a5c7c5c5bb38980b2625e79efcefdc13] [world c30dcdb9a4] (2026-12-02T23:18:30Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot_fix -k ResumeGates` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 14 at a time; slowest: ResumeGates 1s; cpu 2.0 s) / OK [ran] [tree 10c38e22a5c7c5c5bb38980b2625e79efcefdc13] [world c30dcdb9a4] (2026-12-02T23:18:30Z)
- (ac 7) `python3 plugin/tests/run.py test_evidence_lane -k NoTraceback` → exit 0 · Ran 13 tests in 3.5s (1 jobs, 14 at a time; slowest: NoTraceback 2s; cpu 3.0 s) / OK [ran] [tree 10c38e22a5c7c5c5bb38980b2625e79efcefdc13] [world c30dcdb9a4] (2026-12-02T23:18:30Z)
- (ac 8) `python3 plugin/tests/run.py test_lane_guard_agent -k InFocus` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: InFocus 1s; cpu 1.6 s) / OK [ran] [tree 10c38e22a5c7c5c5bb38980b2625e79efcefdc13] [world c30dcdb9a4] (2026-12-02T23:18:30Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 10c38e22a5c7] (2026-12-02T23:20:17Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 10c38e22a5c7] (2026-12-02T23:20:17Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 10c38e22a5c7] (2026-12-02T23:20:17Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 10c38e22a5c7] (2026-12-02T23:20:18Z)
- (audit intent) `builder self-review at tip 3a83367984; lead check: trunk merged, 8 criteria re-run in the lane` → 8 criterion commands pass; each member's behaviour matches its criterion [tree fc47e914b4c6] (2026-12-03T13:22:47Z)
- (audit adversary) `read fmguard and hooks diff as an adversary at tip 3a83367984` → merge exemption is merge-only with limited flags, cwd exactly the lane root, realpath, .. climb clears merge_lanes, bare folders refused via _builder_linked; no hole; no secfindings section [tree fc47e914b4c6] (2026-12-03T13:22:47Z)
- (audit edge) `builder self-review at tip 3a83367984; lead check: criteria re-run in the lane` → BuilderMerge 3, WorktreeExclude 3, LaneWorktree 3, ColdRival 2, BacklogRefusal 1, ResumeGates 2, NoTraceback 13, InFocus 1 all OK [tree fc47e914b4c6] (2026-12-03T13:22:48Z)
- (audit intent) `builder self-review at tip e165c4dd67; lead check: trunk merged, criteria and repo-shape re-run in the lane` → 8 criterion classes (WorktreeExclude, NoTraceback, BuilderMerge, ColdRival, InFocus, LaneWorktree, ResumeGates, BacklogRefusal) all OK; test_docs test_left_out test_fast_equiv 234 tests OK [tree 4b01438a4a06] (2026-12-03T20:11:46Z)
- (audit adversary) `builder self-review at tip e165c4dd67; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read fmguard.py and hooks.py diff; merge_lanes only read by _briefed_lane_merge (merge only, same flag check, cwd exactly lane root); builder lane requires .claude/worktrees/agent-* with .git link into main .git/worktrees; done/dropped lanes never; .. climb clears merge_lanes; script cache key includes merge_lanes; no hole found [tree 4b01438a4a06] (2026-12-03T20:11:47Z)
- (audit edge) `builder self-review at tip e165c4dd67; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: bare folder under worktrees refused by _builder_linked; multiple/open non-blocked records refused; load_briefs exception returns False; tests pass [tree 4b01438a4a06] (2026-12-03T20:11:48Z)
## Log
- 2026-11-26T01:50:07Z created
- 2026-12-01T03:31:05Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/tests/test_guard.py']
- 2026-12-02T16:29:19Z planning pass: wrote dissent from one model call
- 2026-12-02T21:43:01Z lane: ~/.claude/foreman.lanes/T-6653 on foreman/T-6653
- 2026-12-02T21:43:04Z focused
- 2026-12-02T21:43:04Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T21:43:21Z focused
- 2026-12-02T21:57:38Z red: T-3475 (no-focus merge under main refused), T-3732 (blocked-task lane merge refused); T-6391 found live: task evidence --timeout 3000000 / inf overflows; others red as written
- 2026-12-02T22:01:27Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/tests/test_guard.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_lane_brief.py', 'plugin/tests/test_lane_guard_agent.py', 'plugin/tests/test_evidence_lane.py']
- 2026-12-02T22:01:29Z scope widened: the Ward's lane merge exemption (fmguard, hooks: T-3475, T-3732), the init exclude (core SCRATCH_EXCLUDES, cli init: T-3702), the evidence timeout (cli: T-6391); their tests in the modules the criteria name
- 2026-12-02T22:04:39Z hypothesis: T-6392 = focus at lane creation; T-6210 = hard-bar condition; T-6370 = capacity preflight in resume; T-6115 = rival gate skipped for started plans (plan_gaps _started). Checking the touched classes now.
- 2026-12-02T22:05:56Z hypothesis: T-3475/T-3732 = the lane merge exemption only reads the build branch or a briefed lane; fixed by merge_lanes (no record, or blocked). Ruled out: writes (merge-only flag). Verified: BuilderMerge, LaneWorktree, LaneGuardAgent green.
- 2026-12-02T22:09:46Z sampo run worker: gates run at merge; running targeted modules (test_guard test_lane_guard_agent test_lanes test_lanepilot_fix test_cli test_lane_brief test_evidence_lane test_hooks) as the regression check
- 2026-12-02T22:55:26Z hypothesis: moving the cutoff/backlog/unmerged holds into _launch_holds keeps builder_brief's behaviour; resume's pre-stop _resume_capacity then refuses the holds it used to refuse after the stop (review round 2 MEDIUM). Tested by: test_lanes -k BacklogRefusal, test_lanepilot_fix, test_lanes -k resume
- 2026-12-02T23:01:54Z done
- 2026-12-02T23:02:18Z committed 26fde36d18 (13 files)
- 2026-12-02T23:02:52Z fm run: its session returned; the lane pilot reviews it
- 2026-12-03T00:15:20Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-12-04T00:40:33Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-04T00:43:44Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- A batch of eight independent Sampo backlog tickets, each a separate fix, in the likeliest-first order of guard/lane work: T-3475, T-3732, T-6392 (guard refusals in `plugin/lib/fmguard.py` / `hooks.py`), T-6370, T-6115, T-6210 (lane gates in `lanes.py`/`cli.py`), T-3702 (`.git/info/exclude`), T-6391…
- A single theme: "the Ward's task-attribution is wrong for lane worktrees". T-3732 and T-6392 are the same bug (a write or merge inside a registered lane's worktree should resolve to that lane's task), and T-3475 is its merge-specific variant. The rest are unrelated riders.
- T-3475 is design-pending ("guard design: for the user"), so the intended deliverable may be a design proposal or options note rather than code. T-3702, T-6115 and T-6370 are concrete.
- T-6391 is a mining and repro task (pull exception last lines from transcripts, write red tests), so it may mean investigation first. It may not be fixable in this pass if the transcripts are not available.
Approaches:
- Resolve the lane first, then the task, in the guard. Add one helper in `fmguard.py` that maps a path or cwd under `.claude/worktrees/agent-*` (or a registered lane beside the repo, via the registry in `lanes.py`) to its task. Use it in the Edit/Write brief gate (T-6392), the merge refusal (T-3732) …
- Preflight-then-act in `lanes.py` for `lane resume --force` (T-6370). Collect every refusal (load, backlog, leases) before the stop-builder and remove-worktree steps. Share a single `gate_check()` between `lane brief`, `lane start` and `resume` (T-6115), which also runs the missing rival read. T-621…
- `sampo init` and first `lane new` append `.claude/worktrees/` to `$(git rev-parse --git-common-dir)/info/exclude` idempotently, in `cli.py`/`lanes.py` (T-3702). Do this as a Sampo-internal write, so the Ward's no-task check never sees it.
- For T-6391, grep transcripts for the `Traceback` last lines, group them by exception, and add one red test each under `plugin/tests/` against the `task evidence` code path, then fix. Do this as a separate commit from the lane work.
Failure modes:
- The lane-to-task lookup trusts the cwd or path prefix. A symlinked or relative path, or a stale registry entry for a removed lane, gives a wrong task or a false pass. That weakens the Ward for builders: a write under `agent-X` is briefed by a task that is closed or belongs to another lane.
- Preflight in `resume --force` checks the gates, but the load or lease state changes between the check and the destructive step (or the check uses different inputs than the real gate). The resume still ends with no builder and no lane. Without a rollback path, `lanes.py` has no recovery.
- The shared gate in `lane brief` now runs the rival read (local model, then Haiku), so `brief` gets slow and costs tokens, and fails when the model is unavailable. If the rival-read failure is treated as "pass", `lane start` still refuses later, which was T-6115's complaint.
- The exclude write for T-3702 targets `.git/info/exclude` in a linked worktree, where `.git` is a file, not a directory. The path resolves wrong, or the entry is duplicated on every `lane new`. Separately, `plugin/tests/` and `fm doctor` / `workflowlint` may encode the old refusal text for T-6210 or…
## Dissent
- [x] rival reading: A single theme: "the Ward's task-attribution is wrong for lane worktrees". T-3732 and T-6392 are the same bug (a write or merge inside a registered lane's worktree should resolve to that lane's task), and T-3475 is its merge-specific variant. The rest are unrelated riders. — answered: rejected: as a single theme. T-3732 and T-6392 share the lane-worktree attribution seam, which is taken up in #4, but T-3475 is design-pending under the user's guard design, so it cannot be folded in…
- [x] rival reading: T-3475 is design-pending ("guard design: for the user"), so the intended deliverable may be a design proposal or options note rather than code. T-3702, T-6115 and T-6370 are concrete. — answered: adopted: T-3475 is design-pending, so its criterion covers only the builder-worktree-under-main case the brief states as fact, and the lane-beside-repo guard is left for the user's design. Rival: T-3…
- [x] rival reading: T-6391 is a mining and repro task (pull exception last lines from transcripts, write red tests), so it may mean investigation first. It may not be fixable in this pass if the transcripts are not available. — answered: adopted: T-6391 starts with the mining step (last line of each transcript traceback, grouped by exception). An exception that cannot be reproduced without transcripts that are not available here is r…
- [x] rival approach: Resolve the lane first, then the task, in the guard. Add one helper in `fmguard.py` that maps a path or cwd under `.claude/worktrees/agent-*` (or a registered lane beside the repo, via the registry in `lanes.py`) to its task. Use it in the Edit/Write brief gate (T-6392), the merge refusal (T-3732) … — answered: adopted: for T-3732 and T-6392 only, the lane-worktree-to-task helper goes in fmguard.py and is used by the Edit/Write gate and the merge refusal. T-3475 stays a separate check because its rule is th…
- [x] rival approach: Preflight-then-act in `lanes.py` for `lane resume --force` (T-6370). Collect every refusal (load, backlog, leases) before the stop-builder and remove-worktree steps. Share a single `gate_check()` between `lane brief`, `lane start` and `resume` (T-6115), which also runs the missing rival read. T-621… — answered: adopted: for T-6370, every refusal (load, backlog, leases) is collected before the stop-builder and remove-worktree steps. rejected: the shared gate_check() across brief, start and resume, because it…
- [x] rival approach: `sampo init` and first `lane new` append `.claude/worktrees/` to `$(git rev-parse --git-common-dir)/info/exclude` idempotently, in `cli.py`/`lanes.py` (T-3702). Do this as a Sampo-internal write, so the Ward's no-task check never sees it. — answered: adopted: T-3702 is concrete. The info/exclude append is a Sampo-internal idempotent write in cli.py or lanes.py, so the Ward's no-task check never judges it. Rival: sampo init and first lane new appe…
- [x] rival approach: For T-6391, grep transcripts for the `Traceback` last lines, group them by exception, and add one red test each under `plugin/tests/` against the `task evidence` code path, then fix. Do this as a separate commit from the lane work. — answered: adopted: group the transcript last lines by exception and write one red test per live exception under plugin/tests/. rejected: the separate commit, because Reading 1 makes the batch one commit and on…
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, done, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py… — lesson: A state …
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6682 [FIX M, active, 8 steps] Batch: Ward refuses 'sampo task evidence ID --…; A command that starts with 'sampo focus…; Fix did not hold: T-2933; On…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_guard.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
ResumeGates pinned only the load gate; a resume whose plan, rival or backlog refuses was not tested, so a refusal after the stop passed (T-10251 adds the backlog case).
## Lessons
- A destructive step's follow-up call can refuse for reasons it never checks before the step: list every gate the follow-up makes and run the gates before the first stop, not just the ones the criterion names.
## Files touched
- plugin/tests/test_evidence_lane.py
- plugin/tests/test_guard.py
- plugin/tests/test_cli.py
- plugin/tests/test_lane_guard_agent.py
- plugin/tests/test_lane_brief.py
- plugin/tests/test_lanepilot_fix.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- plugin/lib/fmguard.py
- plugin/lib/sampo/hooks.py
