---
id: T-9057
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/tests/test_guard_sampo.py]
depends_on: []
source: discovered
created: 2026-11-30T20:31:16Z
updated: 2026-12-03T05:22:32Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_lanes -k Cache, sampo research show brainstorm-20261130-intelligence]
base: e3ceefca3feacc32b55d175f94178512080bccb4
base_tree: 8b32f444761e63010b1d718fadac479204c7cf44
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-30T20:32:23Z
plan0_scope: [plugin/lib/fmguard.py, plugin/lib/sampo/cli.py]
builder_model: haiku
review_tree: b8da22c31a46
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T21:13:57Z
changes_asked_tree: b8da22c31a46
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, shell=True; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
verified: strong
builder_returned: 2026-11-30T21:13:36Z
returned_tip: 83ddf83f2cd50ac86708165226e9afcf04f572dd
pilot_tip: 83ddf83f2cd50ac86708165226e9afcf04f572dd
pilot_inputs: cdb268fe4ed447b124a4ae3f91afadc462811ebce68a4c11dd5a9db0ea4198b6
pilot_code: 576f6194dca2
pilot_ok: [adversary:83ddf83f2cd50ac86708165226e9afcf04f572dd, operator:83ddf83f2cd50ac86708165226e9afcf04f572dd]
pilot_reason: 
pilot_for: 2026-11-30T21:13:36Z
deferred_to: T-9084
deferred_tree: b8da22c31a46
pilot_done_at: 2026-12-01T03:27:17Z
pilot_exc_tip: 83ddf83f2cd50ac86708165226e9afcf04f572dd
pilot_exc_tries: 3
pilot_exc_code: 9bd9ddc77bdd
pilot_exc_at: 2026-12-01T03:27:17Z
pilot_done_for: 2026-11-30T21:13:36Z
pilot_done_tip: 83ddf83f2cd50ac86708165226e9afcf04f572dd
pilot_outcome: accepted
reviewed_tip: 83ddf83f2cd50ac86708165226e9afcf04f572dd
accepted_tip: 83ddf83f2cd50ac86708165226e9afcf04f572dd
accepted_at: 1796131808.7
lane_stop: merged 2026-12-01T14:04:00Z
---
# Guard false positives: 'sampo batch --help' refused as 'sets a name built at run time'; a builder's run.py --deadline refused as 'sets TMPDIR'; sampo capture piped to tail refused
## Raw request
> Guard false positives: 'sampo batch --help' refused as 'sets a name built at run time'; a builder's run.py --deadline refused as 'sets TMPDIR'; sampo capture piped to tail refused
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] 'sampo batch --help', 'sampo capture ... | tail -3' and 'python3 plugin/tests/run.py test_serve -k x --deadline 400' are allowed; a real state-moving assignment (FOREMAN_STATE=... sampo x) is still refused — verify with `python3 plugin/tests/run.py test_guard -k state_move_false`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test with the three commands and one real refusal
2. [x] Fix the state-move matcher at its cause
3. [x] Green: test_guard and test_guard_latency whole
## Resume here
<!-- auto -->
- 2026-11-30T21:11:52Z step 1/3: Red test with the three commands and one real refusal
- git: foreman/T-9057; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
- touched since last checkpoint: plugin/lib/fmguard.py
- ruled out: the Rule B TMPDIR case (unrecognised runner tree, kept by design); DataPythonAfter, PluginChanges, Latency fail identically on HEAD fmguard (pre-existing).
- failures met: e.g.: sampo task audit t-0
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard -k state_move_false` → ✗ exit 1 · Ran 1 tests in 22.5s (1 jobs, 16 at a time; slowest: StateEnvAsk 1s; cpu 1.7 s; waited 19 s of 22 s wall for a slot (85%), 19 s summed over jobs) / FAILED (1 classes: test_guard_sampo.StateEnvAsk) [ran] [tree c48d8a2a073d] [world c30dcdb9a4] (2026-11-30T20:38:02Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k state_move_false` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: StateEnvAsk 0s; cpu 1.6 s) / OK [ran] [tree b0fc2ffcb3af] [world c30dcdb9a4] (2026-11-30T20:57:43Z)
- (step 3) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 16 at a time; slowest: ; cpu 5.9 s); 91 more green in the cache / OK [ran] [tree b0fc2ffcb3af] [world c30dcdb9a4] (2026-11-30T20:57:51Z)
- `python3 plugin/tests/run.py test_guard -k state_move_false` → ✗ exit 1 · Ran 1 tests in 4.6s (1 jobs, 16 at a time; slowest: StateEnvAsk 0s; cpu 4.4 s) / FAILED (1 classes: test_guard_sampo.StateEnvAsk) (start tree + this task's tests) [ran] [tree b0fc2ffcb3af] [world c30dcdb9a4] (2026-11-30T20:58:07Z)
- `python3 plugin/tests/run.py test_guard -k state_move_false` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: StateEnvAsk 0s; cpu 1.0 s) / OK [ran] [tree b0fc2ffcb3af] [world c30dcdb9a4] (2026-11-30T20:58:07Z)
- (audit self) `re-read the diff after the last change` → shell walk kept for every file; only the top-level = rule skipped for a Python-kind file run by its path; relative interpreters fail closed; test_guard_sampo 92 OK; test_guard: only the 3 classes that fail at HEAD [tree 098c7ac6ed75] (2026-11-30T21:11:39Z)
- (audit adversary) `fm-reviewer, two rounds` → round 1: the $( ) bypass (HIGH), relative symlink shebang (MEDIUM), duplicate parser (LOW), all fixed; the first two have tests. Round 2 on the fixed diff: no way found to hide a Rule A or B state move (a command starting with = runs no program). Verdict: approve. [tree 098c7ac6ed75] (2026-11-30T21:11:39Z)
- `python3 plugin/tests/run.py test_guard -k state_move_false` → ✗ exit 1 · Ran 2 tests in 4.4s (2 jobs, 16 at a time; slowest: StateEnvAsk.test_state_move_false_positives_pass_and_a_real_state_move_asks 0s, StateEnvAsk.test_state_move_false_a_python_file_run_by_path_still_walks_its_shell_bodies 0s; cpu 4.3 s) / FAILED (1 classes: test_guard_sampo.StateEnvAsk.test_state_move_false_positives_pass_and_a_real_state_move_asks) (start tree + this task's tests) [ran] [tree 098c7ac6ed75] [world c30dcdb9a4] (2026-11-30T21:11:52Z)
- `python3 plugin/tests/run.py test_guard -k state_move_false` → exit 0 · Ran 2 tests in 1.1s (2 jobs, 16 at a time; slowest: StateEnvAsk.test_state_move_false_positives_pass_and_a_real_state_move_asks 0s, StateEnvAsk.test_state_move_false_a_python_file_run_by_path_still_walks_its_shell_bodies 0s; cpu 1.1 s) / OK [ran] [tree 098c7ac6ed75] [world c30dcdb9a4] (2026-11-30T21:11:52Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k state_move_false` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T21:11:52Z [ran] [tree 098c7ac6ed75] [world c30dcdb9a4] (2026-11-30T21:12:34Z)
- (audit self) `Self audit and adversary audit (fm-reviewer, two rounds; round 1 found a Python-shebang shell-walk regression and symlink-interpreter misread, fixed with code_walk; round 2 approved). Evidence: test_guard -k state_move_false passes (red->green proved on final tests); test_guard_sampo passes; test_lanes -k Cache passes; sampo research show brainstorm-20261130-intelligence reads. Pre-existing failures identical on HEAD fmguard.py: test_guard.PluginChanges, test_guard.DataPythonAfter, test_guard_latency (tracked T-9067, T-9068, T-8568). Decision recorded: unrecognised runner without a .git pointer still asks for TMPDIR.` → no findings [tree 098c7ac6ed75] (2026-11-30T21:12:34Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k state_move_false` → exit 0 · Ran 2 tests in 1.2s (2 jobs, 16 at a time; slowest: StateEnvAsk.test_state_move_false_positives_pass_and_a_real_state_move_asks 0s, StateEnvAsk.test_state_move_false_a_python_file_run_by_path_still_walks_its_shell_bodies 0s; cpu 1.1 s) / OK [ran] [tree af76b4fd57f356ba8477f30b68e8a1fcd22d47a1] [world c30dcdb9a4] (2026-11-30T21:13:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree af76b4fd57f3] (2026-11-30T21:19:52Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree af76b4fd57f3] (2026-11-30T21:19:52Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k state_move_false` → exit 0 · Ran 2 tests in 114.3s (2 jobs, 16 at a time; slowest: StateEnvAsk.test_state_move_false_positives_pass_and_a_real_state_move_asks 4s, StateEnvAsk.test_state_move_false_a_python_file_run_by_path_still_walks_its_shell_bodies 4s; cpu 5.4 s; waited 14 s of 114 s wall for a slot (13%), 21 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T21:33:42Z)
- (audit intent) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-11-30T21:42:50Z)
- (audit edge) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-11-30T21:42:54Z)
- (audit maintainer) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-11-30T21:42:55Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k state_move_false` → exit 0 · Ran 2 tests in 23.7s (2 jobs, 14 at a time; slowest: StateEnvAsk.test_state_move_false_positives_pass_and_a_real_state_move_asks 1s, StateEnvAsk.test_state_move_false_a_python_file_run_by_path_still_walks_its_shell_bodies 1s; cpu 4.7 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T22:32:40Z)
- (audit intent) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-11-30T22:34:57Z)
- (audit edge) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-11-30T22:34:58Z)
- (audit maintainer) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-11-30T22:34:58Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k state_move_false` → exit 0 · Ran 2 tests in 12.3s (2 jobs, 14 at a time; slowest: StateEnvAsk.test_state_move_false_positives_pass_and_a_real_state_move_asks 1s, StateEnvAsk.test_state_move_false_a_python_file_run_by_path_still_walks_its_shell_bodies 0s; cpu 4.4 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T23:20:39Z)
- (audit intent) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-11-30T23:21:39Z)
- (audit edge) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-11-30T23:21:39Z)
- (audit maintainer) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-11-30T23:21:39Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k state_move_false` → exit 0 · Ran 2 tests in 51.1s (2 jobs, 14 at a time; slowest: StateEnvAsk.test_state_move_false_a_python_file_run_by_path_still_walks_its_shell_bodies 2s, StateEnvAsk.test_state_move_false_positives_pass_and_a_real_state_move_asks 2s; cpu 4.8 s; waited 18 s of 51 s wall for a slot (35%), 33 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-12-01T00:13:05Z)
- (audit intent) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-12-01T00:14:58Z)
- (audit edge) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-12-01T00:14:59Z)
- (audit maintainer) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-12-01T00:15:00Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k state_move_false` → exit 0 · Ran 2 tests in 62.4s (2 jobs, 14 at a time; slowest: StateEnvAsk.test_state_move_false_positives_pass_and_a_real_state_move_asks 3s, StateEnvAsk.test_state_move_false_a_python_file_run_by_path_still_walks_its_shell_bodies 2s; cpu 5.0 s; waited 20 s of 62 s wall for a slot (32%), 26 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-12-01T01:31:24Z)
- (audit intent) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-12-01T01:37:07Z)
- (audit edge) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-12-01T01:37:07Z)
- (audit maintainer) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-12-01T01:37:08Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k state_move_false` → exit 0 · Ran 2 tests in 31.9s (2 jobs, 14 at a time; slowest: StateEnvAsk.test_state_move_false_positives_pass_and_a_real_state_move_asks 6s, StateEnvAsk.test_state_move_false_a_python_file_run_by_path_still_walks_its_shell_bodies 2s; cpu 2.1 s; waited 6 s of 32 s wall for a slot (19%), 6 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-12-01T03:22:20Z)
- (audit intent) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-12-01T03:26:59Z)
- (audit edge) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-12-01T03:27:02Z)
- (audit maintainer) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-12-01T03:27:04Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k state_move_false` → exit 0 · Ran 2 tests in 2.4s (2 jobs, 14 at a time; slowest: StateEnvAsk.test_state_move_false_positives_pass_and_a_real_state_move_asks 0s, StateEnvAsk.test_state_move_false_a_python_file_run_by_path_still_walks_its_shell_bodies 0s; cpu 1.7 s) / OK [ran] [world c30dcdb9a4] (2026-12-01T13:22:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b8da22c31a46] (2026-12-01T13:30:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b8da22c31a46] (2026-12-01T13:30:01Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b8da22c31a46] (2026-12-01T13:30:01Z)
- (audit intent) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-12-01T13:30:02Z)
- (audit maintainer) `fm audit run (findings deferred to T-9084)` → ok [tree b8da22c31a46] (2026-12-01T13:30:02Z)
## Log
- 2026-11-30T20:31:16Z created
- 2026-11-30T20:32:11Z planning pass: scope plugin/lib/fmguard.py, plugin/lib/sampo/cli.py
- 2026-11-30T20:32:21Z lane: ~/.claude/foreman.lanes/T-9057 on foreman/T-9057
- 2026-11-30T20:32:23Z focused
- 2026-11-30T20:32:23Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-30T20:32:36Z focused
- 2026-11-30T20:37:36Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_guard_sampo.py']
- 2026-11-30T20:37:36Z scope widened: plugin/tests/test_guard_sampo.py holds the state-move ASKS/PASSES cases the step-1 red test sits in (T-9057 step 1)
- 2026-11-30T20:50:02Z hypothesis: the 'built at run time' refusal is the shell walk of a Python shebang file run by its path (the == lines); skipping the walk only for exec_path + code shebang fixes it and keeps bash FILE walked as shell. Ruled out: the Rule B TMPDIR case (unrecognised runner tree, kept by design); DataPythonAfter, PluginChanges, Latency fail identically on HEAD fmguard (pre-existing).
- 2026-11-30T21:12:45Z done
- 2026-11-30T21:12:50Z committed 9c05506a85 (3 files)
- 2026-11-30T21:13:36Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T21:43:16Z lane pilot: sampo: refused: T-9057 not accepted, nothing recorded: the close would refuse this lane: audit missing: adversary (files changed since the audit; re-audit) (security-sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, shell=True); record it in this close: --lens "adversary: <what you
- 2026-11-30T22:35:00Z lane pilot: sampo: refused: T-9057 not accepted, nothing recorded: the close would refuse this lane: audit missing: adversary (files changed since the audit; re-audit) (security-sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, shell=True); record it in this close: --lens "adversary: <what you
- 2026-11-30T23:21:41Z lane pilot: sampo: refused: T-9057 not accepted, nothing recorded: the close would refuse this lane: audit missing: adversary (files changed since the audit; re-audit) (security-sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, shell=True); record it in this close: --lens "adversary: <what you
- 2026-12-01T00:15:03Z lane pilot: sampo: refused: T-9057 not accepted, nothing recorded: the close would refuse this lane: audit missing: adversary (files changed since the audit; re-audit) (security-sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, shell=True); record it in this close: --lens "adversary: <what you
- 2026-12-01T01:37:11Z lane pilot: sampo: refused: T-9057 not accepted, nothing recorded: the close would refuse this lane: audit missing: adversary (files changed since the audit; re-audit) (security-sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, shell=True); record it in this close: --lens "adversary: <what you
- 2026-12-01T03:27:17Z lane pilot: sampo: refused: T-9057 not accepted, nothing recorded: the close would refuse this lane: audit missing: adversary (files changed since the audit; re-audit) (security-sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, shell=True); record it in this close: --lens "adversary: <what you
- 2026-12-01T14:04:00Z merged foreman/T-9057 in merge train
- 2026-12-03T05:22:32Z lane removed: ~/.claude/foreman.lanes/T-9057
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8383 [FIX M, planned, 8 steps] Batch: Sampo card suggest outside a git worktr…; Sampo card suggest --json: json.dumps e…; Sampo card suggest counts un…
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- T-4151 [FIX M, done, 3 steps] FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56,… — lesson: none: not given by the lane's builder (…
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
- similar past tasks were L: consider --tier L
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Plan gaps
- failed first: step 1 Red test with the three commands and one real refusal
## Files touched
- plugin/tests/test_guard_sampo.py
- plugin/lib/fmguard.py
