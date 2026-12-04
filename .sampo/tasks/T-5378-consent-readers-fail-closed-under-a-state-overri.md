---
id: T-5378
type: SECURITY
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/risk.py, plugin/lib/sampo/profile.py, plugin/lib/sampo/plugins.py, plugin/tests/test_state_override.py, MASTER.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/edit.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pr.py, plugin/lib/sampo/prove.py, plugin/lib/sampo/release.py, plugin/lib/sampo/settings.py, plugin/lib/sampo/train.py, plugin/tests/test_hooks.py, plugin/tests/fixtures/fm_trusting.py, plugin/tests/fixtures/harness_guard.py, plugin/tests/fixtures/hook_trusting.py, plugin/tests/fixtures/train_trusting.py, plugin/tests/fixtures/trusting_children.py, plugin/tests/fixtures/release_trusting.py, plugin/tests/test_release_py.py, plugin/tests/test_state_write_inventory.py, plugin/tests/state_write_pins.json, plugin/tests/helpers.py, plugin/lib/sampo/smith.py]
depends_on: []
source: user
created: 2026-11-19T16:29:45Z
updated: 2026-12-03T13:57:56Z
builder_model: haiku
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-19T16:31:14Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/risk.py, plugin/lib/sampo/profile.py, plugin/lib/sampo/plugins.py, plugin/tests/test_state_override.py, MASTER.md]
pilot_for: tip:acdba7bbeb6a2c05cfbae2d0d571c151d78bbf4f
review_tree: 5864a9b87c05
lane_branch: foreman/T-5378
base: 6a87c7b320b5763ffe7bed7ea60439b837e42439
base_tree: 204167cc03bad2d33fd34e62d4e8ab3c9c4d7ddc
resolves: [uncommitted@2026-11-25T15:45:09Z, uncommitted@2026-11-25T17:08:09Z, merge_conflict@2026-12-02T09:18:11Z]
pilot_tip: acdba7bbeb6a2c05cfbae2d0d571c151d78bbf4f
pilot_code: 513569450f61
pilot_ok: [maintainer:acdba7bbeb6a2c05cfbae2d0d571c151d78bbf4f]
pilot_done_at: 2026-12-03T03:44:34Z
pilot_exc_tip: acdba7bbeb6a2c05cfbae2d0d571c151d78bbf4f
pilot_exc_tries: 3
pilot_reason: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
pilot_inputs: b4a018f1a97114828556fd5d3c2578eea76faa571a2f415c2a27790b7809a38a
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:44:34Z
deferred_to: T-9987
deferred_tree: e02857bdfbb9
reviewed_tip: 3ea300108a3c7f174a5aa8cc4758da792938825c
ptier: risky
ptier_why: SECURITY; sensitive: plugin/tests/fixtures/harness_guard.py; hook, guard, schema or migration path: plugin/tests/fixtures/harness_guard.py
accepted_tip: 3ea300108a3c7f174a5aa8cc4758da792938825c
accepted_at: 1796204114.8
parked_tip: 3aec2eacc8abae97f879e4a9bb7c8d2ba07a9d41
parked_for: T-9480
pilot_started: 1796203090
pilot_escalated: after one builder relaunch, still red: intent, adversary, edge, operator (12 fix rounds): 1 fix round spent
lane_stop_tip: 3ea300108a3c7f174a5aa8cc4758da792938825c
run_kept: ~/.claude/foreman.lanes/T-5378
changes_asked: a7581889cda4ab96c
changes_asked_at: 2026-12-02T10:15:04Z
changes_asked_tree: 15b37fdc93e0
resume_model: sonnet
pilot_done_for: tip:acdba7bbeb6a2c05cfbae2d0d571c151d78bbf4f
pilot_done_tip: acdba7bbeb6a2c05cfbae2d0d571c151d78bbf4f
pilot_outcome: exception
hand_close: 2026-12-03T05:10:01Z
paused_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
review_freed: 2026-12-03T13:57:38Z
---
# Consent readers fail closed under a state override (slice A of T-5372)
## Raw request
> Consent readers fail closed under a state override (slice A of T-5372)
## Interpretation
Reading 1 (chosen): every consent reader of c.state_dir() returns no-grant when core.state_overridden() is true, and PANIC also honours the real state. Reading 2 (ruled out): change state_dir itself to ignore env, because tests and bench would then touch the real consent files.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Under FOREMAN_STATE or FOREMAN_HOME override, trust.json, project meta standing yes and autonomy, selfgate ledger approvals, risk_off.json, pause-stamp, vetoes.json, profile autonomy and plugin-trust.json grant nothing, and a real-state PANIC still counts — verify with `python3 plugin/tests/run.py test_state_override`
## Non-goals
## Approach (options → choice → why)
1) use what exists: core.state_overridden() from T-2282 checked in each reader (trust.json core.py:752, read_meta standing/autonomy, selfgate.approved selfgate.py:516, risk_off risk.py:39, pause-stamp core.py:803, vetoes core.py:6587, profile autonomy profile.py:397, plugin-trust plugins.py:510); likely outcome: planted files grant nothing. 2) do less: only trust and meta; fails if a planted ledger or risk_off still grants. 3) HMAC-sign consent files; fails if same-uid session reads the key. Choice 1 (85%): readers decide, so failing closed holds however the variable was set. Headless children that set FOREMAN_STATE get their consent passed explicitly, never read from the moved state (T-5372 log self-critique); the sandbox fallback core.py:489-493 stays allowed.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, docs/map/files-lib-4.md, docs/map/files-lib-3.md, plugin/lib/sampo/lanes.py; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] Failing tests first: new plugin/tests/test_state_override.py plants each consent file under a tmp state and asserts it grants nothing
2. [x] Route each reader through core.state_overridden() and fail closed; PANIC honours real state
## Resume here
<!-- auto -->
- 2026-12-02T10:13:46Z steps 2/2 done
- git: foreman/T-5378; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_state_override.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_state_override` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 2.0s (1 jobs, 8 at a time; slowest: loader._FailedTest 0s; cpu 1.4 s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 78af4a216de2] [world c30dcdb9a4] (2026-11-19T16:37:18Z)
- (ac 1) `python3 plugin/tests/run.py test_state_override` → exit 0 · Ran 13 tests in 7.1s (1 jobs, 8 at a time; slowest: Overridden 0s; cpu 5.7 s) / OK [ran] [tree b3447d2d86fd] [world c30dcdb9a4] (2026-11-19T16:40:14Z)
- (step 2) `python3 plugin/tests/run.py test_state_override` → exit 0 · Ran 0 tests in 2.9s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 13 more green in the cache / OK [ran] [tree b3447d2d86fd] [world c30dcdb9a4] (2026-11-19T16:40:18Z)
- (ac 1) `python3 plugin/tests/run.py test_state_override` → exit 0 · Ran 15 tests in 7.6s (1 jobs, 8 at a time; slowest: Overridden 0s; cpu 4.6 s) / OK [ran] [tree 3065fd543f4c] [world c30dcdb9a4] (2026-11-19T16:53:03Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks test_agents test_hunks test_profile test_plan_gate_reads test_stories test_usage_age test_cloned_config test_run_cache test_affected_subprocess test_state_override` → exit 0 · run.py: skipped 32 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree b189b6163c62] [world c30dcdb9a4] (2026-11-19T17:50:01Z)
- (ac 1) `python3 plugin/tests/run.py test_state_override 2>&1 | tail -40` → exit 0 · Ran 15 tests in 39.3s (1 jobs, 16 at a time; slowest: Overridden 1s; cpu 10.4 s; waited 20 s of 39 s wall for a slot (51%), 20 s summed over jobs) / OK [ran] [tree c39333b70df0] [world c30dcdb9a4] (2026-11-22T08:37:48Z)
- (step 1) `python3 plugin/tests/run.py test_state_override` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 16 at a time; slowest: ; cpu 2.5 s); 15 more green in the cache / OK [ran] [tree c39333b70df0] [world c30dcdb9a4] (2026-11-22T08:38:03Z)
- (ac 1) `python3 plugin/tests/run.py test_state_override` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 15 more green in the cache / OK [ran] [tree c39333b70df0] [world c30dcdb9a4] (2026-11-22T08:38:09Z)
- (step 2) `python3 plugin/tests/run.py test_state_override` → exit 0 · Ran 0 tests in 3.6s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 15 more green in the cache / OK [ran] [tree c39333b70df0] [world c30dcdb9a4] (2026-11-22T08:51:25Z)
- (ac 1) `python3 plugin/tests/run.py test_state_override 2>&1 | tail -60` → ✗ exit 1 · Ran 27 tests in 9.4s (1 jobs, 16 at a time; slowest: Overridden 1s; cpu 5.7 s) / FAILED (1 classes: test_state_override.Overridden) [ran] [tree 102717857fbd] [world c30dcdb9a4] (2026-11-22T09:05:56Z)
- (ac 1) `python3 plugin/tests/run.py test_state_override 2>&1 | tail -30` → ✗ exit 1 · Ran 27 tests in 23.3s (1 jobs, 16 at a time; slowest: Overridden 1s; cpu 5.3 s; waited 13 s of 23 s wall for a slot (56%), 13 s summed over jobs) / FAILED (1 classes: test_state_override.Overridden) [ran] [tree cd64f788950b] [world c30dcdb9a4] (2026-11-22T09:06:32Z)
- (ac 1) `python3 plugin/tests/run.py test_state_override 2>&1 | tail -12` → exit 0 · Ran 27 tests in 22.3s (1 jobs, 16 at a time; slowest: Overridden 2s; cpu 9.1 s) / OK [ran] [tree 245317c67e3c] [world c30dcdb9a4] (2026-11-22T09:07:08Z)
- (ac 1) `python3 plugin/tests/run.py test_state_override` → exit 0 · Ran 27 tests in 9.8s (1 jobs, 16 at a time; slowest: Overridden 1s; cpu 8.7 s) / OK [ran] [tree fdd736dd4306] [world c30dcdb9a4] (2026-11-22T09:36:42Z)
- (audit intent) `lead close read of a7b3fee54 against the six review items` → pass: all ten publish-grant reads in pr/release/train go through consent_allow, needs_approval's confirm and approved follow the override, fixtures refuse outside the harness; test_state_override 27 OK [tree fdd736dd4306] (2026-11-22T09:37:56Z)
- (audit adversary) `lead security close read: train._grant_of/_ship/_settle, harness_guard marker rules` → pass: a session's own --allow publish grants nothing under a moved state; the raw read stays only in _give_back (restore-only, commented); the fixture marker must be a same-uid regular file naming this tree's helpers.py and the default home is refused; same-uid marker forgery is the stated boundary [tree fdd736dd4306] (2026-11-22T09:37:56Z)
- (audit edge) `lead read: sandbox fallback, memo TTL, drop_veto under override` → pass: the fallback counts as an override (fails closed), consent_overridden memoized 5 s keyed on the five env roots with reset_consent_memo, drop_veto names where vetoes live [tree fdd736dd4306] (2026-11-22T09:37:57Z)
- (audit operator) `lead read of trust/standing/doctor lines` → pass: each says why the standing yes is off (consent_note, a doctor line) [tree fdd736dd4306] (2026-11-22T09:37:57Z)
- (audit maintainer) `lead read of the fixture child rewrite` → pass with a note: trusting_children matches argv shape, so a new ship spawn site fails closed (refused, never granted); two raw readers left (smith confirm, hooks plugin spend) captured [tree fdd736dd4306] (2026-11-22T09:37:57Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_state_override 2>&1 | tail -15` → exit 0 · Ran 27 tests in 9.1s (1 jobs, 16 at a time; slowest: Overridden 0s; cpu 8.8 s) / OK [ran] [tree d55ac90a4725] [world c30dcdb9a4] (2026-11-25T13:37:06Z)
- (ac 1) `timeout 200 python3 plugin/tests/run.py test_state_override 2>&1 | grep -B2 -A12 "^FAIL:\|^ERROR:" | head -60` → ✗ exit 1 · Ran 27 tests in 0.391s / FAILED (failures=2) [ran] [tree c013d6989a03] [world c30dcdb9a4] (2026-11-25T14:09:50Z)
- (ac 1) `timeout 200 python3 plugin/tests/run.py test_state_override 2>&1 | grep -A12 "^FAIL:\|^ERROR:" | head -40` → ✗ exit 1 · Ran 27 tests in 0.359s / FAILED (failures=2) [ran] [tree 36c9c6c5f09c] [world c30dcdb9a4] (2026-11-25T14:10:22Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_state_write_inventory test_state_override 2>&1 | tail -12` → exit 0 · Ran 34 tests in 5.6s (2 jobs, 16 at a time; slowest: StateWriteInventory 5s, Overridden 0s; cpu 5.8 s) / OK [ran] [tree c5e33cf3a291] [world c30dcdb9a4] (2026-11-25T14:45:07Z)
- (ac 1) `python3 plugin/tests/run.py test_state_override` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 5.6 s); 27 more green in the cache / OK [ran] [tree c5e33cf3a291] [world c30dcdb9a4] (2026-11-25T14:45:23Z)
- (step 1) `python3 plugin/tests/run.py test_state_override test_state_write_inventory` → exit 0 · Ran 7 tests in 14.4s (1 jobs, 16 at a time; slowest: StateWriteInventory 5s; cpu 14.0 s); 27 more green in the cache / OK [ran] [tree c5e33cf3a291] [world c30dcdb9a4] (2026-11-25T14:45:38Z)
- (step 2) `python3 plugin/tests/run.py test_state_override test_state_write_inventory test_release_py test_migrate` → exit 0 · Ran 10 tests in 24.5s (1 jobs, 16 at a time; slowest: Release 6s; cpu 21.2 s); 59 more green in the cache / OK [ran] [tree c5e33cf3a291] [world c30dcdb9a4] (2026-11-25T14:46:03Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_state_override 2>&1 | grep -B3 -A25 "^ERROR: test_a_self" | head -80` → ✗ exit 1 · Ran 28 tests in 2.7s (1 jobs, 16 at a time; slowest: Overridden 1s; cpu 1.5 s) / FAILED (1 classes: test_state_override.Overridden) [ran] [tree 61d462c0f504] [world c30dcdb9a4] (2026-11-25T14:50:13Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_state_override test_selfgate 2>&1 | grep -v "^run.py" | tail -8` → exit 0 · Ran 98 tests in 63.3s (12 jobs, 16 at a time; slowest: Overridden 1s, ReplayChunks 1s, MergedJudgment 1s; cpu 4.6 s; waited 61 s of 63 s wall for a slot (97%), 525 s summed over jobs) / OK [ran] [tree dfeb7238a361] [world c30dcdb9a4] (2026-11-25T14:51:24Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 500 python3 plugin/tests/run.py test_state_override test_state_write_inventory test_release_py test_exam_kinds 2>&1 | tail -6` → exit 0 · Ran 61 tests in 114.2s (22 jobs, 16 at a time; slowest: Compare 112s, Kinds 35s, StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 11s; cpu 139.5 s; waited 81 s of 114 s wall for a slot (71%), 131 s summed over jobs) / OK [ran] [tree f3075b4e9b70] [world c30dcdb9a4] (2026-11-25T17:15:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f3075b4e9b70] (2026-11-25T17:21:34Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree aa822cc45a87] (2026-11-25T19:04:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree aa822cc45a87] (2026-11-25T19:10:40Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree aa822cc45a87] (2026-11-25T20:41:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree aa822cc45a87] (2026-11-26T03:11:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree aa822cc45a87] (2026-11-27T01:01:37Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree aa822cc45a87] (2026-11-27T08:14:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree aa822cc45a87] (2026-11-27T08:14:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree aa822cc45a87] (2026-11-27T16:04:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree aa822cc45a87] (2026-11-27T20:53:00Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree aa822cc45a87] (2026-11-27T22:34:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree aa822cc45a87] (2026-11-29T05:39:39Z)
- (audit intent) `fm audit run (findings deferred to T-7869)` → ok [tree aa822cc45a87] (2026-11-29T05:39:39Z)
- (audit edge) `fm audit run (findings deferred to T-7869)` → ok [tree aa822cc45a87] (2026-11-29T05:39:40Z)
- (audit operator) `fm audit run (findings deferred to T-7869)` → ok [tree aa822cc45a87] (2026-11-29T05:39:40Z)
- (audit maintainer) `fm audit run (findings deferred to T-7869)` → ok [tree aa822cc45a87] (2026-11-29T05:39:41Z)
- (audit adversary) `fm-reviewer adversary pass on git diff foreman/build...3aec2eacc8, prior-round fixes re-read at the tip` → accept: no HIGH; MED/LOW filed as T-9970; raw meta reads filed as T-9969 [tree aa822cc45a87] (2026-12-02T08:50:21Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e02857bdfbb9] (2026-12-02T09:32:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e02857bdfbb9] (2026-12-02T09:33:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e02857bdfbb9] (2026-12-02T09:33:01Z)
- (audit intent) `fm audit run (findings deferred to T-9987)` → ok [tree e02857bdfbb9] (2026-12-02T09:33:02Z)
- (audit edge) `fm audit run (findings deferred to T-9987)` → ok [tree e02857bdfbb9] (2026-12-02T09:33:04Z)
- (audit maintainer) `fm audit run (findings deferred to T-9987)` → ok [tree e02857bdfbb9] (2026-12-02T09:33:05Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_state_override 2>&1 | tail -15` → exit 0 · Ran 32 tests in 47.5s (1 jobs, 14 at a time; slowest: Overridden 2s; cpu 16.5 s; waited 20 s of 47 s wall for a slot (42%), 20 s summed over jobs) / OK [ran] [tree 15b37fdc93e0] [world c30dcdb9a4] (2026-12-02T10:08:35Z)
- (step 1) `python3 plugin/tests/run.py test_state_override` → exit 0 · Ran 0 tests in 19.6s (0 jobs, 14 at a time; slowest: ; cpu 12.1 s); 32 more green in the cache / OK [ran] [tree 15b37fdc93e0] [world c30dcdb9a4] (2026-12-02T10:09:08Z)
- (step 2) `python3 plugin/tests/run.py test_state_override test_prove` → exit 0 · Ran 165 tests in 633.3s (73 jobs, 14 at a time; slowest: HangingRedRun 11s, ReleaseProof 8s, DataProof 5s; cpu 97.8 s; waited 584 s of 633 s wall for a slot (92%), 6956 s summed over jobs; left free slots to others: a priority run 5 s of 633 s wall); 32 more green in the cache / OK [ran] [tree 5864a9b87c05] [world c30dcdb9a4] (2026-12-02T10:19:43Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5864a9b87c05] (2026-12-02T10:34:14Z)
## Log
- 2026-11-19T16:29:45Z created
- 2026-11-19T16:29:58Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_state_override`
- 2026-11-19T16:30:01Z builds on T-2282 (not yet on trunk); not a depends_on
- 2026-11-19T16:30:11Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/risk.py', 'plugin/lib/sampo/profile.py', 'plugin/lib/sampo/plugins.py', 'plugin/tests/test_state_override.py', 'MASTER.md']
- 2026-11-19T16:30:45Z set priority=urgent
- 2026-11-19T16:30:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5378.builder.md
- 2026-11-19T16:31:14Z focused
- 2026-11-19T16:31:14Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-22T04:02:10Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a933d6f7f62f8cad7 removed, work kept on worktree-agent-a933d6f7f62f8cad7 — recovery 1 of 2: process ended with work uncommitted
- 2026-11-22T04:02:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5378.builder.md
- 2026-11-22T08:35:37Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a31f4b6e6489b5fe0: its start point is now this checkout's (was 1a5a7ef53); work done in the other is not in this diff
- 2026-11-22T08:35:37Z focused
- 2026-11-22T08:52:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T09:37:02Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T16:05:32Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough, test_run.Load)
- 2026-11-22T16:05:34Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough, test_run.Load)
- 2026-11-22T18:57:42Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a31f4b6e6489b5fe0 removed, work kept on worktree-agent-a31f4b6e6489b5fe0 — recovery 2 of 2: red after merge
- 2026-11-22T18:57:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5378.builder.md
- 2026-11-25T13:34:17Z lane: ~/.claude/foreman.lanes/T-5378 on foreman/T-5378
- 2026-11-25T13:34:22Z focused
- 2026-11-25T13:47:12Z steer: the prior T-5378 lineage (worktree-agent-a31f4b6e6489b5fe0, commit a7b3fee54) was re-applied on HEAD as its full delta against merge-base 8bbc2c773 (git diff 8bbc2c773 a7b3fee54 | git apply -3); 3-way conflicts in train.py, hooks.py, helpers.py resolved; standing_ship (T-5938 auto-ship yes) added as a consent reader with a test. Scope widened to the files that delta touches (every consent reader in them: edit, hooks, settings, lanes, prove, doctor, pr, release, cli, test_hooks), since each builds its fmguard Ctx from the consent readers.
- 2026-11-25T13:47:16Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/risk.py', 'plugin/lib/sampo/profile.py', 'plugin/lib/sampo/plugins.py', 'plugin/tests/test_state_override.py', 'MASTER.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/edit.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pr.py', 'plugin/lib/sampo/prove.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/settings.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_hooks.py', 'plugin/tests/fixtures/fm_trusting.py', 'plugin/tests/fixtures/harness_guard.py', 'plugin/tests/fixtures/hook_trusting.py', 'plugin/tests/fixtures/train_trusting.py', 'plugin/tests/fixtures/trusting_children.py']
- 2026-11-25T13:47:36Z scope: widened to the files the consent-reader delta touches (every fmguard Ctx and consent read in them): cli, doctor, edit, hooks, lanes, pr, prove, release, settings, train, test_hooks and the fixtures; reason: each reads a consent (standing, allow, approve_reads, publish grant) that must fail closed under an override
- 2026-11-25T14:11:07Z T-5378: harness_guard compared FOREMAN_HOME with HOME's default home; test_migrate sets HOME to a scratch folder, so its marked home was refused as the user's own. Guard now uses the account's home (pwd), like real_state_dirs. test_state_override's refuses-own-home test now uses the account home read before setUp mocks pwd, with no marker written.
- 2026-11-25T14:11:08Z T-5378: test_close_one_view.Guard fails on clean HEAD too: offenders() on git show HEAD:plugin/lib/sampo/cli.py flags affected and _others_merged_in (pre-existing, not this change).
- 2026-11-25T14:40:43Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/risk.py', 'plugin/lib/sampo/profile.py', 'plugin/lib/sampo/plugins.py', 'plugin/tests/test_state_override.py', 'MASTER.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/edit.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pr.py', 'plugin/lib/sampo/prove.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/settings.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_hooks.py', 'plugin/tests/fixtures/fm_trusting.py', 'plugin/tests/fixtures/harness_guard.py', 'plugin/tests/fixtures/hook_trusting.py', 'plugin/tests/fixtures/train_trusting.py', 'plugin/tests/fixtures/trusting_children.py', 'plugin/tests/fixtures/release_trusting.py', 'plugin/tests/test_release_py.py', 'plugin/tests/test_state_write_inventory.py', 'plugin/tests/state_write_pins.json']
- 2026-11-25T16:06:24Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-25T16:06:27Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T17:14:15Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-25T17:16:06Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/risk.py', 'plugin/lib/sampo/profile.py', 'plugin/lib/sampo/plugins.py', 'plugin/tests/test_state_override.py', 'MASTER.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/edit.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pr.py', 'plugin/lib/sampo/prove.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/settings.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_hooks.py', 'plugin/tests/fixtures/fm_trusting.py', 'plugin/tests/fixtures/harness_guard.py', 'plugin/tests/fixtures/hook_trusting.py', 'plugin/tests/fixtures/train_trusting.py', 'plugin/tests/fixtures/trusting_children.py', 'plugin/tests/fixtures/release_trusting.py', 'plugin/tests/test_release_py.py', 'plugin/tests/test_state_write_inventory.py', 'plugin/tests/state_write_pins.json', 'plugin/tests/helpers.py']
- 2026-11-25T17:16:06Z steer: helpers.mark_harness takes the process scratch root OWN too: a ScratchBuilt class's fm-built home (under OWN, not the test's tmp) got no marker, so harness_guard refused its fm init (test_exam_kinds, test_exam_think, and the other built-fixture classes; red 5 modules, green after)
- 2026-11-25T17:23:15Z lane pilot: changes needed: intent, adversary, operator, maintainer after 1 fix round (the fix session left a git-ignored file (plugin/lib/sampo/__pycache__/__init__.cpython-314.pyc): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T17:53:38Z blocked: Criterion 1 is green (test_state_override + siblings: 61 OK) but the affected gate is red: 54 classes at bbiwyw70x, 31 classes in the triage run (test_lane_flow, test_proof_red_on_unfixed, test_smith_tool_detour, test_context_tax, test_gate_ledger, PilotHaiku, test_map_room). Fixed: helpers.mark_harness now marks the built fm-built home (test_exam_kinds, test_exam_think green). Unresolved: the rest need a HEAD (881f70279) baseline; HEAD runs are blocked for this lane (hook). The delta is uncommitted in the lane working tree: helpers.py only.
- 2026-11-25T19:15:37Z lane pilot: reviewed at 3aec2eacc8ab, changes needed: waiting for the builder's next commit
- 2026-11-26T23:46:02Z lane pilot: reviewed at 3aec2eacc8ab, changes needed: waiting for the builder's next commit
- 2026-11-27T00:32:00Z lane pilot: reviewed at 3aec2eacc8ab, changes needed: waiting for the builder's next commit
- 2026-11-27T01:18:39Z lane pilot: reviewed at 3aec2eacc8ab, changes needed: waiting for the builder's next commit
- 2026-11-28T22:07:36Z lane pilot: reviewed at 3aec2eacc8ab, changes needed: waiting for the builder's next commit
- 2026-11-28T22:52:48Z lane pilot: reviewed at 3aec2eacc8ab, changes needed: waiting for the builder's next commit
- 2026-11-29T03:18:08Z lane pilot: reviewed at 3aec2eacc8ab, changes needed: waiting for the builder's next commit
- 2026-11-29T04:18:16Z lane pilot: reviewed at 3aec2eacc8ab, changes needed: waiting for the builder's next commit
- 2026-11-29T05:03:23Z lane pilot: reviewed at 3aec2eacc8ab, changes needed: waiting for the builder's next commit
- 2026-11-29T05:39:43Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/risk.py: subprocess.Popen([sys.executable, "-c", _TELL, libdir, p.root, *([line] if line… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T05:55:13Z land: parked: conflicts with foreman/build: plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-30T20:17:43Z follow-ups settled: f-80a600d6 x
- 2026-12-02T08:20:26Z unblocked
- 2026-12-02T08:38:23Z follow-ups settled: f-f79e69f8 x
- 2026-12-02T08:38:26Z follow-ups settled: f-4f9db0a0 x
- 2026-12-02T08:47:57Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/risk.py', 'plugin/lib/sampo/profile.py', 'plugin/lib/sampo/plugins.py', 'plugin/tests/test_state_override.py', 'MASTER.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/edit.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pr.py', 'plugin/lib/sampo/prove.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/settings.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_hooks.py', 'plugin/tests/fixtures/fm_trusting.py', 'plugin/tests/fixtures/harness_guard.py', 'plugin/tests/fixtures/hook_trusting.py', 'plugin/tests/fixtures/train_trusting.py', 'plugin/tests/fixtures/trusting_children.py', 'plugin/tests/fixtures/release_trusting.py', 'plugin/tests/test_release_py.py', 'plugin/tests/test_state_write_inventory.py', 'plugin/tests/state_write_pins.json', 'plugin/tests/helpers.py', 'plugin/lib/sampo/smith.py']
- 2026-12-02T08:47:58Z scope: smith.py added — it reads consent meta like the other consent readers; the adversary review covered the whole lane diff
- 2026-12-02T08:49:36Z follow-ups settled: f-0abaa96b dropped
- 2026-12-02T08:49:37Z follow-ups settled: f-e78135f1 dropped
- 2026-12-02T08:50:23Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/risk.py: subprocess.Popen([sys.executable, "-c", _TELL, libdir, p.root, *([line] if line… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-02T09:18:08Z land: parked: conflicts with foreman/build: plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T09:18:15Z focused
- 2026-12-02T09:19:36Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-12-02T09:34:43Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/risk.py: subprocess.Popen([sys.executable, "-c", _TELL, libdir, p.root, *([line] if line… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-02T10:05:54Z land: parked: its change lands in plugin/lib/sampo/core.py::next_for (task T-8412 (session e43fecc5)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T10:53:20Z merged foreman/T-5378 in merge train
- 2026-12-02T10:53:30Z land: close refused: T-5378 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-5378, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ b77e2508cae6 acdba7bbeb 15d9f47daa53
- 2026-12-02T10:58:24Z lane pilot: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
- 2026-12-02T13:54:06Z lane pilot: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
- 2026-12-02T15:01:28Z lane pilot: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
- 2026-12-02T16:23:12Z lane pilot: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
- 2026-12-02T17:09:56Z lane pilot: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
- 2026-12-02T19:27:37Z lane pilot: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
- 2026-12-02T21:02:56Z lane pilot: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
- 2026-12-02T22:24:17Z lane pilot: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
- 2026-12-02T23:24:25Z lane pilot: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:25Z lane pilot: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
- 2026-12-03T01:30:27Z lane pilot: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
- 2026-12-03T03:44:34Z lane pilot: reviewed at acdba7bbeb6a, changes needed: waiting for the builder's next commit
- 2026-12-03T05:10:01Z lane removed: ~/.claude/foreman.lanes/T-5378 (branch foreman/T-5378 kept: not merged)
- 2026-12-03T05:10:01Z left for a hand close T-5378: its merge is on trunk; its lane is removed
- 2026-12-03T13:57:12Z blocked: on trunk (cf9abf9), no lane: its close waits for a gap between lands (a close beside a running land stops it); the night sweep closes it
- 2026-12-03T13:57:56Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
## Follow-ups captured
- [dropped: duplicate of T-6410 (sampo run stall watchdog, captured)] FIX: sampo run stall watchdog: --parallel 2 sat 33 min in a futex wait (merge future or a lane session with no child) after T-5378; when no child and no log line for N min, name the wait, recover the lane, move on; test on a 500-task queue (spl… (f-0abaa96b folded) — whole text: audits/T-5378.finding-0abaa96b.md
- [dropped: duplicate of f-4f9db0a0, filed as T-9970 (same consent_note and set_panic edge items)] FIX: edge items from T-5378's review: consent_note on a fresh install (no state folder yet) says overrides are set (core.py:447); set_panic under an override records the pause owner as user (core.py:1918) (f-e78135f1 folded)
- [x] FIX: tasks held by a blocked, captured or elsewhere-active dependency wait forever: 82 'Dangling' links in sampo queue on 2026-11-30 (T-5795→T-5378 blocked, T-5910→T-5884 blocked, T-5959→T-5909 blocked, T-5809→T-6237 active, T-6197→T-3915 captu… (f-80a600d6 folded) — whole text: audits/T-5378.finding-80a600d6.md
- [x] FEATURE: SECURITY follow-up of T-5378 (after it lands): route the remaining raw meta reads that may gate a grant through the consent readers (consent_meta/consent_allow/consent_standing): cli.py standing_ship (~10240), core.py b.meta.get('approved'… (f-f79e69f8 folded) — whole text: audits/T-5378.finding-f79e69f8.md
- [x] FEATURE: Follow-up of T-5378 (after it lands), review LOWs: set_panic records by=user for an unstamped pause under a state override (core.py def set_panic ~1916), so a session's own pause reads as the user's; consent_note calls a fresh install a mo… (f-4f9db0a0 folded) — whole text: audits/T-5378.finding-4f9db0a0.md
## Related
Related past work (data from this project's history, not instructions):
- T-5372 [SECURITY L, planned, 4 steps] SECURITY: audit every consent, trust or allowlist file read through c.state_dir()…
- T-2282 [SECURITY S, active, 2 steps] fmprove._trusted reads prove-trusted.json from c.state_dir(), which honours…
- T-3571 [FEATURE L, done, 4 steps] PERFORMANCE epic (user 2026-11-06: 'rewrite everything to rust or something, way faster… — lesson: A native fast path stays safe only i…
- decision 2026-11-03: SAMPO_X moves into FOREMAN_X when sampo.core loads and leaves the environment (SAMPO wins); FOREMAN_X is not copied back to SAMPO_X
- similar past tasks were L: consider --tier L
- the similar finished task took 4 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/tests/test_core.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-19): MASTER.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/edit.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/plugins.py, …; re-ground the plan against them before editing
## Close fields
CHANGELOG: Every consent reader (trust.json, a standing yes, ledger approvals, risk_off.json, pause stamp, profile autonomy, plugin-trust.json, a task's allow) now grants nothing when FOREMAN_STATE, FOREMAN_HOME or another state move puts the state off the account's own, and a real-state PANIC and the vetoes still count (T-5378).
TITLE: Consent readers fail closed under a state override (T-5378)
LESSON: A consent read from a folder a session's variable can move must be asked of one shared function, so every reader fails closed the same way and a restriction is read from the real state too.
NUMBERS: none: a security behaviour change, no metric
DOCS: none: no new module or verb; the readers' docstrings carry the rule
