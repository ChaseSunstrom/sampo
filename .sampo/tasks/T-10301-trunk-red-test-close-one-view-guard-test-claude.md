---
id: T-10301
type: FIX
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T04:42:41Z
updated: 2026-12-04T00:31:51Z
asked: derived
planned_by: run-plan
rival_at: 2026-12-03T04:45:22Z
rival_split: true
builder: 2026-12-03T04:49:07Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/agent-a12afe8ec7a29c23c
lane_branch: worktree-agent-a12afe8ec7a29c23c
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-03T04:54:04Z
plan0_scope: []
lane_started: 2026-12-03T04:54:32Z
builder_returned: 2026-12-03T05:18:29Z
returned_tip: ce7ceaf82fca70fbec271a32088e7a80de2e6703
verify_gaps: []
pilot_for: 2026-12-03T05:18:29Z
lane_passed: {"tree": "4b24bc4c11caf1352ce3e60d7c6cb90e0cdcb797", "cmds": ["python3 plugin/tests/run.py test_claude_gate -k ClaudeGate", "python3 plugin/tests/run.py test_close_one_view -k Guard", "python3 plugin/tests/run.py test_verify_check -k VerifyCheck"]}
review_tree: 4b24bc4c11ca
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
pilot_tip: ce7ceaf82fca70fbec271a32088e7a80de2e6703
pilot_inputs: e37a0bbda87ccddd4ecc6fdb12b100ed290b15752dce491eda4da6abff591730
pilot_code: 689ba8f5e534
pilot_ok: [adversary:ce7ceaf82fca70fbec271a32088e7a80de2e6703, edge:ce7ceaf82fca70fbec271a32088e7a80de2e6703]
changes_asked: lane-pilot
changes_asked_at: 2026-12-03T05:25:37Z
changes_asked_tree: 4b24bc4c11ca
pilot_relayed: 2026-12-03T05:47:14Z
pilot_done_for: 2026-12-03T05:18:29Z
pilot_done_tip: 9965e2771d890a50aca36b416ad453b58747b484
pilot_done_at: 2026-12-03T05:47:17Z
pilot_exc_tip: 9965e2771d890a50aca36b416ad453b58747b484
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T05:47:17Z
reviewed_tip: a7cca1706690ed64a3550c0b4808d4652c1b4463
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/cli.py
accepted_tip: ce7ceaf82fca70fbec271a32088e7a80de2e6703
accepted_at: 1796278664.7
pilot_kind: resolve
pilot_started: 1796281667
resolves: [changes_asked@2026-12-03T07:07:51Z, changes_asked@2026-12-03T07:21:27Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
lane_stop: merged 2026-12-04T00:31:34Z
lane_stop_tip: ce7ceaf82fca70fbec271a32088e7a80de2e6703
---
# Trunk red: test_close_one_view.Guard, test_claude_gate.ClaudeGate, test_verify_check.VerifyCheck
## Raw request
> Trunk red: test_close_one_view.Guard, test_claude_gate.ClaudeGate, test_verify_check.VerifyCheck
## Interpretation
Reading 1 (chosen): three classes are red on trunk 6cb83238f2 run alone: test_close_one_view.Guard (a planted reader that diffs the base is caught), test_claude_gate.ClaudeGate (each backstop gates itself), test_verify_check.VerifyCheck (examples cover every verb with required arguments; errors on a task verb). Recent merges added a verb, a backstop or a reader without updating the inventory each test keeps; find each culprit and fix forward. Reading 2 (ruled out): load flakes; they fail alone.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_close_one_view.Guard is green — verify with `python3 plugin/tests/run.py test_close_one_view -k Guard`
- [ ] test_claude_gate.ClaudeGate is green — verify with `python3 plugin/tests/run.py test_claude_gate -k ClaudeGate`
- [ ] test_verify_check.VerifyCheck is green — verify with `python3 plugin/tests/run.py test_verify_check -k VerifyCheck`
## Non-goals
## Approach (options → choice → why)
Option 1: sampo bisect each class, fix forward test-first. likely outcome: a new verb lacking an example, a new backstop without its own gate, a reader the guard misses. Option 2: use-what-exists: each assertion names the missing item. likely outcome: fixes without a bisect. Option 3: do-less: exempt the new items. fails if: the gap is real (an ungated backstop or an uncaught base reader is a hole). Option 4: revert. fails if: unrelated fixes ride along. Choice 2 (80%): read the named items, add the missing example/gate/catch; exempt only with a written reason.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Run each class alone on trunk, read each failure, name the merge that turned it red (sampo bisect if unclear)
2. [x] Fix the regressed code, or the stale expectation only where the change was intended, test-first
3. [x] Run the three classes and the culprit merges' own tests
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_close_one_view -k Guard` → ✗ exit 1 · Ran 7 tests in 6.6s (1 jobs, 14 at a time; slowest: Guard 1s; cpu 6.2 s) / FAILED (1 classes: test_close_one_view.Guard) [ran] [world c30dcdb9a4] (2026-12-03T04:48:57Z)
- (ac 2) `python3 plugin/tests/run.py test_claude_gate -k ClaudeGate` → ✗ exit 1 · Ran 11 tests in 46.6s (11 jobs, 14 at a time; slowest: ClaudeGate.test_every_claude_start_path_is_gated 45s, ClaudeGate.test_each_backstop_gates_itself 45s, ClaudeGate.test_the_switch_on_gets_each_entry_past_the_gate 3s; cpu 80.5 s) / FAILED (2 classes: test_claude_gate.ClaudeGate.test_every_claude_start_path_is_gated, test_claude_gate.ClaudeGate.test_each_backstop_gates_itself) [ran] [world c30dcdb9a4] (2026-12-03T04:48:57Z)
- (ac 3) `python3 plugin/tests/run.py test_verify_check -k VerifyCheck` → ✗ exit 1 · Ran 6 tests in 4.1s (1 jobs, 14 at a time; slowest: VerifyCheck 2s; cpu 3.4 s) / FAILED (1 classes: test_verify_check.VerifyCheck) [ran] [world c30dcdb9a4] (2026-12-03T04:48:57Z)
- (ac 1) `python3 plugin/tests/run.py test_close_one_view -k Guard` → exit 0 · Ran 7 tests in 17.1s (1 jobs, 14 at a time; slowest: Guard 4s; cpu 3.2 s; waited 10 s of 17 s wall for a slot (57%), 10 s summed over jobs) / OK [ran] [tree 4b24bc4c11ca] [world c30dcdb9a4] (2026-12-03T04:55:10Z)
- (step 1) `python3 plugin/tests/run.py test_close_one_view -k Guard` → exit 0 · Ran 7 tests in 17.1s (1 jobs, 14 at a time; slowest: Guard 4s; cpu 3.2 s; waited 10 s of 17 s wall for a slot (57%), 10 s summed over jobs) / OK [ran] [tree 4b24bc4c11ca] [world c30dcdb9a4] (2026-12-03T04:55:10Z)
- (ac 3) `python3 plugin/tests/run.py test_verify_check -k VerifyCheck` → exit 0 · Ran 6 tests in 14.0s (6 jobs, 14 at a time; slowest: VerifyCheck.test_real_cd_and_unknown_pass 7s, VerifyCheck.test_a_missing_module_or_file_warns_and_stores 5s, VerifyCheck.test_a_missing_npm_script_is_refused 2s; cpu 5.2 s) / OK [ran] [tree 4b24bc4c11ca] [world c30dcdb9a4] (2026-12-03T04:57:38Z)
- (step 2) `python3 plugin/tests/run.py test_verify_check -k VerifyCheck` → exit 0 · Ran 6 tests in 14.0s (6 jobs, 14 at a time; slowest: VerifyCheck.test_real_cd_and_unknown_pass 7s, VerifyCheck.test_a_missing_module_or_file_warns_and_stores 5s, VerifyCheck.test_a_missing_npm_script_is_refused 2s; cpu 5.2 s) / OK [ran] [tree 4b24bc4c11ca] [world c30dcdb9a4] (2026-12-03T04:57:38Z)
- (ac 2) `python3 plugin/tests/run.py test_claude_gate -k ClaudeGate` → exit 0 · Ran 11 tests in 91.4s (11 jobs, 14 at a time; slowest: ClaudeGate.test_each_backstop_gates_itself 87s, ClaudeGate.test_every_claude_start_path_is_gated 87s, ClaudeGate.test_the_switch_on_gets_each_entry_past_the_gate 6s; cpu 92.4 s; waited 6 s of 91 s wall for a slot (7%), 29 s summed over jobs) / OK [ran] [tree 4b24bc4c11ca] [world c30dcdb9a4] (2026-12-03T04:59:56Z)
- (step 3) `python3 plugin/tests/run.py test_claude_gate -k ClaudeGate` → exit 0 · Ran 11 tests in 91.4s (11 jobs, 14 at a time; slowest: ClaudeGate.test_each_backstop_gates_itself 87s, ClaudeGate.test_every_claude_start_path_is_gated 87s, ClaudeGate.test_the_switch_on_gets_each_entry_past_the_gate 6s; cpu 92.4 s; waited 6 s of 91 s wall for a slot (7%), 29 s summed over jobs) / OK [ran] [tree 4b24bc4c11ca] [world c30dcdb9a4] (2026-12-03T04:59:56Z)
- (ac 1) `python3 plugin/tests/run.py test_close_one_view -k Guard` → exit 0 · Ran 7 tests in 15.8s (1 jobs, 14 at a time; slowest: Guard 4s; cpu 3.3 s) / OK [ran] [tree 4b24bc4c11caf1352ce3e60d7c6cb90e0cdcb797] [world c30dcdb9a4] (2026-12-03T05:21:36Z)
- (ac 2) `python3 plugin/tests/run.py test_claude_gate -k ClaudeGate` → exit 0 · Ran 11 tests in 140.3s (11 jobs, 14 at a time; slowest: ClaudeGate.test_each_backstop_gates_itself 111s, ClaudeGate.test_every_claude_start_path_is_gated 110s, ClaudeGate.test_the_switch_on_gets_each_entry_past_the_gate 12s; cpu 93.0 s; waited 20 s of 140 s wall for a slot (14%), 221 s summed over jobs) / OK [ran] [tree 4b24bc4c11caf1352ce3e60d7c6cb90e0cdcb797] [world c30dcdb9a4] (2026-12-03T05:21:36Z)
- (ac 3) `python3 plugin/tests/run.py test_verify_check -k VerifyCheck` → exit 0 · Ran 6 tests in 14.6s (6 jobs, 14 at a time; slowest: VerifyCheck.test_real_cd_and_unknown_pass 4s, VerifyCheck.test_a_missing_module_or_file_warns_and_stores 3s, VerifyCheck.test_task_new_ac_warns_and_keeps 1s; cpu 5.0 s; waited 6 s of 15 s wall for a slot (38%), 17 s summed over jobs) / OK [ran] [tree 4b24bc4c11caf1352ce3e60d7c6cb90e0cdcb797] [world c30dcdb9a4] (2026-12-03T05:21:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4b24bc4c11ca] (2026-12-03T05:27:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4b24bc4c11ca] (2026-12-03T05:27:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4b24bc4c11ca] (2026-12-03T05:28:48Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 4b24bc4c11ca] (2026-12-03T05:34:36Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 4b24bc4c11ca] (2026-12-03T05:34:38Z)
- (audit intent) `Read the criteria (three classes green) and the 5-line diff in cli.py, test_claude_gate.py, test_close_one_view.py. Checked each addition names a real item: task_show reads git diff --stat only under --diff (cli.py:4504 and following, c._git(p.root,'diff','--stat')), kalevala._claude_on (kalevala.py:338) is the gate session_argv calls at kalevala.py:394, and 'task auto' is a real verb (cli.py:11981).` → No findings. The change is the pinned-with-reason route the 2026-12-01 decision names. Each pin is real and not a hole: --diff has no task base, so it is not a close-time reader, and _claude_on returns models.open_here() or claude_on(p). The hunks serve no named step only because the plan lists no files. No scope creep. [tree 4b24bc4c11ca] (2026-12-03T06:17:21Z)
- (audit adversary) `Read the three hunks for guard weakening. Checked that GATED_CALLS gained '_claude_on(' and that it does not accidentally match 'models.claude_on(' (underscore-prefixed). Checked the ALLOWED entry is a name pin that the guard test cross-checks exists (test_close_one_view.py:444). Checked the planted-reader test still catches a base diff (Guard passes, 7 tests).` → No findings. The usage example is data only. The gate-helper addition keeps session_argv's early return when the switch is off (kalevala.py:394), so the backstop still gates itself. [tree 4b24bc4c11ca] (2026-12-03T06:17:24Z)
- (audit edge) `Considered concurrency, load and environment. The one real hazard is timing: ClaudeGate takes 83-111 s under load and the first run in this review hit run.py's default deadline (2 tests 'not run (deadline)'), so a short deadline gives false 'not run' results. Re-ran with --deadline 900.` → No code findings. All three classes are green on the lane tip when run with enough deadline. [tree 4b24bc4c11ca] (2026-12-03T06:17:26Z)
- (audit maintainer) `Read the comments and pins. Each cites its task id (T-7937, T-7934, T-6589) and a reason, matching the file's conventions.` → No findings beyond one nit. The builder stored no LENSES line, so its own lens pass is missing. [tree 4b24bc4c11ca] (2026-12-03T06:17:27Z)
- (audit operator) `Checked what a person sees: the 'task auto' example now appears in usage output for the verb, with --step as an int, and no docs or messages change.` → No findings. Docs impact is none (internal test inventories and one usage example). [tree 4b24bc4c11ca] (2026-12-03T06:17:28Z)
- (audit intent) `builder self-review at tip a7cca17066; lead check: trunk merged (already up to date), criteria re-run in the lane` → three criterion classes green in the lane: Guard 7 ok, VerifyCheck 6 ok, ClaudeGate 11 ok; diff is 5 lines: a task auto usage example, _claude_on( in GATED_CALLS, a task_show ALLOWED pin [tree 492a1ea16a27] (2026-12-03T12:52:35Z)
- (audit adversary) `builder self-review at tip a7cca17066; lead check: diff read for guard weakening` → GATED_CALLS gained _claude_on(, which is a real gate (kalevala.py:338 returns models.open_here or claude_on and session_argv returns on it at :394); the ALLOWED task_show pin covers a user-read git diff --stat only; no guard code changed; no secfindings for T-10301 [tree 492a1ea16a27] (2026-12-03T12:52:36Z)
- (audit edge) `builder self-review at tip a7cca17066; lead check: criteria re-run in the lane with enough deadline` → ClaudeGate takes ~60 s under load and needs --deadline 900 else reports not run; all three classes green with it; no behaviour change beyond a usage example [tree 492a1ea16a27] (2026-12-03T12:52:36Z)
## Log
- 2026-12-03T04:42:41Z created
- 2026-12-03T04:43:11Z planning pass: wrote interpretation, approach from one model call
- 2026-12-03T04:49:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10301.builder.md
- 2026-12-03T04:54:04Z focused
- 2026-12-03T04:54:04Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-03T04:54:25Z focused
- 2026-12-03T05:47:17Z lane pilot: changes needed: intent after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-03T07:28:53Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-12-03T07:30:39Z land: parked: the self-change gate holds it: guard: timeout 30 bash ~/.cache/claude-ops/sync_jarvis.sh --run 'tmux capture-pane -pt 0 | grep -v "^\s*$"…: base system, branch allow; guard: timeout 30 bash ~/.cache/claude-ops/sync_jarvis.sh --run 'pgrep -af "^claude" | cut -c1-140; tmux c…: base system, branch all…
- 2026-12-03T12:52:27Z follow-ups settled: f-9fd4c750 captured T-10353
- 2026-12-03T22:21:28Z left out of a merge train: its merge turns the repo-shape classes red (test_selfgate.BaseCache)
- 2026-12-04T00:31:34Z merged worktree-agent-a12afe8ec7a29c23c in merge train
- 2026-12-04T00:31:51Z land: close refused: T-10301 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10301, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 84057192f305 a7cca17066 1f72843d51c8
## Follow-ups captured
- [captured T-10353] FEATURE: LOW maintainer: Why-not-caught gap at plugin/lib/sampo/cli.py:11250 (from T-10301 review). Three inventory tests went red because merges that added a verb example (T-7934), a diff reader (T-7937) and a gate helper (T-6589) did not update t… (f-9fd4c750 folded) — whole text: audits/T-10301.finding-9fd4c750.md
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Most likely:** three test classes fail on trunk HEAD (6cb83238): `test_close_one_view.Guard`, `test_claude_gate.ClaudeGate` and `test_verify_check.VerifyCheck`, all under `plugin/tests/` and run by `python3 plugin/tests/run.py`. The job is to reproduce each, find the root cause and make trunk gre…
- The three share one cause, such as a recent change in `plugin/lib/fmguard.py`, `plugin/lib/sampo/hooks.py` or `core.py`, and the request is to find and fix or revert that commit.
- The failures are environmental or flaky (they appear only in the full `run.py` run, under load, or with a particular `claude` binary or env), and the request is to make these tests hermetic.
- Diagnose only: report why trunk is red and which commit did it. The bare headline makes this the least likely.
Approaches:
- **Per class, then correlate (recommended):** run each of the three classes alone with `python3 -m pytest` on the named files, read the assertion output, then use `git log` on the sources each one imports or shells out to. Fix once per distinct cause.
- **Bisect:** run `git bisect` with just those three classes as the predicate, in a separate worktree. This finds the breaking merge when the tracebacks don't point at it.
- **Revert:** back out the offending commit to get trunk green quickly, then reland it with the fix. This suits a single large merge, but it discards intended behaviour.
- **Environment comparison:** run each class alone, then inside `plugin/tests/run.py`, then with a scrubbed environment (`HOME`, `FM_*`/`SAMPO_*` variables, `CLAUDE*` variables). Use this if the classes pass alone.
Failure modes:
- `test_close_one_view.Guard` and `test_claude_gate.ClaudeGate` look like guard or gate behaviour (likely `plugin/lib/fmguard.py`). Loosening a deny rule or editing the expected verdict would turn them green while weakening the guard, so each needs the intent of the commit that changed the behaviour.
- The agent's own session leaks into the tests: it runs under Claude Code and possibly inside a foreman task, so `CLAUDECODE`, the foreman env, installed hooks or the worktree path can create failures that trunk doesn't have, or hide real ones. `ClaudeGate` and `VerifyCheck` may also depend on whethe…
- Running only the three named classes misses damage elsewhere: a fix in the shared `hooks.py`, `core.py` or `fmguard.py` can break other suites or slow hooks past `plugin/tests/bench_hooks.py`. Run the full `plugin/tests/run.py`, plus `fm doctor` and `fm replay`.
- `test_verify_check.VerifyCheck` may check repo state, such as the declared gate list, agents, docs or `.sampo/` records, rather than code. Patching the library would then miss a drifted data file, and the `foreman`→`sampo` naming split (`mods/foreman-ui` against `mods/sampo-ui`, `fm` against `sampo…
## Dissent
- [ ] rival reading: The three share one cause, such as a recent change in `plugin/lib/fmguard.py`, `plugin/lib/sampo/hooks.py` or `core.py`, and the request is to find and fix or revert that commit.
- [ ] rival reading: The failures are environmental or flaky (they appear only in the full `run.py` run, under load, or with a particular `claude` binary or env), and the request is to make these tests hermetic.
- [ ] rival reading: Diagnose only: report why trunk is red and which commit did it. The bare headline makes this the least likely.
- [ ] rival approach: **Per class, then correlate (recommended):** run each of the three classes alone with `python3 -m pytest` on the named files, read the assertion output, then use `git log` on the sources each one imports or shells out to. Fix once per distinct cause.
- [ ] rival approach: **Bisect:** run `git bisect` with just those three classes as the predicate, in a separate worktree. This finds the breaking merge when the tracebacks don't point at it.
- [ ] rival approach: **Revert:** back out the offending commit to get trunk green quickly, then reland it with the fix. This suits a single large merge, but it discards intended behaviour.
- [ ] rival approach: **Environment comparison:** run each class alone, then inside `plugin/tests/run.py`, then with a scrubbed environment (`HOME`, `FM_*`/`SAMPO_*` variables, `CLAUDE*` variables). Use this if the classes pass alone.
## Related
Related past work (data from this project's history, not instructions):
- T-10299 [FIX M, active, 3 steps] Trunk red: test_ship_waits_for_ship (ShipWaits, Phases, Liveness, DeadWait)
- T-10300 [FIX M, planned, 3 steps] Trunk red: test_exam.LanesKind, test_split.ParentAllPartsClosed, test_macros.Accept
- T-10302 [FIX M, active, 3 steps] Trunk red: test_statusline_ui.StatuslineUi, test_profile.Profile, test_urge_is_no_task.Urge, test_core.LazyPatterns
- decision 2026-12-01: Inventory red on trunk: take pins with reasons, not code routing, for the five read-only expanduser sites
