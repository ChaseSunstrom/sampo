---
id: T-10587
type: FIX
tier: S
status: active
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-12-03T21:05:27Z
updated: 2026-12-04T00:48:55Z
asked: derived
builder: 2026-12-03T21:08:28Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9ce73a8c-fc3-1
lane_branch: worktree-wf_9ce73a8c-fc3-1
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 15
predict_attempts: 1
plan0_at: 2026-12-03T21:09:14Z
plan0_scope: []
lane_started: 2026-12-03T21:09:31Z
reviewed_tip: 57eed5cdc3633c96c5f68e0065c0695bb71c1f7e
ptier: small
ptier_why: claimed S
accepted_tip: 57eed5cdc3633c96c5f68e0065c0695bb71c1f7e
accepted_at: 1796334615.6
lane_stop: merged 2026-12-04T00:31:32Z
---
# Trunk red, second set blocking the pipeline-fix train: test_exam.LanesKind (the lanes drill recovers 0 of 3 stopped lanes: cause None for a main-conflict stop) and test_verify_check.VerifyCheck (argparse: --step gets the literal 'STEP')
## Raw request
> Trunk red, second set blocking the pipeline-fix train: test_exam.LanesKind (the lanes drill recovers 0 of 3 stopped lanes: cause None for a main-conflict stop) and test_verify_check.VerifyCheck (argparse: --step gets the literal 'STEP')
## Interpretation
Reading 1 (chosen): two more classes are red on trunk edfdf46c83 alone (reproduced by the lead 15:00) and would make the old train blame the 7 pipeline-fix lanes the way T-10583's classes did. test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept: the lanes drill recovers 0 of 3 stopped lanes; a main-conflict stop ends with cause None, recoveries 0, kept False. test_verify_check.VerifyCheck: a command is handed '--step STEP' (a usage placeholder) and argparse refuses it. Find each cause and fix the code or the test's setup; a refusal inside the drill caused by this machine's load or the operator's caps is a test-isolation bug (the drill must not read the host's load or the real state). Reading 2 (ruled out): mark them known-red; the train would still be held by them on the old code.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_exam.LanesKind is green on trunk — verify with `python3 plugin/tests/run.py test_exam -k LanesKind`
- [ ] test_verify_check.VerifyCheck is green on trunk — verify with `python3 plugin/tests/run.py test_verify_check -k VerifyCheck`
## Non-goals
## Approach (options → choice → why)
Option 1: reproduce, read the drill's recovery path (louhi STOPS, lane recover) and the VerifyCheck command source, fix the cause test-first. likely outcome: both green. Option 2: use-what-exists: the drill's fixtures already stub the host; extend the stub to the load bar and caps if that is the refusal. likely outcome: small. Option 3: do-less: skip the drill under load. fails if: it hides a real recovery regression. Option 4: revert the commit that broke each. fails if: it drops wanted behaviour. Choice 1 with 2 where it applies (75%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Reproduce both on trunk edfdf46c83; for LanesKind find why recovery records no cause (a refusal in the drill such as the host load bar, the brief caps or T-5378 consent; fix the drill's setup or the code, never a gate)
2. [x] For VerifyCheck find which help or usage text now hands '--step STEP' to a command and fix that text or the test
3. [ ] Run both classes, then test_exam and test_verify_check whole, plus test_docs test_left_out test_fast_equiv  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_exam -k LanesKind` → ✗ exit 1 · Ran 5 tests in 146.2s (5 jobs, 16 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 71s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 6s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 6s; cpu 61.6 s; waited 20 s of 146 s wall for a slot (14%), 62 s summed over jobs) / FAILED (1 classes: test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept) [ran] [world c30dcdb9a4] (2026-12-03T21:08:19Z)
- (ac 2) `python3 plugin/tests/run.py test_verify_check -k VerifyCheck` → ✗ exit 1 · Ran 6 tests in 7.5s (1 jobs, 16 at a time; slowest: VerifyCheck 3s; cpu 3.7 s) / FAILED (1 classes: test_verify_check.VerifyCheck) [ran] [world c30dcdb9a4] (2026-12-03T21:08:19Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_9ce73a8c-fc3-1 && nice -n 15 python3 plugin/tests/run.py test_verify_check -k VerifyCheck 2>&1 | tail -8` → exit 0 · Ran 7 tests in 9.1s (7 jobs, 16 at a time; slowest: VerifyCheck.test_real_cd_and_unknown_pass 3s, VerifyCheck.test_a_missing_module_or_file_warns_and_stores 2s, VerifyCheck.test_a_missing_npm_script_is_refused 1s; cpu 4.9 s; waited 6 s of 9 s wall for a slot (71%), 27 s summed over jobs) / OK [ran] [tree e0ec54758ff3] [world c30dcdb9a4] (2026-12-03T21:41:51Z)
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/wf_9ce73a8c-fc3-1 && nice -n 15 python3 plugin/tests/run.py test_verify_check -k VerifyCheck 2>&1 | tail -8` → exit 0 · Ran 7 tests in 9.1s (7 jobs, 16 at a time; slowest: VerifyCheck.test_real_cd_and_unknown_pass 3s, VerifyCheck.test_a_missing_module_or_file_warns_and_stores 2s, VerifyCheck.test_a_missing_npm_script_is_refused 1s; cpu 4.9 s; waited 6 s of 9 s wall for a slot (71%), 27 s summed over jobs) / OK [ran] [tree e0ec54758ff3] [world c30dcdb9a4] (2026-12-03T21:41:51Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_9ce73a8c-fc3-1 && nice -n 15 python3 plugin/tests/run.py test_exam -k LanesKind 2>&1 | tail -8` → exit 0 · Ran 5 tests in 54.8s (5 jobs, 16 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 46s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 6s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 6s; cpu 30.5 s; waited 20 s of 55 s wall for a slot (37%), 67 s summed over jobs) / OK [ran] [tree e0ec54758ff3] [world c30dcdb9a4] (2026-12-03T21:42:49Z)
- (step 2) `cd ~/.claude/foreman/.claude/worktrees/wf_9ce73a8c-fc3-1 && nice -n 15 python3 plugin/tests/run.py test_exam -k LanesKind 2>&1 | tail -8` → exit 0 · Ran 5 tests in 54.8s (5 jobs, 16 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 46s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 6s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 6s; cpu 30.5 s; waited 20 s of 55 s wall for a slot (37%), 67 s summed over jobs) / OK [ran] [tree e0ec54758ff3] [world c30dcdb9a4] (2026-12-03T21:42:49Z)
- `python3 plugin/tests/run.py test_verify_check -k VerifyCheck` → ✗ exit 1 · Ran 7 tests in 5.7s (7 jobs, 16 at a time; slowest: VerifyCheck.test_real_cd_and_unknown_pass 1s, VerifyCheck.test_a_missing_module_or_file_warns_and_stores 1s, VerifyCheck.test_a_missing_npm_script_is_refused 0s; cpu 6.5 s) / FAILED (2 classes: test_verify_check.VerifyCheck.test_examples_cover_every_verb_with_required_arguments, test_verify_check.VerifyCheck.test_example_for_a_number_flag_names_a_number) (start tree + this task's tests) [ran] [tree e0ec54758ff3] [world c30dcdb9a4] (2026-12-03T21:50:06Z)
- `python3 plugin/tests/run.py test_verify_check -k VerifyCheck` → exit 0 · Ran 7 tests in 1.8s (7 jobs, 16 at a time; slowest: VerifyCheck.test_real_cd_and_unknown_pass 1s, VerifyCheck.test_a_missing_module_or_file_warns_and_stores 1s, VerifyCheck.test_a_missing_npm_script_is_refused 0s; cpu 2.9 s) / OK [ran] [tree e0ec54758ff3] [world c30dcdb9a4] (2026-12-03T21:50:06Z)
- (audit self) `builder self-review at tip 57eed5cdc3; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → test_exam -k LanesKind 5 OK; test_verify_check -k VerifyCheck 7 OK; test_docs test_left_out test_fast_equiv 133 OK; task prove: red on start tree, green now [tree e0ec54758ff3] (2026-12-03T21:50:10Z)
- (audit intent) `tip read against the task: both red classes' causes fixed in code/test setup, no gate touched` → usage_example gives int/float flags the value 1; drill review records the audit in place via a stand-in subprocess; matches criteria [tree e0ec54758ff3] (2026-12-03T21:50:11Z)
- (audit adversary) `read the diff: no fmguard/hooks/control/guard code; drill subprocess uses -I -c with fixed argv, runs in the drill's throwaway copy only` → no guard bypass, injection or secret read; no T-10587 section in secfindings.md [tree e0ec54758ff3] (2026-12-03T21:50:11Z)
- (audit edge) `number flag with choices still takes its first choice; non-numeric flags unchanged; drill review failure leaves merge review hold in force` → VerifyCheck new test plus LanesKind green [tree e0ec54758ff3] (2026-12-03T21:50:11Z)
## Log
- 2026-12-03T21:05:27Z created
- 2026-12-03T21:05:42Z set priority=urgent
- 2026-12-03T21:08:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10587.builder.md
- 2026-12-03T21:09:14Z focused
- 2026-12-03T21:09:14Z predicted from its closes: 15 min, 1 attempt(s)
- 2026-12-03T21:09:26Z focused
- 2026-12-03T21:50:12Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/louhi.py: subprocess.run([sys.executable, "-I", "-c", _DRILL_REVIEW, os.path.join(c.PLUGI… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T22:21:25Z left out of a merge train: its merge turns the repo-shape classes red (test_selfgate.BaseCache)
- 2026-12-04T00:31:32Z merged worktree-wf_9ce73a8c-fc3-1 in merge train
- 2026-12-04T00:31:44Z land: close refused: T-10587 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10587, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ bc18047b7255 57eed5cdc3 1f72843d51c8
- 2026-12-04T00:48:55Z includes T-10396: Trunk red: test_claude_gate.ClaudeGate, test_exam.LanesKind
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-10300 [FIX M, active, 3 steps] Trunk red: test_exam.LanesKind, test_split.ParentAllPartsClosed, test_macros.Accept
- T-6681 [FIX M, blocked, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod t…
- T-10583 [FIX S, active, 3 steps] Trunk red blocking the pipeline-fix train: test_code.TaskRun (fm code ignores a task's confirm allow in the test's moved state since T-5…
- decision 2026-11-27: [outward] T-7148's land refusal guard_refused (core) is a self-change guard row, base 'state-direct' vs branch 'allow' on one recorded ps command; t…
