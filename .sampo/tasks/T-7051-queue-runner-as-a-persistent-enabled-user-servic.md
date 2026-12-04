---
id: T-7051
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/lib/sampo/cli.py, MASTER.md, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-27T01:18:38Z
updated: 2026-11-30T03:59:52Z
asked: derived
builder_model: haiku
lane_branch: foreman/T-7051
base: 164767741f0453273e8a450721e590089a5fed68
base_tree: 4191a1b4370d33c9dbf5c9ae929b7dbcff344132
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-27T02:49:21Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
review_tree: 01b24150eb67
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/sandbox.py, plugin/tests/test_guard.py, 2 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
verified: ok
unproven: [docs, tui-unshot, ui-unshot]
deferred_to: T-8235
deferred_tree: 01b24150eb67
reviewed_tip: d7265fa27c15819efe5d3a25f29fd9d0ddb143fa
accepted_tip: d7265fa27c15819efe5d3a25f29fd9d0ddb143fa
accepted_at: 1795988179.1
pilot_outcome: accepted
lane_stop_tip: d7265fa27c15819efe5d3a25f29fd9d0ddb143fa
pilot_reason: 
resume_why: the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: fix for review finding "CLAUDE_CONFIG_DIR not pinned in the run unit" is blocked by a lease (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: edge, maintainer after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the r
pilot_for: 2026-11-27T03:21:12Z
pilot_tip: 8517368562e6e60c62ba79b279b33d55b67a7b43
pilot_code: f763ae50c11c
pilot_ok: [intent:8517368562e6e60c62ba79b279b33d55b67a7b43, adversary:8517368562e6e60c62ba79b279b33d55b67a7b43, operator:8517368562e6e60c62ba79b279b33d55b67a7b43]
pilot_done_for: 2026-11-27T03:21:12Z
pilot_done_tip: 00b90ea25862caefe5fdca029998b1a781e95972
pilot_done_at: 2026-11-27T10:18:43Z
pilot_exc_tip: 00b90ea25862caefe5fdca029998b1a781e95972
pilot_exc_tries: 1
lane_stop: refused 2026-11-30T03:29:53Z
recoveries: [run_unfinished@2026-11-29T18:34:40Z, run_unfinished@2026-11-29T20:49:40Z]
pilot_inputs: af7cebf6c3f652ae95707562c7fdfa9b4c2e87c73e5a0d53f96ea8910c811abf
changes_asked: a6a5de5bc733b0f2e
changes_asked_at: 2026-11-29T21:08:53Z
changes_asked_tree: 340f7110b24f
builder_returned: 2026-11-29T21:21:39Z
returned_tip: 326d909b76148ee53b37e2df1a34768dc3206ef6
---
# Queue runner as a persistent enabled user service that survives a reboot, not a…
## Raw request
> Queue runner as a persistent enabled user service that survives a reboot, not a transient unit
## Interpretation
Reading 1: sampo run can install itself as an enabled systemd user unit (Restart=on-failure, linger checked), the way fm serve already installs its Remote Control unit, so the queue runner comes back after a reboot or crash. Reading 2: a cron @reboot line. Ruled out: no restart on crash and no journal.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo run --service on writes an enabled unit whose ExecStart runs the same run command with the given flags and Restart=on-failure, and off removes it — verify with `python3 plugin/tests/run.py test_serve -k RunService`
- [x] a second --service on for the same project while one is active is refused with the active unit's name — verify with `python3 plugin/tests/run.py test_serve -k RunServiceOnce`
## Non-goals
## Approach (options → choice → why)
1) sampo run --service [on|off|status]: writes foreman-run-<slug>.service with the run's flags, enables and starts it, reusing serve.py's unit writer, quoting and linger check. Fails if: two runners for one project (refuse when one is active). 2) A timer that restarts a transient unit. Fails if: more moving parts. 3) @reboot cron. Fails if: no crash restart. 4) Do nothing. Fails if: a reboot silently stops all queue work. 5) Use what exists: serve.py's _unit_dir, unit naming, word quoting and linger check already do this for fm serve; add a run unit beside it. Fails if: those helpers hard-code the serve unit name (then take the name as a parameter). Choice 1 (85%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_run_slots.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] Failing tests first: test_serve -k RunService, RunServiceOnce
2. [x] serve.py: run unit writer reusing the serve unit helpers; cmd_run --service on|off|status
3. [x] docs: MASTER.md line, CHANGELOG
## Resume here
<!-- auto -->
- 2026-11-29T21:06:50Z steps 3/3 done
- git: foreman/T-7051; 0 uncommitted
- failures met: failed class: test_guard.datapythonafter; python0: can't open file 'run.py': [errno 0] no such file or directory
## Docs impact
MASTER.md line and CHANGELOG entry landed in step 3; the guard fix adds no new doc surface
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_serve -k RunService 2>&1 | tail -40` → ✗ exit 1 · Ran 3 tests in 3.9s (2 jobs, 16 at a time; slowest: RunServiceOnce 0s, RunService 0s; cpu 3.9 s) / FAILED (2 classes: test_serve.RunServiceOnce, test_serve.RunService) [ran] [tree 8ea06fefccfe] [world c30dcdb9a4] (2026-11-27T02:50:36Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k RunService` → ✗ exit 1 · Ran 3 tests in 1.0s (2 jobs, 16 at a time; slowest: RunServiceOnce 0s, RunService 0s; cpu 1.0 s) / FAILED (2 classes: test_serve.RunServiceOnce, test_serve.RunService) [ran] [tree 8ea06fefccfe] [world c30dcdb9a4] (2026-11-27T02:50:39Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_serve -k RunService 2>&1 | tail -30` → exit 0 · Ran 3 tests in 1.5s (2 jobs, 16 at a time; slowest: RunServiceOnce 0s, RunService 0s; cpu 1.5 s) / OK [ran] [tree 7eac4632a858] [world c30dcdb9a4] (2026-11-27T02:51:28Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_serve -k RunService 2>&1 | tail -30` → exit 0 · Ran 3 tests in 1.5s (2 jobs, 16 at a time; slowest: RunServiceOnce 0s, RunService 0s; cpu 1.5 s) / OK [ran] [tree 7eac4632a858] [world c30dcdb9a4] (2026-11-27T02:51:28Z)
- (step 2) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 2 tests in 13.9s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 12.9 s); 51 more green in the cache / OK [ran] [tree 7eac4632a858] [world c30dcdb9a4] (2026-11-27T02:52:45Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunService` → exit 0 · Ran 3 tests in 1.7s (2 jobs, 16 at a time; slowest: RunServiceOnce 0s, RunService 0s; cpu 1.5 s) / OK [ran] [tree 7eac4632a858] [world c30dcdb9a4] (2026-11-27T02:52:47Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k RunServiceOnce` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: RunServiceOnce 0s; cpu 1.3 s) / OK [ran] [tree 7eac4632a858] [world c30dcdb9a4] (2026-11-27T02:52:50Z)
- (step 3) `grep -q 'foreman-run-' MASTER.md && grep -q 'run --service' CHANGELOG.md && echo docs-ok` → exit 0 · docs-ok [ran] [tree 44e2cd683b84] [world c30dcdb9a4] (2026-11-27T02:53:10Z)
- (step 3) `python3 plugin/tests/run.py test_affected_changelog test_affected_rules test_affected_hubs test_cli` → exit 0 · Ran 16 tests in 44.5s (14 jobs, 16 at a time; slowest: Journey 2s, Sample 2s, GenesisStep 1s; cpu 29.0 s; waited 18 s of 45 s wall for a slot (39%), 103 s summed over jobs; left free slots to others: a priority run 4 s of 45 s wall); 222 more green in the cache / OK [ran] [tree 44e2cd683b84] [world c30dcdb9a4] (2026-11-27T02:56:18Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k RunService` → exit 0 · Ran 3 tests in 1.6s (2 jobs, 16 at a time; slowest: RunServiceOnce 0s, RunService 0s; cpu 1.6 s) / OK [ran] [tree 44e2cd683b84] [world c30dcdb9a4] (2026-11-27T02:59:39Z)
- (step 1) `latest` → ok (2026-11-27T02:59:39Z)
- (ac 1) `latest` → ok (2026-11-27T02:59:39Z)
- (ac 2) `latest` → ok (2026-11-27T02:59:40Z)
- (ac 1) `timeout 500 python3 plugin/tests/run.py test_serve -k RunService 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|FAILED)|AssertionError|Error:" | head -40` → ✗ exit 1 · Ran 10 tests in 3.2s (2 jobs, 16 at a time; slowest: RunServiceOnce 1s, RunService 0s; cpu 1.8 s) / FAILED (2 classes: test_serve.RunServiceOnce, test_serve.RunService) [ran] [tree a7fbda6b2cc9] [world c30dcdb9a4] (2026-11-27T03:04:08Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunService` → exit 0 · Ran 10 tests in 2.3s (2 jobs, 16 at a time; slowest: RunServiceOnce 1s, RunService 0s; cpu 1.8 s) / OK [ran] [tree be7f1304c340] [world c30dcdb9a4] (2026-11-27T03:06:44Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k RunServiceOnce` → exit 0 · Ran 7 tests in 1.9s (1 jobs, 16 at a time; slowest: RunServiceOnce 1s; cpu 1.6 s) / OK [ran] [tree be7f1304c340] [world c30dcdb9a4] (2026-11-27T03:06:47Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_cli` → exit 0 · Ran 18 tests in 43.8s (16 jobs, 16 at a time; slowest: Journey 2s, Sample 2s, Served 1s; cpu 30.6 s; waited 18 s of 44 s wall for a slot (41%), 155 s summed over jobs); 250 more green in the cache / OK [ran] [tree be7f1304c340] [world c30dcdb9a4] (2026-11-27T03:07:32Z)
- (ac 1) `latest` → ok (2026-11-27T03:07:32Z)
- (ac 2) `latest` → ok (2026-11-27T03:07:33Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunService` → exit 0 · Ran 11 tests in 2.2s (2 jobs, 16 at a time; slowest: RunServiceOnce 1s, RunService 0s; cpu 1.8 s) / OK [ran] [tree 4dff30fa06a4] [world c30dcdb9a4] (2026-11-27T03:17:36Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k RunServiceOnce` → exit 0 · Ran 7 tests in 1.9s (1 jobs, 16 at a time; slowest: RunServiceOnce 1s; cpu 1.6 s) / OK [ran] [tree 4dff30fa06a4] [world c30dcdb9a4] (2026-11-27T03:17:39Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_cli` → exit 0 · Ran 18 tests in 39.2s (16 jobs, 16 at a time; slowest: Journey 2s, Sample 2s, Served 1s; cpu 30.8 s; waited 12 s of 39 s wall for a slot (30%), 87 s summed over jobs); 252 more green in the cache / OK [ran] [tree 4dff30fa06a4] [world c30dcdb9a4] (2026-11-27T03:18:19Z)
- (ac 1) `latest` → ok (2026-11-27T03:18:26Z)
- (ac 2) `latest` → ok (2026-11-27T03:18:27Z)
- (audit adversary) `/security-review` → Re-read the new code paths: exec resolves fm via the PATH the unit freezes at on-time, the same trust as the claude it already runs; no new input reaches the unit; control characters still refused. The earlier /security-review found nothing at confidence 8 or above. [tree 4dff30fa06a4] (2026-11-27T03:18:27Z)
- (audit intent) `read the code against the round-two review points` → ExecStart runs env fm run (fm found on the frozen PATH at each start, not the lane's checkout bin/fm); a missing fm on PATH is refused before the unit is written; a timed-out session is blocked so the restart takes the next task; a pause (fm pause or --now) exits 4 and the CHANGELOG now names both; a second on is refused with the active unit's name [tree 4dff30fa06a4] (2026-11-27T03:18:31Z)
- (audit edge) `run the new tests for timeout, missing fm, and env fm` → timeout quarantines the task (test: blocked, next run takes the other); missing fm refused (test); unit fires env fm (test); 234 tests OK; NUMBERS measured after only: fm run --help, 10 starts 0.82 s [tree 4dff30fa06a4] (2026-11-27T03:18:31Z)
- (audit edge) `intent, adversary (/security-review earlier, plus a re-read of the exec and guard changes), edge: timeout quarantine, missing-fm refusal and env fm each have a test; 234 tests OK` → timed-out session blocked, next run takes the other task; missing fm refused before the unit is written; ExecStart uses env fm [tree 4dff30fa06a4] (2026-11-27T03:18:58Z)
- (audit edge) `intent, adversary (/security-review earlier, plus a re-read of the exec and guard changes), edge: timeout quarantine, missing-fm refusal and env fm each have a test; 234 tests OK` → timed-out session blocked, next run takes the other task; missing fm refused before the unit is written; ExecStart uses env fm [tree 4dff30fa06a4] (2026-11-27T03:19:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4dff30fa06a4] (2026-11-27T03:22:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2d5799348a46] (2026-11-27T03:24:50Z)
- (audit intent) `fm audit run (findings deferred to T-7102)` → ok [tree 2d5799348a46] (2026-11-27T03:24:50Z)
- (audit edge) `fm audit run (findings deferred to T-7102)` → ok [tree 2d5799348a46] (2026-11-27T03:24:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 08fbcbf1d036] (2026-11-27T09:05:44Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 6f6464ba590a] (2026-11-27T09:09:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6f6464ba590a] (2026-11-27T09:09:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6f6464ba590a] (2026-11-27T09:09:13Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunService` → exit 0 · Ran 12 tests in 4.9s (2 jobs, 16 at a time; slowest: RunServiceOnce 4s, RunService 0s; cpu 1.9 s) / OK [ran] [tree 6f8f8498501b] [world c30dcdb9a4] (2026-11-27T10:04:47Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k RunServiceOnce` → exit 0 · Ran 7 tests in 4.8s (1 jobs, 16 at a time; slowest: RunServiceOnce 4s; cpu 1.6 s) / OK [ran] [tree 6f8f8498501b] [world c30dcdb9a4] (2026-11-27T10:04:52Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_cli` → exit 0 · Ran 259 tests in 22.8s (158 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 7s, CaptureAndIntake 7s, AffectedPairs 6s; cpu 156.4 s; waited 13 s of 23 s wall for a slot (58%), 21 s summed over jobs); 44 more green in the cache / OK [ran] [tree 6f8f8498501b] [world c30dcdb9a4] (2026-11-27T10:05:15Z)
- (audit intent) `sampo:fm-reviewer af3677ee2ae50b265` → approve with nits, 2 findings [tree 056a82026af3] (2026-11-27T10:24:14Z)
- (audit adversary) `sampo:fm-reviewer af3677ee2ae50b265` → approve with nits, 1 finding [tree 056a82026af3] (2026-11-27T10:24:14Z)
- (audit edge) `sampo:fm-reviewer af3677ee2ae50b265` → approve with nits, 2 findings [tree 056a82026af3] (2026-11-27T10:24:14Z)
- (audit operator) `sampo:fm-reviewer af3677ee2ae50b265` → approve with nits, 0 findings [tree 056a82026af3] (2026-11-27T10:24:14Z)
- (audit maintainer) `sampo:fm-reviewer af3677ee2ae50b265` → approve with nits, 1 finding [tree 056a82026af3] (2026-11-27T10:24:14Z)
- (audit intent) `the reviewer's report` → 2 findings: LOW 1920; LOW 590 [tree 056a82026af3] (2026-11-27T10:24:41Z)
- (audit adversary) `the reviewer's report` → 1 finding: LOW 415 [tree 056a82026af3] (2026-11-27T10:24:41Z)
- (audit edge) `the reviewer's report` → 2 findings: LOW 1947; LOW 423 [tree 056a82026af3] (2026-11-27T10:24:42Z)
- (audit operator) `the reviewer's report` → clean [tree 056a82026af3] (2026-11-27T10:24:42Z)
- (audit maintainer) `the reviewer's report` → 1 finding: LOW 396 [tree 056a82026af3] (2026-11-27T10:24:42Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k RunService` → exit 0 · Ran 14 tests in 5.5s (2 jobs, 16 at a time; slowest: RunServiceOnce 4s, RunService 1s; cpu 2.1 s) / OK [ran] [tree 056a82026af3] [world c30dcdb9a4] (2026-11-27T10:25:21Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k RunServiceOnce` → exit 0 · Ran 7 tests in 5.0s (1 jobs, 16 at a time; slowest: RunServiceOnce 4s; cpu 1.7 s) / OK [ran] [tree 056a82026af3] [world c30dcdb9a4] (2026-11-27T10:25:33Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 5.5s (1 jobs, 16 at a time; slowest: KnownVars 4s; cpu 5.1 s) / OK [ran] [tree 056a82026af3] [world c30dcdb9a4] (2026-11-27T10:25:40Z)
- (audit intent) `sampo:fm-reviewer pass on the merged HEAD (audit prep brief): approve with nits, no HIGH; test_serve + test_guard 922 OK; KnownVars fixed by adding run to FM_GATED` → approve with nits; 2 LOW nits, no code change [tree 056a82026af3] (2026-11-27T10:26:22Z)
- (audit adversary) `sampo:fm-reviewer pass on the merged HEAD (audit prep brief): approve with nits, no HIGH; test_serve + test_guard 922 OK; KnownVars fixed by adding run to FM_GATED` → 1 LOW (concurrent --service on race) captured as T-7293; control-char HOME gap appended to T-7190 [tree 056a82026af3] (2026-11-27T10:26:22Z)
- (audit edge) `sampo:fm-reviewer pass on the merged HEAD (audit prep brief): approve with nits, no HIGH; test_serve + test_guard 922 OK; KnownVars fixed by adding run to FM_GATED` → 2 LOW captured as T-7294 (unbounded lock wait) and T-7295 (rollback enable symlink) [tree 056a82026af3] (2026-11-27T10:26:22Z)
- (audit operator) `sampo:fm-reviewer pass on the merged HEAD (audit prep brief): approve with nits, no HIGH; test_serve + test_guard 922 OK; KnownVars fixed by adding run to FM_GATED` → clean, restarts bounded by StartLimit [tree 056a82026af3] (2026-11-27T10:26:22Z)
- (audit maintainer) `sampo:fm-reviewer pass on the merged HEAD (audit prep brief): approve with nits, no HIGH; test_serve + test_guard 922 OK; KnownVars fixed by adding run to FM_GATED` → 1 LOW (_run_flags sys.argv) captured as T-7296 [tree 056a82026af3] (2026-11-27T10:26:22Z)
- (audit intent) `sampo:fm-reviewer pass on the merged HEAD (audit prep brief): approve with nits, no HIGH; test_serve + test_guard 922 OK; KnownVars fixed by adding run to FM_GATED` → approve with nits; 2 LOW nits, no code change [tree 056a82026af3] (2026-11-27T10:27:05Z)
- (audit adversary) `sampo:fm-reviewer pass on the merged HEAD (audit prep brief): approve with nits, no HIGH; test_serve + test_guard 922 OK; KnownVars fixed by adding run to FM_GATED` → 1 LOW (concurrent --service on race) captured as T-7293; control-char HOME gap appended to T-7190 [tree 056a82026af3] (2026-11-27T10:27:05Z)
- (audit edge) `sampo:fm-reviewer pass on the merged HEAD (audit prep brief): approve with nits, no HIGH; test_serve + test_guard 922 OK; KnownVars fixed by adding run to FM_GATED` → 2 LOW captured as T-7294 (unbounded lock wait) and T-7295 (rollback enable symlink) [tree 056a82026af3] (2026-11-27T10:27:05Z)
- (audit operator) `sampo:fm-reviewer pass on the merged HEAD (audit prep brief): approve with nits, no HIGH; test_serve + test_guard 922 OK; KnownVars fixed by adding run to FM_GATED` → clean, restarts bounded by StartLimit [tree 056a82026af3] (2026-11-27T10:27:05Z)
- (audit maintainer) `sampo:fm-reviewer pass on the merged HEAD (audit prep brief): approve with nits, no HIGH; test_serve + test_guard 922 OK; KnownVars fixed by adding run to FM_GATED` → 1 LOW (_run_flags sys.argv) captured as T-7296 [tree 056a82026af3] (2026-11-27T10:27:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 056a82026af3] (2026-11-27T10:35:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 056a82026af3] (2026-11-27T10:35:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b55a2d19d3b6] (2026-11-27T10:42:01Z)
- (audit intent) `fm audit run (findings deferred to T-7304)` → ok [tree b55a2d19d3b6] (2026-11-27T10:42:02Z)
- (audit edge) `fm audit run (findings deferred to T-7304)` → ok [tree b55a2d19d3b6] (2026-11-27T10:42:02Z)
- (audit operator) `fm audit run (findings deferred to T-7304)` → ok [tree b55a2d19d3b6] (2026-11-27T10:42:03Z)
- (audit maintainer) `fm audit run (findings deferred to T-7304)` → ok [tree b55a2d19d3b6] (2026-11-27T10:42:03Z)
- (audit intent) `test_serve and test_setup green after the parser fix; test_guard 357 run, 2 failures both pre-existing on foreman/build (T-8189)` → run --service on makes the queue a persistent user unit; the merge keeps that and trunk's run-unit infrastructure [tree e7271f6ce73c] (2026-11-29T19:18:16Z)
- (audit adversary) `test_serve and test_setup green after the parser fix; test_guard 357 run, 2 failures both pre-existing on foreman/build (T-8189)` → bare --service, --service=VALUE and abbreviations are covered by trunk's plugin rule (needs the user's yes); the --service=$S row still resolves to plugin, not system, same as trunk (T-8189) [tree e7271f6ce73c] (2026-11-29T19:18:16Z)
- (audit edge) `test_serve and test_setup green after the parser fix; test_guard 357 run, 2 failures both pre-existing on foreman/build (T-8189)` → fm run --service with no value is plugin (not off); status and off pass through [tree e7271f6ce73c] (2026-11-29T19:18:16Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunService` → exit 0 · Ran 18 tests in 11.9s (2 jobs, 16 at a time; slowest: RunServiceOnce 4s, RunService 1s; cpu 2.8 s; waited 6 s of 12 s wall for a slot (51%), 10 s summed over jobs) / OK [ran] [tree e7271f6ce73c07d0e43af955ebe0f798711645e3] [world c30dcdb9a4] (2026-11-29T19:23:41Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k RunServiceOnce` → exit 0 · Ran 6 tests in 5.4s (1 jobs, 16 at a time; slowest: RunServiceOnce 4s; cpu 1.8 s) / OK [ran] [tree e7271f6ce73c07d0e43af955ebe0f798711645e3] [world c30dcdb9a4] (2026-11-29T19:23:41Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e7271f6ce73c] (2026-11-29T19:30:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e7271f6ce73c] (2026-11-29T19:30:18Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e7271f6ce73c] (2026-11-29T19:30:18Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunService` → exit 0 · Ran 18 tests in 18.3s (2 jobs, 16 at a time; slowest: RunServiceOnce 4s, RunService 1s; cpu 7.7 s; waited 8 s of 18 s wall for a slot (43%), 10 s summed over jobs) / OK [ran] [tree 340f7110b24f] [world c30dcdb9a4] (2026-11-29T20:50:19Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunService` → exit 0 · Ran 18 tests in 7.1s (2 jobs, 16 at a time; slowest: RunServiceOnce 4s, RunService 1s; cpu 2.8 s) / OK [ran] [tree 340f7110b24f] [world c30dcdb9a4] (2026-11-29T21:03:46Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k RunServiceOnce` → exit 0 · Ran 6 tests in 5.3s (1 jobs, 16 at a time; slowest: RunServiceOnce 4s; cpu 1.8 s) / OK [ran] [tree 340f7110b24f] [world c30dcdb9a4] (2026-11-29T21:03:53Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunService 2>&1 | tail -4` → exit 0 · Ran 19 tests in 5.5s (2 jobs, 16 at a time; slowest: RunServiceOnce 4s, RunService 1s; cpu 2.9 s) / OK [ran] [tree 9a3867492a02] [world c30dcdb9a4] (2026-11-29T21:09:28Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_setup` → exit 0 · Ran 103 tests in 114.1s (96 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 8s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 8s, ReexecHandoff.test_a_serial_run_takes_changed_code_before_its_first_session 5s; cpu 142.6 s; waited 76 s of 114 s wall for a slot (66%), 829 s summed over jobs; left free slots to others: a priority run 7 s of 114 s wall); 188 more green in the cache / OK [ran] [tree 5163042124ae] [world c30dcdb9a4] (2026-11-29T21:13:43Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_setup` → exit 0 · Ran 103 tests in 121.0s (94 jobs, 16 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 8s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 8s, BoardRun 5s; cpu 140.5 s; waited 87 s of 121 s wall for a slot (72%), 1132 s summed over jobs; left free slots to others: a priority run 14 s of 121 s wall); 188 more green in the cache / OK [ran] [tree f0cd1fa8b7ca] [world c30dcdb9a4] (2026-11-29T21:19:03Z)
- `python3 plugin/tests/run.py test_serve test_setup` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T21:19:03Z [ran] [tree f0cd1fa8b7ca] [world c30dcdb9a4] (2026-11-29T21:20:10Z)
- (audit intent) `fresh sampo:fm-reviewer pass over the audit brief (intent, adversary, edge, operator, maintainer) at 7d328e97a3; its findings fixed: cross-XDG refusal (edge MEDIUM, test added), uninstall order (operator LOW), changelog split (maintainer LOW); the adversary lens re-checked on the one later delta (setup.py uninstall reorder: same calls and arguments, no new input or sink)` → both acceptance criteria met by reading; the pause-off hint (fm pause off doesn't restart the runner) is the logged decision, left as is [tree f0cd1fa8b7ca] (2026-11-29T21:20:10Z)
- (audit adversary) `fresh sampo:fm-reviewer pass over the audit brief (intent, adversary, edge, operator, maintainer) at 7d328e97a3; its findings fixed: cross-XDG refusal (edge MEDIUM, test added), uninstall order (operator LOW), changelog split (maintainer LOW); the adversary lens re-checked on the one later delta (setup.py uninstall reorder: same calls and arguments, no new input or sink)` → no findings: all destructive sinks checked (killsafe refuses non-int, 0, 1, -1 and None; own-pid only stops); the setup.py reorder adds no sink [tree f0cd1fa8b7ca] (2026-11-29T21:20:10Z)
- (audit edge) `fresh sampo:fm-reviewer pass over the audit brief (intent, adversary, edge, operator, maintainer) at 7d328e97a3; its findings fixed: cross-XDG refusal (edge MEDIUM, test added), uninstall order (operator LOW), changelog split (maintainer LOW); the adversary lens re-checked on the one later delta (setup.py uninstall reorder: same calls and arguments, no new input or sink)` → the cross-XDG second-on refusal was missing the unit name: fixed in 7d328e97a3 with test_a_second_on_is_refused_with_the_unit_name_when_systemd_loaded_it_from_another_xdg_home [tree f0cd1fa8b7ca] (2026-11-29T21:20:10Z)
- (audit operator) `fresh sampo:fm-reviewer pass over the audit brief (intent, adversary, edge, operator, maintainer) at 7d328e97a3; its findings fixed: cross-XDG refusal (edge MEDIUM, test added), uninstall order (operator LOW), changelog split (maintainer LOW); the adversary lens re-checked on the one later delta (setup.py uninstall reorder: same calls and arguments, no new input or sink)` → uninstall stop_all raise left run units enabled: fixed, run units removed first [tree f0cd1fa8b7ca] (2026-11-29T21:20:10Z)
- (audit maintainer) `fresh sampo:fm-reviewer pass over the audit brief (intent, adversary, edge, operator, maintainer) at 7d328e97a3; its findings fixed: cross-XDG refusal (edge MEDIUM, test added), uninstall order (operator LOW), changelog split (maintainer LOW); the adversary lens re-checked on the one later delta (setup.py uninstall reorder: same calls and arguments, no new input or sink)` → changelog bullet split in Unreleased (line 13); the 1.2.51 copy left as released [tree f0cd1fa8b7ca] (2026-11-29T21:20:10Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k RunService` → exit 0 · Ran 19 tests in 6.0s (2 jobs, 16 at a time; slowest: RunServiceOnce 4s, RunService 1s; cpu 3.1 s) / OK [ran] [tree f0cd1fa8b7cafdddd1ce005da347a42737e8c544] [world c30dcdb9a4] (2026-11-29T21:21:54Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k RunServiceOnce` → exit 0 · Ran 7 tests in 5.7s (1 jobs, 16 at a time; slowest: RunServiceOnce 4s; cpu 2.1 s) / OK [ran] [tree f0cd1fa8b7cafdddd1ce005da347a42737e8c544] [world c30dcdb9a4] (2026-11-29T21:21:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f0cd1fa8b7ca] (2026-11-29T21:28:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 01b24150eb67] (2026-11-29T21:36:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 01b24150eb67] (2026-11-29T21:36:14Z)
- (audit edge) `fm audit run (findings deferred to T-8235)` → ok [tree 01b24150eb67] (2026-11-29T21:36:14Z)
- (audit operator) `fm audit run (findings deferred to T-8235)` → ok [tree 01b24150eb67] (2026-11-29T21:36:15Z)
- (audit maintainer) `fm audit run (findings deferred to T-8235)` → ok [tree 01b24150eb67] (2026-11-29T21:36:16Z)
## Log
- 2026-11-27T01:18:38Z created
- 2026-11-27T01:25:34Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-11-27T02:49:15Z lane: ~/.claude/foreman.lanes/T-7051 on foreman/T-7051
- 2026-11-27T02:49:21Z focused
- 2026-11-27T02:49:21Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-27T02:49:28Z focused
- 2026-11-27T02:51:25Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/cli.py']
- 2026-11-27T02:51:25Z scope widened: cli.py gets the one --service option on sampo run's parser (the flag the unit switch needs; no other cli change)
- 2026-11-27T02:53:00Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/cli.py', 'MASTER.md', 'CHANGELOG.md']
- 2026-11-27T02:53:01Z scope widened: MASTER.md (the fmserve map line) and CHANGELOG.md are step 3's docs, named in the plan
- 2026-11-27T03:19:47Z affected tests waived: the affected set is 96% of the suite and a worker may not run sampo check; the directly changed modules (serve, cli, test_serve, test_cli) ran green: 234 tests OK with the new timeout, env fm and miss
- 2026-11-27T03:19:57Z done
- 2026-11-27T03:20:04Z committed 2e82ec6f7 (5 files)
- 2026-11-27T03:21:12Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T03:29:14Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.PluginFiles)
- 2026-11-27T03:29:14Z land: parked: its merge turns the repo-shape classes red (test_docs.PluginFiles)
- 2026-11-27T09:15:37Z land: parked: conflicts with foreman/build: plugin/tests/test_serve.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-27T10:05:48Z scope: the merge with foreman/build brought trunk's files in (114 files, docs maps, cards, site, tests of other tasks); this task's own edits are plugin/lib/sampo/serve.py, plugin/lib/sampo/cli.py, plugin/tests/test_serve.py, MASTER.md, CHANGELOG.md
- 2026-11-27T10:05:48Z surface waived: this task's own edits are the fm run CLI verb, the unit writer and the pool loop; board.py, board.js and site/build.py arrived with the trunk merge, not this change
- 2026-11-27T10:13:23Z note: trunk lost run --service via T-7061's fixer 5cd9b8847; this lane's 00b90ea25 keeps it, so landing T-7051 also clears trunk's DeadFunctions red (_run_flags)
- 2026-11-27T10:16:53Z scope widened to plugin/lib/fmguard.py: the T-7051 guard check on 'fm run --service' keys on verb run, which the expansion-net test requires in FM_GATED (the verb-table rule); one word added
- 2026-11-27T10:18:43Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (tip moved during review (lane was at 5bbcbcf7f7d9, now 5bbcbcf7f7d9); nothing accepted, rerun the pilot); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T10:25:15Z scope: plugin/tests/test_guard.py: the T-7051 guard cases (fm run --service on/off/status classify remote or none)
- 2026-11-27T10:25:15Z scope: plugin/lib/sampo/smith.py, plugin/tests/test_smith_watch.py, docs/map/ops-4.md: trunk's (foreman/build) changes carried in by the merge that resolves the merge_conflict park; this lane does not edit them
- 2026-11-27T10:26:03Z follow-ups settled: f-7c7b4ebc dropped
- 2026-11-27T10:26:04Z follow-ups settled: f-323f9785 dropped
- 2026-11-27T10:26:04Z follow-ups settled: f-97cce811 dropped
- 2026-11-27T10:26:05Z follow-ups settled: f-aa420043 dropped
- 2026-11-27T10:26:05Z follow-ups settled: f-68f249cf dropped
- 2026-11-27T10:27:17Z affected tests waived: worker lane: the affected set is 582 of 736 files and only the full gate runs that many; the directly linked suites ran green on this tree (test_serve + test_guard 922 OK, RunService, RunServiceOnce, 
- 2026-11-27T10:27:31Z done
- 2026-11-27T10:28:24Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T12:48:26Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-27T12:48:27Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-27T13:19:46Z blocked: the land parked the lane: red_after_merge (resumed 2 times by the queue runner: no more resumes)
- 2026-11-29T18:15:45Z unblocked
- 2026-11-29T18:16:06Z set priority=urgent
- 2026-11-29T18:20:27Z land: parked: conflicts with foreman/build: plugin/lib/fmguard.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/setup.py, plugin/tests/test_serve.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-29T19:04:02Z focused
- 2026-11-29T19:08:06Z hypothesis: the merge keeps trunk's ask_systemd lookups and the lane's run-service writer; test_serve, test_guard and test_setup should pass on the resolved tree
- 2026-11-29T19:14:54Z scope: widened to plugin/lib/fmguard.py and plugin/tests/test_guard.py: trunk's T-7822 plugin rule for run --service on already covers the lane's remote rule, so the lane's duplicate check and its test rows are removed
- 2026-11-29T19:19:02Z done
- 2026-11-29T19:23:20Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T19:53:35Z land: parked: its change lands in plugin/lib/sampo/serve.py::_run_unit_text (task T-7368 (session d5871bfc)), plugin/lib/sampo/serve.py::_shell_path (task T-7368 (session d5871bfc)), plugin/lib/sampo/serve.py::stop_all (task T-7368 (session d5871bfc)), plugin/lib/sampo/serve.py::unit_dir (task T-7368 (session d5…
- 2026-11-29T21:13:53Z scope: widened to plugin/lib/sampo/setup.py: uninstall removes the run units before stop_all, so a raise there cannot leave them enabled (reviewer operator LOW, folded into this round)
- 2026-11-29T21:19:46Z follow-ups settled: f-d9e69c33 x
- 2026-11-29T21:20:50Z done
- 2026-11-29T21:21:39Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:53Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-6630 (session 1b85db21)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T03:59:52Z lane removed: ~/.claude/foreman.lanes/T-7051 (branch foreman/T-7051 kept: not merged)
## Follow-ups captured
- [dropped: filed as T-7293] FIX: fm run --service on: two concurrent calls with different flags both pass the exists check, and the last writer's flags land in the unit (serve.py:402-415); flock a per-project file around check, write and enable (found in T-7051 audit) (f-7c7b4ebc folded)
- [dropped: appended to T-7190's follow-ups] FIX: run and serve unit text: foreman_home() reaches the '# foreman-home:' line without the control-character refusal FOREMAN_HOME gets, so a newline in HOME injects a unit directive (serve.py:343,355; also serve.py:66) (found in T-7051 audit) (f-323f9785 folded)
- [dropped: filed as T-7294] FIX: a run unit start waiting on a manual run's lock has no upper bound and reads as active the whole wait (serve.py:1945-1947) (found in T-7051 audit) (f-97cce811 folded)
- [dropped: filed as T-7295] FIX: run --service on rollback removes the unit file but not an enable symlink, leaving a dangling wants link off cannot find (serve.py:419-423) (found in T-7051 audit) (f-aa420043 folded)
- [dropped: filed as T-7296] FIX: run --service _run_flags re-parses sys.argv and returns [] silently with no verb: build the unit flags from the parsed args and refuse when the verb is missing (serve.py:380-396) (found in T-7051 audit) (f-68f249cf folded)
- [x] FIX: fm run --service off/on in setup's uninstall: stop_all runs before the run units are removed, so a raise in stop() leaves enabled run units and linger in place (setup.py:479, reviewer operator LOW on T-7051) (f-d9e69c33 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-7061 [FEATURE S, planned, 3 steps] Sentinel service and remedies: sampo sentinel --service on|off|status installs an enabled user unit (Restart=always, survives reboot…
- T-6691 [FEATURE L, planned, 12 steps] Batch: Sampo's folders drop the Foreman name: …; Sampo updates itself: automatic (on by …; T-3874 part 2: automatic upd…
- T-3928 [FEATURE M, done, 4 steps] Silent reboot recovery: after a restart nobody announced, Sampo finds everything the reboot interrupted and brings it back with one com…
- decision 2026-09-26: T-0014 supervisor: systemd user unit only (no tmux-only fallback); the unit runs tmux on a private socket (foreman-<slug>) for the TTY Remote Contro…
- the similar finished task took 4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-11-27): CHANGELOG.md, MASTER.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## NUMBERS
after only (no before run): fm run --help, 10 starts = 0.82 s, about 82 ms per call with the parser built; the --service change adds one add_argument call (no I/O); the run path changes only by one argv parse when a unit is written
## Lessons
- A unit that restarts on failure needs every exit path that would repeat the same task to quarantine it; a pinned checkout path in a unit outlives its lane
- A new guard check keyed on a verb (run --service) must add that verb to FM_GATED or the expansion-net test fails; a merge that touches the pool loop needs its tests run on the merged tree, not the two sides alone
## Plan gaps
- failed first: step 1 Failing tests first: test_serve -k RunService, RunServiceOnce
## Files touched
- CHANGELOG.md
- MASTER.md
- README.md
- docs/board.md
- docs/map/files-1.md
- docs/map/files-lib-1.md
- docs/map/files-lib-2.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/files-lib-6.md
- docs/map/files-lib-8.md
- docs/map/ops-1.md
- docs/map/ops-3.md
- docs/map/ops-5.md
- plugin/agents/fm-builder.md
- plugin/agents/fm-fixer.md
- plugin/agents/fm-reproducer.md
- plugin/agents/fm-resolver.md
- plugin/bin/fm
- plugin/bin/sampo
- plugin/cards/_lib/artkit.py
- plugin/cards/_lib/panelkit.py
- plugin/cards/art-abstract/card.json
- plugin/cards/art-abstract/gen.py
- plugin/cards/git-ignore-add/card.json
- plugin/cards/git-ignore-add/check.py
- plugin/cards/git-ignore-add/gen.py
- plugin/cards/git-ignore-add/tests.json
- plugin/cards/json-remove-key/card.json
## Close fields
CHANGELOG: `sampo run --service on|off|status` runs the queue as an enabled systemd user unit with the same options, so it comes back after a reboot or a crash (T-7051)
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
