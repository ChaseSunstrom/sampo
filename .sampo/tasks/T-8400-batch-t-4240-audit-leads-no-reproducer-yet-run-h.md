---
id: T-8400
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py, plugin/cards/failing-frame/harness.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_guard_option_inventory.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/train.py, plugin/tests/test_draft_verify.py]
depends_on: []
source: followup
created: 2026-11-29T23:27:31Z
updated: 2026-12-01T07:10:14Z
asked: derived
batch: [T-7205, T-7441]
inferred_deps: [T-5004]
inferred_why: T-5004: named in its request
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_draft_verify, python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: 0f2da6dde19a8fd50ec592baa4234d02869db7f5
base_tree: afcda57d42c599e5b6f6d4a92138cb55d3c5deaf
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-01T03:44:41Z
plan0_scope: [plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py, plugin/cards/failing-frame/harness.py, plugin/tests/test_lane_behaviour_lock.py]
builder_model: haiku
review_tree: 8d3ae885aac7
ptier: risky
ptier_why: sensitive: plugin/tests/test_guard_option_inventory.py; hook, guard, schema or migration path: plugin/tests/test_guard_option_inventory.py
verified: strong
unproven: [meaning]
lane_stop: merged 2026-12-01T07:10:09Z
deferred_to: T-9263
deferred_tree: c4c51e927181
pilot_tip: 27135dda1ff23e7e061673ad5b64b44b052c7919
pilot_inputs: 213aa7e3948f2284bb688921cd56c2eb73cc9b3fcfc3e81c5ee64f63e8a7b0ad
pilot_code: 9bd9ddc77bdd
pilot_ok: [adversary:27135dda1ff23e7e061673ad5b64b44b052c7919, edge:27135dda1ff23e7e061673ad5b64b44b052c7919, operator:27135dda1ff23e7e061673ad5b64b44b052c7919, maintainer:27135dda1ff23e7e061673ad5b64b44b052c7919]
pilot_outcome: accepted
pilot_reason: 
recoveries: [run_unfinished@2026-12-01T05:41:31Z]
changes_asked: a3bfef001702ffa60
changes_asked_at: 2026-12-01T05:58:43Z
changes_asked_tree: 8d3ae885aac7
builder_returned: 2026-12-01T06:24:19Z
returned_tip: 8d31713e1fc6413cad2267124e5448ca6bb65118
reviewed_tip: 8d31713e1fc6413cad2267124e5448ca6bb65118
accepted_tip: 8d31713e1fc6413cad2267124e5448ca6bb65118
accepted_at: 1796106689.2
---
# Batch: T-4240 audit leads, no reproducer yet: …; _run harness: a behaviour test that _ru…
## Raw request
> T-7205: T-4240 audit leads, no reproducer yet: (1) test_guard_option_inventory.py ~238-244 returns EMPTY for an unknown method call, so subprocess.run([args.x.resolve()]) may miss x; (2) ~298-301 drops labels that have an attribute, so a constructed object's .cmd may miss x
> (a follow-up captured on T-4240)
> T-7441: _run harness: a behaviour test that _run returns the fast-forward moment as merged_at (T-5004 follow-up; the current test pins source order only)
## Interpretation
Reading 1: do T-7205, T-7441 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8400. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7205 (superseded by criterion 3: the planning pass's verify, test_draft_verify, tests T-6976, not this change) — verify with `python3 plugin/tests/run.py test_draft_verify`
- [x] T-7441 (superseded by criterion 4: the planning pass's verify, test_draft_verify, tests T-6976, not this change) — verify with `python3 plugin/tests/run.py test_draft_verify`
- [x] T-7205: a method of a labelled value and an object's attribute keep their labels: test_guard_option_inventory's taint tests pass — verify with `python3 plugin/tests/run.py test_guard_option_inventory`
- [x] T-7441: _run returns the fast-forward moment as merged_at: test_lane_train's FastForwardMoment passes — verify with `python3 plugin/tests/run.py -k FastForwardMoment test_lane_train`
## Non-goals
## Approach (options → choice → why)
1. fails if: the guard-inventory fix is written from a guessed reproducer, since T-7205 has none yet; likely outcome: a test that pins the guess. 2. use what exists: write each behaviour test against the existing _run harness and guard inventory; fails if: the harness cannot return the fast-forward moment without a change. 3. do less: write only the T-7441 behaviour test and record T-7205 as still lacking a reproducer; likely outcome: the audit lead stays open. Choice 2 (60%): use the existing harness and write the failing reproducers first, so a real reproducer decides whether T-7205 is a bug.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, docs/map/ops-5.md; past FIXes T-7418.
## Execution prompt
## Steps
1. [x] T-7205: T-4240 audit leads, no reproducer yet: (1) test_guard_option_inventory.py ~238-244…
2. [x] T-7441: _run harness: a behaviour test that _run returns the fast-forward moment as merged_at…
## Resume here
<!-- auto -->
- 2026-12-01T05:53:43Z steps 2/2 done
- git: foreman/T-8400; 1 uncommitted: plugin/tests/test_guard_option_inventory.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py, plugin/tests/test_guard_option_inventory.py
## Docs impact
none: no user-facing docs describe the guard's option inventory
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard_option_inventory` → exit 0 · Ran 13 tests in 254.7s (4 jobs, 14 at a time; slowest: OptionInventory 38s, FixedGaps 0s, TaintReading 0s; cpu 41.0 s; waited 223 s of 255 s wall for a slot (88%), 375 s summed over jobs) / OK [ran] [tree c812787cba6b] [world c30dcdb9a4] (2026-12-01T03:54:07Z)
- (step 2) `python3 plugin/tests/run.py -k FastForwardMoment test_lane_train` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 14 at a time; slowest: FastForwardMoment 2s; cpu 2.1 s) / OK [ran] [tree 9492fb936491] [world c30dcdb9a4] (2026-12-01T04:07:17Z)
- (step 2) `python3 plugin/tests/run.py -k FastForwardMoment test_lane_train` → exit 0 · Ran 1 tests in 4.7s (1 jobs, 14 at a time; slowest: FastForwardMoment 3s; cpu 2.1 s) / OK [ran] [tree bebd7a47b1c0] [world c30dcdb9a4] (2026-12-01T04:14:59Z)
- (step 1) `python3 plugin/tests/run.py test_guard_option_inventory` → exit 0 · Ran 0 tests in 6.7s (0 jobs, 14 at a time; slowest: ; cpu 4.3 s); 13 more green in the cache / OK [ran] [tree bebd7a47b1c0] [world c30dcdb9a4] (2026-12-01T04:15:08Z)
- (audit intent) `sampo:fm-reviewer pass on the audit brief` → the named verify (test_draft_verify) runs 0 tests and covers neither change; evidence uses test_guard_option_inventory and test_lane_train.FastForwardMoment, both green [tree bebd7a47b1c0] (2026-12-01T04:15:28Z)
- (audit adversary) `sampo:fm-reviewer pass on the audit brief` → destructive sinks in pilotsig/release untouched and guarded (killsafe refuses non-int pids; release join path checked). Lead 1 gap (method args dropped) fixed: args.base.joinpath(args.x) reaches x; shlex.quote stays EMPTY [tree bebd7a47b1c0] (2026-12-01T04:15:30Z)
- (audit edge) `sampo:fm-reviewer pass on the audit brief` → no TTY, git, locale or timezone dependence; merged_at is epoch time; no edge found [tree bebd7a47b1c0] (2026-12-01T04:15:31Z)
- (audit operator) `sampo:fm-reviewer pass on the audit brief` → one time.time() per run, no subprocess, scan or hook added; NUMBERS: none, one clock read per run [tree bebd7a47b1c0] (2026-12-01T04:15:31Z)
- (audit maintainer) `sampo:fm-reviewer pass on the audit brief` → merged_at bound could not catch a start-of-run stamp: fixed by a 1 s delay in the stub before the real fast-forward; attr comment corrected; the new NOT_RUN_DEST entries (evolve, code, draft, ideas, source, mutate_model) are data with reasons [tree bebd7a47b1c0] (2026-12-01T04:15:32Z)
- (ac 1) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 14 at a time; slowest: ; cpu 2.4 s); 7 more green in the cache / OK [ran] [tree bebd7a47b1c0] [world c30dcdb9a4] (2026-12-01T04:16:13Z)
- (ac 2) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 14 at a time; slowest: ; cpu 2.4 s); 7 more green in the cache / OK [ran] [tree bebd7a47b1c0] [world c30dcdb9a4] (2026-12-01T04:16:13Z)
- (audit intent) `sampo:fm-reviewer pass on the audit brief; fixes: method-call arguments carried (lead 1), attr comment corrected, merged_at test stubs a 1 s delay; evidence: test_guard_option_inventory (13 OK), test_lane_train.FastForwardMoment (OK), test_lane_train module (237 OK), test_lanepilot_trigger (OK); test_draft_verify runs 0 tests` → named verify runs 0 tests; real evidence used [tree bebd7a47b1c0] (2026-12-01T04:16:13Z)
- (audit adversary) `sampo:fm-reviewer pass on the audit brief; fixes: method-call arguments carried (lead 1), attr comment corrected, merged_at test stubs a 1 s delay; evidence: test_guard_option_inventory (13 OK), test_lane_train.FastForwardMoment (OK), test_lane_train module (237 OK), test_lanepilot_trigger (OK); test_draft_verify runs 0 tests` → sinks guarded; lead 1 args fixed [tree bebd7a47b1c0] (2026-12-01T04:16:13Z)
- (audit edge) `sampo:fm-reviewer pass on the audit brief; fixes: method-call arguments carried (lead 1), attr comment corrected, merged_at test stubs a 1 s delay; evidence: test_guard_option_inventory (13 OK), test_lane_train.FastForwardMoment (OK), test_lane_train module (237 OK), test_lanepilot_trigger (OK); test_draft_verify runs 0 tests` → none found [tree bebd7a47b1c0] (2026-12-01T04:16:13Z)
- (audit operator) `sampo:fm-reviewer pass on the audit brief; fixes: method-call arguments carried (lead 1), attr comment corrected, merged_at test stubs a 1 s delay; evidence: test_guard_option_inventory (13 OK), test_lane_train.FastForwardMoment (OK), test_lane_train module (237 OK), test_lanepilot_trigger (OK); test_draft_verify runs 0 tests` → one clock read per run [tree bebd7a47b1c0] (2026-12-01T04:16:13Z)
- (audit maintainer) `sampo:fm-reviewer pass on the audit brief; fixes: method-call arguments carried (lead 1), attr comment corrected, merged_at test stubs a 1 s delay; evidence: test_guard_option_inventory (13 OK), test_lane_train.FastForwardMoment (OK), test_lane_train module (237 OK), test_lanepilot_trigger (OK); test_draft_verify runs 0 tests` → bound and comment fixed [tree bebd7a47b1c0] (2026-12-01T04:16:13Z)
- (ac 1) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 14 at a time; slowest: ; cpu 2.5 s); 7 more green in the cache / OK [ran] [tree bebd7a47b1c0e77dd31f2368fd9f946313944418] [world c30dcdb9a4] (2026-12-01T05:29:24Z)
- (ac 2) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 14 at a time; slowest: ; cpu 2.3 s); 7 more green in the cache / OK [ran] [tree bebd7a47b1c0e77dd31f2368fd9f946313944418] [world c30dcdb9a4] (2026-12-01T05:29:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bebd7a47b1c0] (2026-12-01T05:32:35Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bebd7a47b1c0] (2026-12-01T05:32:35Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bebd7a47b1c0] (2026-12-01T05:32:36Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree bebd7a47b1c0] (2026-12-01T05:32:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c4c51e927181] (2026-12-01T05:35:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c4c51e927181] (2026-12-01T05:35:55Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c4c51e927181] (2026-12-01T05:35:56Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c4c51e927181] (2026-12-01T05:35:56Z)
- (audit intent) `fm audit run (findings deferred to T-9263)` → ok [tree c4c51e927181] (2026-12-01T05:35:57Z)
- `python3 plugin/tests/run.py -k FastForwardMoment test_lane_train` → ✗ exit 1 · Ran 1 tests in 9.8s (1 jobs, 14 at a time; slowest: FastForwardMoment 2s; cpu 7.3 s) / FAILED (1 classes: test_lane_train.FastForwardMoment) (start tree + this task's tests) [ran] [tree 3e82a28ccf5d] [world c30dcdb9a4] (2026-12-01T05:49:26Z)
- `python3 plugin/tests/run.py -k FastForwardMoment test_lane_train` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 14 at a time; slowest: FastForwardMoment 2s; cpu 2.0 s) / OK [ran] [tree 3e82a28ccf5d] [world c30dcdb9a4] (2026-12-01T05:49:26Z)
- (step 1) `python3 plugin/tests/run.py test_guard_option_inventory` → exit 0 · Ran 0 tests in 6.1s (0 jobs, 14 at a time; slowest: ; cpu 4.5 s); 13 more green in the cache / OK [ran] [tree 3e82a28ccf5d] [world c30dcdb9a4] (2026-12-01T05:49:48Z)
- (step 2) `python3 plugin/tests/run.py -k FastForwardMoment test_lane_train` → exit 0 · Ran 1 tests in 5.8s (1 jobs, 14 at a time; slowest: FastForwardMoment 2s; cpu 2.1 s) / OK [ran] [tree 3e82a28ccf5d] [world c30dcdb9a4] (2026-12-01T05:49:55Z)
- (ac 1) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 14 at a time; slowest: ; cpu 3.5 s); 7 more green in the cache / OK [ran] [tree 3e82a28ccf5d] [world c30dcdb9a4] (2026-12-01T05:50:02Z)
- (ac 2) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 4.6s (0 jobs, 14 at a time; slowest: ; cpu 3.4 s); 7 more green in the cache / OK [ran] [tree 3e82a28ccf5d] [world c30dcdb9a4] (2026-12-01T05:50:08Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_option_inventory` → exit 0 · Ran 0 tests in 6.3s (0 jobs, 14 at a time; slowest: ; cpu 4.7 s); 13 more green in the cache / OK [ran] [tree 3e82a28ccf5d] [world c30dcdb9a4] (2026-12-01T05:50:15Z)
- (ac 4) `python3 plugin/tests/run.py -k FastForwardMoment test_lane_train` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 14 at a time; slowest: FastForwardMoment 2s; cpu 2.0 s) / OK [ran] [tree 3e82a28ccf5d] [world c30dcdb9a4] (2026-12-01T05:50:21Z)
- (audit intent) `sampo:fm-reviewer a9e110e1d4423d1b5` → approve with nits, 1 finding [tree 3e82a28ccf5d] (2026-12-01T05:53:31Z)
- (audit edge) `sampo:fm-reviewer a9e110e1d4423d1b5` → approve with nits, 0 findings [tree 3e82a28ccf5d] (2026-12-01T05:53:31Z)
- (audit operator) `sampo:fm-reviewer a9e110e1d4423d1b5` → approve with nits, 0 findings [tree 3e82a28ccf5d] (2026-12-01T05:53:31Z)
- (audit maintainer) `sampo:fm-reviewer a9e110e1d4423d1b5` → approve with nits, 1 finding [tree 3e82a28ccf5d] (2026-12-01T05:53:31Z)
- (audit intent) `fm-reviewer, read-only, on 8d31713e1f` → No blocking findings. The two Flow hunks are behaviour-neutral against foreman/build (receiver evaluated once, labels kept); the T-7205 leads are pinned in base at test_guard_option_inventory.py:874-885; the NOT_RUN_DEST entries are base content. AC3 passes on the tree. The earlier 'newly reached' decision wording was wrong; corrected by a decision on T-8400. [tree 8d3ae885aac7] (2026-12-01T05:59:17Z)
- (audit adversary) `fm-reviewer, read-only, on 8d31713e1f` → HIGH: bench.py ~1366-1373 lets bench versions --source point at any git folder; it runs that folder's plugin at REV via --plugin-dir with bypassPermissions, and the guard never reads --source, so the 'source' exemption is not backed by code. Not fixed in T-8400 (bench behaviour outside this task's scope): captured as T-9271 (SECURITY, urgent); kept as a residual risk in the final report; the decision on T-8400 records the trust basis. [tree 8d3ae885aac7] (2026-12-01T05:59:18Z)
- (audit edge) `fm-reviewer earlier pass on 7b786b78a3` → no findings; the change since is a reworded string only. [tree 8d3ae885aac7] (2026-12-01T05:59:19Z)
- (audit operator) `fm-reviewer earlier pass on 7b786b78a3` → no findings; the change since is a reworded string only. [tree 8d3ae885aac7] (2026-12-01T05:59:20Z)
- (audit maintainer) `fm-reviewer earlier pass on 7b786b78a3` → LOW: the train.py comments name no step; kept on purpose (they explain why merged_at is stamped after the fast-forward); decision recorded on T-8400. [tree 8d3ae885aac7] (2026-12-01T05:59:21Z)
- (step 1) `python3 plugin/tests/run.py test_guard_option_inventory` → exit 0 · Ran 0 tests in 8.6s (0 jobs, 14 at a time; slowest: ; cpu 4.5 s); 13 more green in the cache / OK [ran] [tree 8d3ae885aac7] [world c30dcdb9a4] (2026-12-01T05:59:36Z)
- (step 2) `python3 plugin/tests/run.py -k FastForwardMoment test_lane_train` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 14 at a time; slowest: FastForwardMoment 2s; cpu 2.0 s) / OK [ran] [tree 8d3ae885aac7] [world c30dcdb9a4] (2026-12-01T05:59:45Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_option_inventory` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T05:59:36Z [ran] [tree 8d3ae885aac7] [world c30dcdb9a4] (2026-12-01T06:00:12Z)
- (ac 4) `python3 plugin/tests/run.py -k FastForwardMoment test_lane_train` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T05:59:45Z [ran] [tree 8d3ae885aac7] [world c30dcdb9a4] (2026-12-01T06:00:12Z)
- (audit adversary) `intent, adversary, edge, operator, maintainer via fm-reviewer on 8d31713e1f; the adversary HIGH is a residual risk captured as T-9271` → bench versions --source runs an arbitrary git folder's plugin; captured as T-9271 (urgent), residual risk in the report [tree 8d3ae885aac7] (2026-12-01T06:00:12Z)
- (ac 1) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 4.9s (0 jobs, 14 at a time; slowest: ; cpu 3.5 s); 7 more green in the cache / OK [ran] [tree 8d3ae885aac712dde25ff5fda4e06ab5e232b39e] [world c30dcdb9a4] (2026-12-01T06:24:45Z)
- (ac 2) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 5.0s (0 jobs, 14 at a time; slowest: ; cpu 3.5 s); 7 more green in the cache / OK [ran] [tree 8d3ae885aac712dde25ff5fda4e06ab5e232b39e] [world c30dcdb9a4] (2026-12-01T06:24:45Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_option_inventory` → exit 0 · Ran 0 tests in 6.3s (0 jobs, 14 at a time; slowest: ; cpu 4.5 s); 13 more green in the cache / OK [ran] [tree 8d3ae885aac712dde25ff5fda4e06ab5e232b39e] [world c30dcdb9a4] (2026-12-01T06:24:45Z)
- (ac 4) `python3 plugin/tests/run.py -k FastForwardMoment test_lane_train` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 14 at a time; slowest: FastForwardMoment 2s; cpu 2.0 s) / OK [ran] [tree 8d3ae885aac712dde25ff5fda4e06ab5e232b39e] [world c30dcdb9a4] (2026-12-01T06:24:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8d3ae885aac7] (2026-12-01T06:31:18Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8d3ae885aac7] (2026-12-01T06:31:18Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8d3ae885aac7] (2026-12-01T06:31:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8d3ae885aac7] (2026-12-01T06:31:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8d3ae885aac7] (2026-12-01T06:31:19Z)
## Log
- 2026-11-29T23:27:31Z created
- 2026-12-01T03:43:49Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:44:31Z planning pass: scope plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py, plugin/cards/failing-frame/harness.py, plugin/tests/test_lane_behaviour_lock.py
- 2026-12-01T03:44:36Z lane: ~/.claude/foreman.lanes/T-8400 on foreman/T-8400
- 2026-12-01T03:44:41Z focused
- 2026-12-01T03:44:41Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-01T03:45:06Z focused
- 2026-12-01T03:46:01Z set scope=['plugin/lib/sampo/auditrun.py', 'plugin/tests/test_audit_run.py', 'plugin/cards/failing-frame/harness.py', 'plugin/tests/test_lane_behaviour_lock.py', 'plugin/tests/test_guard_option_inventory.py']
- 2026-12-01T03:46:05Z scope widened: plugin/tests/test_guard_option_inventory.py holds the taint walk (Flow) that T-7205 leads 1 and 2 are in, and its TaintReading tests are the reproducers
- 2026-12-01T03:55:21Z set scope=['plugin/lib/sampo/auditrun.py', 'plugin/tests/test_audit_run.py', 'plugin/cards/failing-frame/harness.py', 'plugin/tests/test_lane_behaviour_lock.py', 'plugin/tests/test_guard_option_inventory.py', 'plugin/tests/test_lane_train.py']
- 2026-12-01T03:55:22Z scope widened: plugin/tests/test_lane_train.py holds the T-7441 behaviour test (FastForwardMoment: _run returns merged_at at the fast-forward moment); T-7441 names the harness there
- 2026-12-01T03:55:32Z set scope=['plugin/lib/sampo/auditrun.py', 'plugin/tests/test_audit_run.py', 'plugin/cards/failing-frame/harness.py', 'plugin/tests/test_lane_behaviour_lock.py', 'plugin/tests/test_guard_option_inventory.py', 'plugin/tests/test_lane_train.py', 'plugin/lib/sampo/train.py']
- 2026-12-01T03:55:33Z scope widened: plugin/lib/sampo/train.py: _run returns merged_at (the fast-forward's moment) — the T-7441 harness asks for it
- 2026-12-01T04:13:13Z hypothesis: the method-call fall-through (receiver labelled + args) plus the attr carry flags only the five+evolve data options; the rerun checks it. Rules out: shlex.quote (TaintReading green now, module call stays EMPTY); lead 2 comment fixed
- 2026-12-01T04:16:46Z done
- 2026-12-01T04:17:00Z committed 939104701b (3 files)
- 2026-12-01T05:29:16Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T05:35:10Z merged foreman/T-8400 in merge train
- 2026-12-01T05:46:16Z set scope=['plugin/lib/sampo/auditrun.py', 'plugin/tests/test_audit_run.py', 'plugin/cards/failing-frame/harness.py', 'plugin/tests/test_lane_behaviour_lock.py', 'plugin/tests/test_guard_option_inventory.py', 'plugin/tests/test_lane_train.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_draft_verify.py']
- 2026-12-01T05:46:17Z scope: test_draft_verify.py added so its round-1 test (T-8283's, not this task's) can be reverted to the pre-round-1 file
- 2026-12-01T05:46:31Z criterion 1 text: T-7205: T-4240 audit leads, no reproducer yet: (1) test_guard_option_inventory.py ~238-244… works → T-7205 (superseded by criterion 3: the planning pass's verify, test_draft_verify, tests T-6976, not this change)
- 2026-12-01T05:46:32Z criterion 2 text: T-7441: _run harness: a behaviour test that _run returns the fast-forward moment as merged_at… works → T-7441 (superseded by criterion 4: the planning pass's verify, test_draft_verify, tests T-6976, not this change)
- 2026-12-01T06:00:01Z scope: the files listed (CHANGELOG.md, docs/map, plugin/lib/fmguard.py, cli.py, core.py, and others) are trunk's changes that the merge of foreman/build brought into this lane (commit 7b786b78a3); the lane's own edits are plugin/tests/test_draft_verify.py, plugin/tests/test_guard_option_inventory.py, plugin/tests/test_lane_train.py and plugin/lib/sampo/train.py, all in scope
- 2026-12-01T06:00:33Z done
- 2026-12-01T06:24:19Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T07:10:09Z merged foreman/T-8400 in merge train
- 2026-12-01T07:10:14Z lane removed: ~/.claude/foreman.lanes/T-8400
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-8312 [FIX M, active, 3 steps] Batch: place.py drops the model answer on the …; Bench swe: T-3775 item 2 (matplotlib P2…; Bench swe: git add -u drops … — lesson: A test…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a method call on a labelled value derives from its arguments too; a module function does not (shlex.quote)
- A decision text is a claim: the earlier 'newly reached' wording was wrong, and a reviewer caught it against base; check a claim against base before recording it
## Files touched
- plugin/tests/test_guard_option_inventory.py
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/train.py
- plugin/tests/test_draft_verify.py
- CHANGELOG.md
- docs/map/files-lib-3.md
- docs/map/files-lib-5.md
- plugin/lib/fmguard.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/killsafe.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/place.py
- plugin/lib/sampo/placebench.py
- plugin/lib/sampo/tidy.py
- plugin/lib/sampo/triggers.py
- plugin/tests/_run_sampo.py
- plugin/tests/helpers.py
- plugin/tests/run.py
- plugin/tests/test_cli.py
- plugin/tests/test_guard.py
- plugin/tests/test_killsafe.py
- plugin/tests/test_land_merged.py
- plugin/tests/test_lane_land.py
- plugin/tests/test_lanes.py
- plugin/tests/test_louhi_models.py
- plugin/tests/test_placebench.py
- plugin/tests/test_prove.py
- plugin/tests/test_run.py
