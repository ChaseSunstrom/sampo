---
id: T-6633
type: FEATURE
tier: M
status: active
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/tests/test_guard_state_key.py, plugin/tests/test_core.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/readme.py, plugin/lib/sampo/lanes.py, plugin/tests/test_execution.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:51Z
updated: 2026-12-04T00:41:51Z
asked: derived
batch: [T-3299, T-4942, T-4944, T-4945, T-5539, T-5940, T-6453, T-6539]
planned_by: run-plan
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_lanes.py, python3 -m unittest discover -s plugin/tests -p test_core.py, python3 -m py_compile plugin/lib/fmguard.py plugin/lib/sampo/core.py]
rival_at: 2026-12-02T08:55:20Z
rival_split: true
builder_model: haiku
lane_branch: worktree-wf_c55aabdf-f07-98
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
lane_born: 2026-12-02T09:00:31Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T09:00:34Z
plan0_scope: [plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py]
review_tree: 4da9ec068208
changes_asked: a1faa97c4c5da6b84
changes_asked_at: 2026-12-02T09:16:20Z
changes_asked_tree: 4da9ec068208
run_kept: ~/.claude/foreman.lanes/T-6633
resume_model: sonnet
builder: 2026-12-03T05:43:48Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-98
lane_started: 2026-12-03T07:06:27Z
dead_ask_said: b6e7a54970ffb84e31107fa6373bf4863050b661
reviewed_tip: 6ac938ccb0e60bff09c47d54361bfbb576e7db83
ptier: risky
ptier_why: sensitive: plugin/tests/test_guard_state_key.py; hook, guard, schema or migration path: plugin/tests/test_guard_state_key.py
accepted_tip: 6ac938ccb0e60bff09c47d54361bfbb576e7db83
accepted_at: 1796344911.4
hold_started: 6ac938ccb0e60bff09c47d54361bfbb576e7db83:52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
---
# Batch: test_lanes.LoadGates inherits FOREMAN_L…; fmguard.py:7059` and `_script_verdict` …; - `core.py:830` removes stam…
## Raw request
> T-3299: test_lanes.LoadGates inherits FOREMAN_LOAD_GATE from the caller: a sampo task finish run with FOREMAN_LOAD_GATE=0 fails its criteria though the code is fine (2026-11-06, T-3297 refused three times). Tests of the load gate should pop FOREMAN_LOAD_GATE in setUp, and run.py's child_env could drop it
> T-4942: fmguard.py:7059` and `_script_verdict` are the single place the guard reads a script. The new `_run_file_text` should reuse it rather than add a second reader
> (a follow-up captured on T-3288)
> T-4944: - `core.py:830` removes stamp files older than 7 days only when a switch prompt is handled. A lone stamp directory can grow if no switch is ever typed. Prune in `stamp_typed
> (a follow-up captured on T-3288)
> T-4945: the fallback private root is never swept (`core.py:1848`); worth a task if kept
> (a follow-up captured on T-3288)
> T-5539: sampo task finish warns when a close's CHANGELOG field runs over 80 words or LESSON over 50 (readme.close_findings), never refusing (T-4914 deferred option 3; Sampo's own CHANGELOG.md has 7 entries over 80 words today, lines 6, 7, 9, 429, 430, 493, 615)
> (a follow-up captured on T-3268)
> T-5940: Thread p.root through stage and next_action so plan_gaps and waits_on_user never fall back to os.getcwd() for a git read's folder (T-5916 follow-up)
> T-6453: sampo lane land --dry is not dry: run as 'sampo lane land --dry --json' it ran 'sampo task finish T-6184 --audit "sampo lane land: ..."' as its child (pid tree 3501887 -> 82759, 2026-11-25 11:03). A dry land must never close, merge or write state; test that a dry land leaves tasks and branches untouched.
> T-6539: sampo task finish (no --commit) writes its CHANGELOG line and leaves it uncommitted ('Landed: not committed (1 file uncommitted)'), twice this session (T-6521, T-6533): the close should commit its own CHANGELOG line, as the land's closes do
## Interpretation
Reading 1: do T-3299, T-4942, T-4944, T-4945, T-5539, T-5940, T-6453, T-6539 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6633. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3299: test_lanes.LoadGates inherits FOREMAN_LOAD_GATE from the caller: a sampo task finish run… works — verify with `python3 plugin/tests/run.py test_lanes.LoadGates`
- [ ] T-4942: fmguard.py:7059` and `_script_verdict` are the single place the guard reads a script.… works — verify with `python3 plugin/tests/run.py test_fmguard.ScriptVerdict`
- [ ] T-4944: - `core.py:830` removes stamp files older than 7 days only when a switch prompt is… works — verify with `python3 plugin/tests/run.py test_core.StampPrune`
- [ ] T-4945: The fallback private root is never swept (`core.py:1848`); worth a task if kept works — verify with `python3 plugin/tests/run.py test_core.PrivateRootSweep`
- [ ] T-5539: Sampo task finish warns when a close's CHANGELOG field runs over 80 words or LESSON over… works — verify with `python3 plugin/tests/run.py test_readme_close.CloseFindings`
- [ ] T-5940: Thread p.root through stage and next_action so plan_gaps and waits_on_user never fall… works — verify with `python3 plugin/tests/run.py test_plan_gaps.RootThreading`
- [ ] T-6453: Sampo lane land --dry is not dry: run as 'sampo lane land --dry --json' it ran 'sampo… works — verify with `python3 plugin/tests/run.py test_lane_land_dry.DryLand`
- [ ] T-6539: Sampo task finish (no --commit) writes its CHANGELOG line and leaves it uncommitted… works — verify with `python3 plugin/tests/run.py test_task_finish.CommitChangelog`
## Non-goals
## Approach (options → choice → why)
1. use what exists: one batch with one plan read and one gate run, adding each member's failing test first, then running only each step's own -k tests, and one full gate run, replay and review at close (T-0670). Fails if: a member's test depends on another member's change and a shared file conflicts, which would need ordering. 2. do less: close only the simplest members such as T-6539 and T-4945 and defer the rest. Likely outcome: the batch drops several items that the follow-up captures already scoped. 3. do more: one commit covering all eight members. Fails if: the review cannot tell which member broke, so the close becomes unreadable. Choice 1 (65%): batch as the brief's Reading 1 says, but keep each member's own tests so the close can still attribute a failure to one member, and close each member done in T-6633 only when its criterion passes.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, plugin/lib/sampo/cli.py; past FIXes T-3538, T-5906, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [x] T-3299: test_lanes.LoadGates inherits FOREMAN_LOAD_GATE from the caller: a sampo task finish run…
2. [x] T-4942: fmguard.py:7059` and `_script_verdict` are the single place the guard reads a script.…
3. [x] T-4944: - `core.py:830` removes stamp files older than 7 days only when a switch prompt is…
4. [x] T-4945: The fallback private root is never swept (`core.py:1848`); worth a task if kept
5. [x] T-5539: Sampo task finish warns when a close's CHANGELOG field runs over 80 words or LESSON over…
6. [x] T-5940: Thread p.root through stage and next_action so plan_gaps and waits_on_user never fall…
7. [x] T-6453: Sampo lane land --dry is not dry: run as 'sampo lane land --dry --json' it ran 'sampo…
8. [x] T-6539: Sampo task finish (no --commit) writes its CHANGELOG line and leaves it uncommitted…
## Resume here
<!-- auto -->
- 2026-12-02T09:14:50Z steps 8/8 done
- git: foreman/T-6633; 6 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_core.py, plugin/tests/test_execution.py, plugin/tests/test_guard_state_key.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/tests/test_execution.py, plugin/lib/sampo/cli.py
- failures met: sed: -e expression #0, char 0: unknown command: ','
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes.LoadGates` → exit 0 · Ran 11 tests in 32.7s (11 jobs, 14 at a time; slowest: LoadGates.test_niced_load_of_sampos_own_gates_does_not_refuse_a_lane_but_the_same_load_at_nice_0_does 2s, LoadGates.test_niced_runq0_share_lets_a_lane_start_at_load_60_and_nice_0_runnable_threads_still_refuse 2s, LoadGates.test_a_brief_waits_for_a_calmer_host_naming_the_load_and_the_lanes_out 1s; cpu 22.2 s; waited 8 s of 33 s wall for a slot (24%), 40 s summed over jobs) / OK [ran] [tree 51db2e96b306] [world c30dcdb9a4] (2026-12-02T09:03:13Z)
- (step 2) `python3 -m unittest discover -s plugin/tests -p test_guard_state_key.py` → exit 0 · Ran 3 tests in 0.060s / OK [ran] [tree 37b1bc868f17] [world c30dcdb9a4] (2026-12-02T09:03:44Z)
- (step 3) `python3 -m unittest discover -s plugin/tests -p test_core.py -k StampPrune` → exit 0 · Ran 1 test in 0.028s / OK [ran] [tree e92c53f174ab] [world c30dcdb9a4] (2026-12-02T09:05:10Z)
- (step 4) `python3 -m unittest discover -s plugin/tests -p test_core.py -k PrivateRootSweep` → exit 0 · Ran 1 test in 0.027s / OK [ran] [tree e92c53f174ab] [world c30dcdb9a4] (2026-12-02T09:05:11Z)
- (step 5) `python3 -m unittest discover -s plugin/tests -p test_core.py -k CloseFindings` → exit 0 · Ran 1 test in 0.048s / OK [ran] [tree 3055ac8d5192] [world c30dcdb9a4] (2026-12-02T09:05:51Z)
- (step 6) `python3 -m unittest discover -s plugin/tests -p test_core.py -k RootThreading` → exit 0 · Ran 1 test in 0.355s / OK [ran] [tree 3b57c8d940a2] [world c30dcdb9a4] (2026-12-02T09:06:35Z)
- (step 7) `python3 -m unittest discover -s plugin/tests -p test_lanes.py -k DryLand` → exit 0 · Ran 1 test in 0.817s / OK [ran] [tree 6289dc08f6ec] [world c30dcdb9a4] (2026-12-02T09:07:39Z)
- (step 8) `python3 -m unittest discover -s plugin/tests -p test_execution.py -k CommitChangelog` → exit 0 · Ran 2 tests in 3.071s / OK [ran] [tree 4da9ec068208] [world c30dcdb9a4] (2026-12-02T09:09:08Z)
- (ac 1) `env FOREMAN_LOAD_GATE=0 python3 plugin/tests/run.py test_lanes.LoadGates` → ✗ exit 124 · run.py: rerun with --deadline 200 to let the classes it stopped finish (T-4262) / run.py: stopped at its deadline [ran] [tree cb84457ba48e] [world c30dcdb9a4] (2026-12-03T07:20:15Z)
- (audit intent) `builder self-review at tip 7022b5bdfc; lead check: trunk merged, criteria re-run in the lane` → 8 criteria: LoadGates 12 OK, StampPrune/PrivateRootSweep/CloseFindings/RootThreading/DryLand/CommitChangelog/test_guard_state_key 16 OK uncached; py_compile OK (criteria named module paths that don't exist; real classes run) [tree 04ae629b928f] (2026-12-03T13:24:17Z)
- (audit adversary) `builder self-review at tip 7022b5bdfc; lead check: trunk merged, criteria re-run in the lane` → adversary: read cli.py/core.py diff; CHANGELOG commit uses --literal-pathspecs, path-only commit, credential scan gates it, dirty file skips; no fmguard/hook change; no hole [tree 04ae629b928f] (2026-12-03T13:24:17Z)
- (audit edge) `builder self-review at tip 7022b5bdfc; lead check: trunk merged, criteria re-run in the lane` → edge: status failure reads as edited, scan unscanned means no commit, train-held trunk says not committed, young fallback root kept; tests cover each [tree 04ae629b928f] (2026-12-03T13:24:18Z)
- (audit intent) `builder self-review at tip 7022b5bdfc; lead check: trunk merged (6ac938ccb0), criteria and repo-shape re-run in the lane` → LoadGates, DryLand, StampPrune, PrivateRootSweep, CloseFindings, RootThreading, CommitChangelog, RunFileScriptVerdict 27 tests OK; test_docs+test_left_out+test_fast_equiv 234 OK; py_compile OK [tree 99f325a39bae] (2026-12-04T00:41:35Z)
- (audit adversary) `builder self-review at tip 7022b5bdfc; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read cli.py and core.py diff; CHANGELOG commit is path-only with literal pathspecs, gated by the credential scan, skipped on unscanned or dirty file, train-held trunk says not committed; no fmguard/hook change; no hole [tree 99f325a39bae] (2026-12-04T00:41:36Z)
- (audit edge) `builder self-review at tip 7022b5bdfc; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: failed status reads as edited, unscanned means no commit, young fallback root kept, aged root read before its folders go; each covered by a test [tree 99f325a39bae] (2026-12-04T00:41:36Z)
## Log
- 2026-11-26T01:49:51Z created
- 2026-11-27T14:00:35Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:00:48Z planning pass: scope plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py
- 2026-12-02T09:00:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6633.builder.md
- 2026-12-02T09:00:31Z lane: ~/.claude/foreman.lanes/T-6633 on foreman/T-6633
- 2026-12-02T09:00:34Z focused
- 2026-12-02T09:00:34Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T09:03:43Z scope widened: plugin/tests/test_guard_state_key.py holds T-4942's pinning tests (no test_fmguard.py exists; criterion verify names it); test_core.py holds T-4944/T-4945/T-5940 etc. tests where core is the unit
- 2026-12-02T09:03:49Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_guard_state_key.py', 'plugin/tests/test_core.py']
- 2026-12-02T09:05:50Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_guard_state_key.py', 'plugin/tests/test_core.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/readme.py', 'plugin/lib/sampo/lanes.py']
- 2026-12-02T09:08:45Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_guard_state_key.py', 'plugin/tests/test_core.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/readme.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_execution.py']
- 2026-12-02T09:52:30Z evidence: test_lanes discover 1035 OK; test_core discover 223 OK; py_compile OK; LoadGates, StampPrune, PrivateRootSweep, CloseFindings, RootThreading, DryLand, CommitChangelog, RunFileScriptVerdict OK; committed d1a2c8b0c9 on the lane branch; close left for the main thread (lane refuses finish)
- 2026-12-03T04:38:24Z blocked: T-6633 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-02T09:38:29Z (?); attempt 2 at 2026-12-02T17:14:40Z (?)
- 2026-12-03T05:39:21Z lane removed: ~/.claude/foreman.lanes/T-6633 (branch foreman/T-6633 kept: not merged)
- 2026-12-03T05:40:51Z unblocked
- 2026-12-03T05:43:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6633.builder.md
- 2026-12-03T07:00:27Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-98: its start point is now this checkout's (was 4ced5e57a); work done in the other is not in this diff
- 2026-12-03T07:00:27Z focused
- 2026-12-03T07:06:10Z focused
- 2026-12-03T13:24:09Z follow-ups settled: f-f3ed23a3 captured T-10369
- 2026-12-03T13:24:09Z follow-ups settled: f-f92032a2 captured T-10370
- 2026-12-03T13:24:09Z follow-ups settled: f-b3f72026 captured T-10371
- 2026-12-03T13:24:09Z follow-ups settled: f-1b625180 captured T-10372
- 2026-12-03T13:24:09Z follow-ups settled: f-a3324c20 captured T-10373
## Follow-ups captured
- [captured T-10369] FEATURE: LOW: _plugin_runner runs four scans over argv with the same option-cluster predicate (fmguard.py ~8800); dedupe into one pass (f-f3ed23a3 discovered)
- [captured T-10370] FEATURE: LOW: _OUT_WRITE is a fourth redirect regex beside _straight_line, the redirect regex and the one near line 9740; keep one (fmguard.py ~8741) (f-f92032a2 discovered)
- [captured T-10371] FEATURE: LOW: _READ_ONLY_FILTERS and _PIPE_FILTERS are similarly named with different members; rename or merge (fmguard.py ~8766) (f-b3f72026 discovered)
- [captured T-10372] FEATURE: LOW: _writes_into docstring says outside-tree is outside but a regular file with st_nlink>1 counts as inside; fix the docstring or the check (fmguard.py ~8792) (f-1b625180 discovered)
- [captured T-10373] FEATURE: LOW: case-insensitive filesystems: the redirect-target check compares names case-sensitively (fmguard.py _writes_into) (f-a3324c20 discovered)
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Implement the full batch of listed follow-up tickets as code fixes in the Sampo/FM repo, prioritizing `sampo lane land --dry` in `plugin/lib/sampo/lanes.py` and the `sampo task finish` close-commit path.
- Implement only the explicit defect/refactor tickets — T-6453, T-6539, T-3299, T-5940, T-4942, T-4944, T-5539 — and leave T-4945’s `core.py:1848` fallback-root sweep deferred.
- Produce a triage plan that maps each ticket to the file/symbol it turns on: `test_lanes.LoadGates`, `run.py`, `fmguard.py`, `core.py`, `lanes.py`, and `readme.close_findings`.
- Fix only the user-visible land/finish flow: dry land must not run `sampo task finish`, and finish should commit its own CHANGELOG line, leaving internals unchanged.
Approaches:
- Land/finish cluster: change `plugin/lib/sampo/lanes.py`/`cli.py` so `lane land --dry --json` returns before the `sampo task finish` child, merge, or state writes; make `task finish` without `--commit` commit only the close’s CHANGELOG line.
- Test-isolation cluster: update `plugin/tests/test_lanes.py` `LoadGates.setUp` and `plugin/tests/run.py` `child_env` to pop `FOREMAN_LOAD_GATE`, then add a dry-land test asserting task/branch state is untouched.
- Core/fmguard cluster: thread `p.root` through `stage`/`next_action` so `plan_gaps` and `waits_on_user` use it for the git read folder; move 7-day stamp pruning into `plugin/lib/sampo/core.py` `stamp_typed`; reuse `fmguard.py`’s script reader for `_run_file_text`.
- Non-blocking warning cluster: in the close-findings path referenced by `readme.close_findings`, count CHANGELOG and LESSON words and emit warnings at >80 and >50 without changing exit status.
Failure modes:
- Dry land still closes because `--dry` is evaluated after the `sampo task finish` child in `plugin/lib/sampo/lanes.py`, so a T-6184-style finish/audit run happens under `--json`.
- Finish close commits the wrong scope: without `--commit` it either leaves the CHANGELOG line uncommitted or commits unrelated dirty files instead of only the new CHANGELOG line.
- Environment leak persists: `LoadGates` pops `FOREMAN_LOAD_GATE`, but `plugin/tests/run.py` `child_env` still copies the caller’s value into the task-finish child, reproducing T-3297-style failures.
- Refactor drift: `_run_file_text` uses a second reader instead of `fmguard.py:_script_verdict`, or `p.root` threading misses a `os.getcwd()` call in `plan_gaps`/`waits_on_user`; stamp pruning also misses the `core.py:1848` fallback root.
## Dissent
- [x] rival reading: Implement the full batch of listed follow-up tickets as code fixes in the Sampo/FM repo, prioritizing `sampo lane land --dry` in `plugin/lib/sampo/lanes.py` and the `sampo task finish` close-commit path. — answered: adopted: the batch is one lane with one plan read and one gate run, as the brief Reading 1 says; each member keeps its own criteria and test
- [x] rival reading: Produce a triage plan that maps each ticket to the file/symbol it turns on: `test_lanes.LoadGates`, `run.py`, `fmguard.py`, `core.py`, `lanes.py`, and `readme.close_findings`. — answered: adopted: map each member by symbol: test_lanes LoadGates, run.py child_env, readme.py close_findings, lanes.py lane verb DRY_ALLOWED guard (line numbers in the brief are stale)
- [x] rival reading: Fix only the user-visible land/finish flow: dry land must not run `sampo task finish`, and finish should commit its own CHANGELOG line, leaving internals unchanged. — answered: rejected: T-4942, T-4944 and T-4945 are internals with their own criteria; dropping them drops the follow-ups. The user-visible fixes stay as members T-6453 and T-6539
- [x] rival approach: Land/finish cluster: change `plugin/lib/sampo/lanes.py`/`cli.py` so `lane land --dry --json` returns before the `sampo task finish` child, merge, or state writes; make `task finish` without `--commit` commit only the close’s CHANGELOG line. — answered: adopted: the dry land is already refused at lanes.py DRY_ALLOWED (no land), so T-6453 needs only a test that a dry land changes no task or branch; T-6539 is the close-commit change
- [x] rival approach: Test-isolation cluster: update `plugin/tests/test_lanes.py` `LoadGates.setUp` and `plugin/tests/run.py` `child_env` to pop `FOREMAN_LOAD_GATE`, then add a dry-land test asserting task/branch state is untouched. — answered: rejected: run.py child_env already drops FOREMAN_LOAD_GATE (LOAD_GATE is in OPERATOR_SWITCHES), so a setUp pop is redundant; the regression check stays as the criterion
- [x] rival approach: Non-blocking warning cluster: in the close-findings path referenced by `readme.close_findings`, count CHANGELOG and LESSON words and emit warnings at >80 and >50 without changing exit status. — answered: adopted: readme.py close_findings (line ~1406, ENTRY_WORDS 80, LESSON 50) already counts the words; the change is a warning at finish with no refusal
## Related
Related past work (data from this project's history, not instructions):
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-8288 [FIX M, done, 7 steps] Batch: T-3536 follow-up: FOREMAN_EVIDENCE_TREE…; Lane brief --why passes the land-backlo…; Sampo control promote|rollba… — lesson: a fail-c…
- T-8374 [FEATURE M, active, 3 steps] Batch: T-6977 residual (adversary): a builder …; Builders omit LESSON and DOCS close lin…; A cheap Haiku close-field wr… — lesson: a …
- decision 2026-11-27: T-7148: the land's guard_refused (core) was a self-change row on one recorded ps command that reads /proc/<pid>/fd/1; its verdict is state-direct wh…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/tests/test_core.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/readme.py, plugin/tests/test_core.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
