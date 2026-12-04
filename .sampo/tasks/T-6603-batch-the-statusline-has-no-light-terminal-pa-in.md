---
id: T-6603
type: FEATURE
tier: M
status: planned
priority: normal
scope: [install.sh, plugin/hooks/statusline, plugin/hooks/subagent-statusline, plugin/tests/test_statusline_ui.py, plugin/tests/test_install.py, plugin/lib/sampo/cli.py, README.md, plugin/tests/test_safe_close_gaps.py, plugin/lib/sampo/core.py, plugin/tests/test_guard.py, plugin/tests/test_batch_pins.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:27Z
updated: 2026-12-03T13:41:28Z
asked: derived
batch: [T-3032, T-3880, T-3942, T-4721, T-4730, T-4755, T-4759, T-4903]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_statusline_ui.py -q, python3 -m pytest plugin/tests/test_install.py -q, sh -n install.sh]
rival_at: 2026-12-02T11:17:50Z
rival_split: true
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
lane_born: 2026-12-02T16:34:47Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T16:34:51Z
plan0_scope: [install.sh, plugin/hooks/statusline, plugin/hooks/subagent-statusline, plugin/tests/test_statusline_ui.py, plugin/tests/test_install.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-6603
resume_why: its builder stopped with nothing running in its lane for 0.5 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-12-02T17:14:34Z]
base_note: Calibration: this plan states Choice 65% where FEATURE M closes (969) held on the first finish 96% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
---
# Batch: The statusline has no light-terminal pa…; - `install.sh` labels two steps "6" (li…; - `refs/sampo/safe/*` has no…
## Raw request
> T-3032: the statusline has no light-terminal path at all, which is worth its own task
> (noticed by an agent; research T-2876-audit)
> T-3880: - `install.sh` labels two steps "6" (lines 209 and 241)
> (noticed by an agent; research T-3874-recon)
> T-3942: - `refs/sampo/safe/*` has no cleanup when a lane is removed, so the refs keep their objects forever
> (noticed by an agent; research T-3926-rereview)
> T-4721: - Nothing starts a runner for pending-only post-merge records except `pm_spawn`, so there is no periodic recovery sweep. This is worth its own task
> (noticed by an agent; research T-4718-review)
> T-4730: - `task done` skips the finish-only safe_gaps, so the close-time gaps need one shared list
> (noticed by an agent; research T-4712-review)
> T-4755: core.add_rule`'s compile check misses `OverflowError` patterns such as `a{99999999999}`, per the builder's own test comment. Worth a task to reject them when a rule is added
> (noticed by an agent; research T-4154-review)
> T-4759: fmguard.py:6361` and `:6378` are the only places that tell the agent `sampo rule add` stays open. A catastrophic pattern added by an agent can only be removed by the user, and no test pins it
> (noticed by an agent; research T-4154-review2)
> T-4903: _commit_task(dry=True)` runs `git add` then `git reset` on the user's real index (cli.py:3056-3061), which can unstage the user's own staged files; it deserves its own task
> (noticed by an agent; research T-4147-review)
## Interpretation
Reading 1: do T-3032, T-3880, T-3942, T-4721, T-4730, T-4755, T-4759, T-4903 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6603. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3032: The statusline has no light-terminal path at all, which is worth its own task works — verify with `pytest -q -k 'T_3032 or light_terminal'`
- [ ] T-3880: - `install.sh` labels two steps "6" (lines 209 and 241) works — verify with `pytest -q -k 'T_3880 or install_step_labels'`
- [ ] T-3942: - `refs/sampo/safe/*` has no cleanup when a lane is removed, so the refs keep their… works — verify with `pytest -q -k 'T_3942 or safe_refs_cleanup'`
- [ ] T-4721: - Nothing starts a runner for pending-only post-merge records except `pm_spawn`, so… works — verify with `pytest -q -k 'T_4721 or pending_sweep'`
- [ ] T-4730: - `task done` skips the finish-only safe_gaps, so the close-time gaps need one shared list works — verify with `pytest -q -k 'T_4730 or shared_gap_list'`
- [ ] T-4755: core.add_rule`'s compile check misses `OverflowError` patterns such as `a{99999999999}`,… works — verify with `pytest -q -k 'T_4755 or overflow_rule'`
- [ ] T-4759: fmguard.py:6361` and `:6378` are the only places that tell the agent `sampo rule add`… works — verify with `pytest -q -k 'T_4759 or rule_add_warning'`
- [ ] T-4903: _commit_task(dry=True)` runs `git add` then `git reset` on the user's real index… works — verify with `pytest -q -k 'T_4903 or dry_commit_index'`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse the existing test suite and gate runner, with one shared plan read and one gate run for all eight members. Each member's own -k tests are written first, together. fails if: the new tests share fixtures and one member's change breaks another member's gate. 2. do less: close only the four smallest members (T-3880, T-3032, T-4730, T-4903) and leave the other four open for a later plan. likely outcome: four tasks stay open and need a second plan read and gate run. 3. one at a time: run each member as its own task with its own plan read, gate run and review. likely outcome: about eight times the gate and review cost, with no gain in correctness. Choice 1 (65%): the members touch different modules, so shared gating is cheap and the per-step -k runs keep failures isolated. The risk is fixture collisions, which the -k runs will expose early.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for install.sh, plugin/hooks/statusline, plugin/hooks/subagent-statusline, plugin/tests/test_statusline_ui.py, plugin/tests/test_install.py.
## Execution prompt
## Steps
1. [x] T-3032: The statusline has no light-terminal path at all, which is worth its own task
2. [x] T-3880: - `install.sh` labels two steps "6" (lines 209 and 241)
3. [x] T-3942: - `refs/sampo/safe/*` has no cleanup when a lane is removed, so the refs keep their…
4. [x] T-4721: - Nothing starts a runner for pending-only post-merge records except `pm_spawn`, so…
5. [x] T-4730: - `task done` skips the finish-only safe_gaps, so the close-time gaps need one shared list
6. [x] T-4755: core.add_rule`'s compile check misses `OverflowError` patterns such as `a{99999999999}`,…
7. [x] T-4759: fmguard.py:6361` and `:6378` are the only places that tell the agent `sampo rule add`…
8. [x] T-4903: _commit_task(dry=True)` runs `git add` then `git reset` on the user's real index…
## Resume here
<!-- auto -->
- 2026-12-02T16:39:14Z step 2/8: T-3880: - `install.sh` labels two steps "6" (lines 209 and 241)
- git: foreman/T-6603; 5 uncommitted: README.md, install.sh, plugin/hooks/statusline, plugin/tests/test_statusline_ui.py, plugin/tests/test_zz_debug_tmp.py
- touched since last checkpoint: plugin/hooks/statusline, install.sh, README.md, plugin/tests/test_statusline_ui.py, plugin/tests/test_zz_debug_tmp.py
## Docs impact
## Verification evidence
- (step 1) `python3 -m pytest plugin/tests/test_statusline_ui.py -q` → exit 0 · ..........                                                               [100%] / 10 passed in 3.46s [ran] [tree 3d9108fd6800] [world c30dcdb9a4] (2026-12-02T16:40:31Z)
- (step 2) `python3 -m pytest plugin/tests/test_install.py -q -k T_3880` → exit 0 · .                                                                        [100%] / 1 passed, 15 deselected in 0.11s [ran] [tree 3d9108fd6800] [world c30dcdb9a4] (2026-12-02T16:40:33Z)
- (step 3) `python3 -m pytest plugin/tests/test_batch_pins.py -q -k 'T_3942 or safe_refs_cleanup'` → exit 0 · . [100%] / 1 passed, 3 deselected, 248 subtests passed in 0.63s [ran] [tree acd5e185c45b] [world c30dcdb9a4] (2026-12-02T16:43:22Z)
- (step 4) `python3 -m pytest plugin/tests/test_batch_pins.py -q -k 'T_4721 or pending_sweep'` → exit 0 · .                                                                        [100%] / 1 passed, 3 deselected in 0.49s [ran] [tree acd5e185c45b] [world c30dcdb9a4] (2026-12-02T16:43:24Z)
- (step 5) `python3 -m pytest plugin/tests/test_safe_close_gaps.py -q -k 'T_4730 or shared_gap_list'` → exit 0 · ..                                                                       [100%] / 2 passed in 0.70s [ran] [tree acd5e185c45b] [world c30dcdb9a4] (2026-12-02T16:43:26Z)
- (step 6) `python3 -m pytest plugin/tests/test_batch_pins.py -q -k 'T_4755 or overflow_rule'` → exit 0 · .                                                                    [100%] / 1 passed, 3 deselected, 4 subtests passed in 0.54s [ran] [tree acd5e185c45b] [world c30dcdb9a4] (2026-12-02T16:43:28Z)
- (step 7) `python3 -m pytest plugin/tests/test_guard.py -q -k 'T_4759 or rule_add_warning'` → exit 0 · .                                                                     [100%] / 1 passed, 378 deselected, 3 subtests passed in 0.28s [ran] [tree acd5e185c45b] [world c30dcdb9a4] (2026-12-02T16:43:30Z)
- (step 8) `python3 -m pytest plugin/tests/test_batch_pins.py -q -k 'T_4903 or dry_commit_index'` → exit 0 · .                                                                        [100%] / 1 passed, 3 deselected in 0.58s [ran] [tree acd5e185c45b] [world c30dcdb9a4] (2026-12-02T16:43:32Z)
## Log
- 2026-11-26T01:49:27Z created
- 2026-11-27T14:16:56Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:17:05Z planning pass: scope install.sh, plugin/hooks/statusline, plugin/hooks/subagent-statusline, plugin/tests/test_statusline_ui.py, plugin/tests/test_install.py
- 2026-12-02T16:34:35Z planning pass: wrote dissent from one model call
- 2026-12-02T16:34:47Z lane: ~/.claude/foreman.lanes/T-6603 on foreman/T-6603
- 2026-12-02T16:34:51Z focused
- 2026-12-02T16:34:51Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T16:35:13Z focused
- 2026-12-02T16:40:33Z scope: README.md line 184 --no-native says step 8 to match the renumbered install.sh step (T-3880 doc reference)
- 2026-12-02T16:41:16Z set scope=['install.sh', 'plugin/hooks/statusline', 'plugin/hooks/subagent-statusline', 'plugin/tests/test_statusline_ui.py', 'plugin/tests/test_install.py', 'plugin/lib/sampo/cli.py', 'README.md']
- 2026-12-02T16:41:20Z scope widened: cli.py (T-4730 shared _safe_close_gaps for task done and finish) and README.md (T-3880 step 8 doc reference)
- 2026-12-02T16:41:36Z set scope=['install.sh', 'plugin/hooks/statusline', 'plugin/hooks/subagent-statusline', 'plugin/tests/test_statusline_ui.py', 'plugin/tests/test_install.py', 'plugin/lib/sampo/cli.py', 'README.md', 'plugin/tests/test_safe_close_gaps.py', 'plugin/lib/sampo/core.py']
- 2026-12-02T16:42:14Z set scope=['install.sh', 'plugin/hooks/statusline', 'plugin/hooks/subagent-statusline', 'plugin/tests/test_statusline_ui.py', 'plugin/tests/test_install.py', 'plugin/lib/sampo/cli.py', 'README.md', 'plugin/tests/test_safe_close_gaps.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_guard.py']
- 2026-12-02T16:43:02Z set scope=['install.sh', 'plugin/hooks/statusline', 'plugin/hooks/subagent-statusline', 'plugin/tests/test_statusline_ui.py', 'plugin/tests/test_install.py', 'plugin/lib/sampo/cli.py', 'README.md', 'plugin/tests/test_safe_close_gaps.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_batch_pins.py']
- 2026-12-03T05:58:44Z lane removed: ~/.claude/foreman.lanes/T-6603 (branch foreman/T-6603 kept: not merged)
- 2026-12-03T06:00:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6603.builder.md
- 2026-12-03T08:09:59Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-109: its start point is now this checkout's (was 411e87d4a); work done in the other is not in this diff
- 2026-12-03T08:09:59Z focused
- 2026-12-03T08:12:17Z focused
- 2026-12-03T13:41:28Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-109 (branch foreman/T-6603 kept: not merged)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **File each note as its own follow-up task (likeliest).** Each line says "worth its own task" or "deserves its own task", so the job is to record T-3032, T-3880, T-3942, T-4721, T-4730, T-4755, T-4759 and T-4903 under `.sampo/tasks/` and keep the "research T-…" provenance. No code changes.
- **Fix all eight now.** Each note names a concrete defect: `install.sh` step numbering, `core.add_rule` overflow, `_commit_task(dry=True)` in `cli.py`, and so on. This is less likely, because the wording is about scoping tasks.
- **Triage and merge before filing.** T-4755 and T-4759 both come from T-4154 research and both concern `sampo rule add`. T-4721 and T-4730 both concern the post-merge/finish path. The ask could be to file fewer, grouped tasks.
- **Check that each claim still holds at HEAD cf9abf89, then file only the live ones.** The notes cite line numbers from older reviews.
Approaches:
- **Use the task CLI, one task per note.** First check whether `.sampo/tasks/T-3032` (and the rest) or `.sampo/archive/` already holds that ID. If it does, update that task instead of creating a new one. Use the `task` subcommand in `plugin/lib/sampo/cli.py` so ID allocation and the file format come …
- **Verify, then file.** Before filing, grep each claim:
- `install.sh` around lines 209 and 241;
- the `cli.py:3056-3061` add/reset sequence;
Failure modes:
- **Stale line references.** HEAD moves and `fmguard.py` and `cli.py` are among the most-changed files. Citing `fmguard.py:6361/:6378` or `cli.py:3056-3061` verbatim can point at the wrong code, so the tasks should cite symbols as well.
- **ID collision or overwrite.** The T-numbers are already assigned, and the tasks or archive trees may hold them. Writing a file directly, or having the CLI allocate a fresh ID, would duplicate or clobber an existing task. It would also break the link from the research ID.
- **Mangled note text.** T-4755 and T-4759 open mid-markdown (`core.add_rule\`'s…`, `fmguard.py:6361\``) and T-3880, T-3942 and T-4721 keep a leading "- ". Copying them as titles gives broken, unreadable tasks, so titles need rewriting.
- **Side effects while checking the T-4903 claim.** Reproducing `_commit_task(dry=True)` in the real working tree would run `git add` and `git reset` on a real index and could unstage someone's files. Reproduce it only in a scratch repo, and note that this directory is not a git repository.
## Dissent
- [x] rival reading: **File each note as its own follow-up task (likeliest).** Each line says "worth its own task" or "deserves its own task", so the job is to record T-3032, T-3880, T-3942, T-4721, T-4730, T-4755, T-4759 and T-4903 under `.sampo/tasks/` and keep the "research T-…" provenance. No code changes. — answered: rejected: the brief closes each member done in T-6603, so filing them as follow-ups would leave the batch unfinished. Each member is fixed here with its own -k test. For: rival reading: file each not…
- [x] rival reading: **Fix all eight now.** Each note names a concrete defect: `install.sh` step numbering, `core.add_rule` overflow, `_commit_task(dry=True)` in `cli.py`, and so on. This is less likely, because the wording is about scoping tasks. — answered: adopted: this is the batch the plan takes. Each named defect (install.sh step labels, add_rule overflow, the dry-run index reset in _commit_task, and the others) is fixed in this task with its own cr…
- [x] rival reading: **Triage and merge before filing.** T-4755 and T-4759 both come from T-4154 research and both concern `sampo rule add`. T-4721 and T-4730 both concern the post-merge/finish path. The ask could be to file fewer, grouped tasks. — answered: adopted: members that share an area (T-4755 and T-4759 on sampo rule add; T-4721 and T-4730 on the post-merge and finish path) are grouped for one plan read and one gate run, but each keeps its own c…
- [x] rival reading: **Check that each claim still holds at HEAD cf9abf89, then file only the live ones.** The notes cite line numbers from older reviews. — answered: adopted: each claim is checked against HEAD before its red test is written, and a claim that no longer holds is closed with the evidence instead of being fixed. For: rival reading: check that each cl…
- [x] rival approach: **Use the task CLI, one task per note.** First check whether `.sampo/tasks/T-3032` (and the rest) or `.sampo/archive/` already holds that ID. If it does, update that task instead of creating a new one. Use the `task` subcommand in `plugin/lib/sampo/cli.py` so ID allocation and the file format come … — answered: rejected: this task fixes the members rather than filing them, so no new task record is created per note; the existing IDs are updated in place, and an ID already in .sampo/archive/ is checked first.…
- [x] rival approach: **Verify, then file.** Before filing, grep each claim: — answered: adopted: each claim is grepped at HEAD before any edit, so a note whose cited code has moved is closed with the evidence rather than changed blindly. For: rival approach: verify each claim by grep, t…
- [x] rival approach: the `cli.py:3056-3061` add/reset sequence; — answered: adopted: the dry run must not write the user's real index, so the add and reset sequence at cli.py:3056-3061 is replaced with a check that leaves the index as it was. For: rival approach: the cli.py:…
## Related
Related past work (data from this project's history, not instructions):
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-6633 [FEATURE M, active, 8 steps] Batch: test_lanes.LoadGates inherits FOREMAN_L…; fmguard.py:7059` and `_script_verdict` …; - `core.py:830` removes stam…
- T-8437 [FIX M, done, 2 steps] Batch: The intent audit reviewer still Reads t…; Builders and fixers cannot read their b… — lesson: A file a builder reads must sit in its …
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agents.py, plugin/tests/test_aud…
## Preflight
Changed in scope since this was planned (2026-11-26): README.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_guard.py; re-ground the plan against them before editing
