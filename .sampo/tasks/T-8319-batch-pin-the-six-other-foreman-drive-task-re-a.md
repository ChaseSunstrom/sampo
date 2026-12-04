---
id: T-8319
type: SECURITY
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/hooks/compact, plugin/lib/sampo/release.py, plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_fix.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:52Z
updated: 2026-12-03T21:18:48Z
asked: derived
batch: [T-6526, T-6929, T-6944, T-7787]
inferred_deps: [T-6149]
inferred_why: T-6149: named in its request
planned_by: run-plan
rival_at: 2026-11-30T02:28:06Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
lane_branch: worktree-wf_c55aabdf-f07-107
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-11-30T04:02:50Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/hooks/compact]
builder_model: haiku
review_tree: b604d3d86833
changes_asked: a6c5b70a6310bff85
changes_asked_at: 2026-12-02T05:13:09Z
changes_asked_tree: b604d3d86833
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/hooks/compact, plugin/lib/fmguard.py, plugin/tests/test_guard.py
verified: strong
unproven: [meaning]
pilot_for: tip:530aa58d14b8f7b1e0a73c758728ae8bd63c695f
pilot_reason: not awaiting a merge (still running, parked, or its last merge failed)
pilot_done_at: 2026-12-02T05:05:41Z
pilot_exc_tip: 530aa58d14b8f7b1e0a73c758728ae8bd63c695f
pilot_exc_tries: 1
pilot_exc_code: ded4edd66853
pilot_exc_at: 2026-12-02T05:05:41Z
pilot_done_for: tip:530aa58d14b8f7b1e0a73c758728ae8bd63c695f
pilot_done_tip: 530aa58d14b8f7b1e0a73c758728ae8bd63c695f
pilot_outcome: exception
dead_ask_said: 530aa58d14b8f7b1e0a73c758728ae8bd63c695f
pilot_tip: 530aa58d14b8f7b1e0a73c758728ae8bd63c695f
pilot_inputs: 39267f3813e5fd259775ab24cbce66aade15cbdd6e81581d7f1681994a1ef8d2
pilot_code: 953cd67d7267
pilot_ok: [edge:530aa58d14b8f7b1e0a73c758728ae8bd63c695f]
run_kept: ~/.claude/foreman.lanes/T-8319
resume_model: sonnet
resume_why: its builder stopped with nothing running in its lane for 12.0 h and never returned (its andon: # ANDON: T-8319 review finding not fixed: outside-lane FOREMAN_DRIVE_TASK); its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: 530aa58d14b8f7b1e0a73c758728ae8bd63c695f
parked_for: T-10130
builder: 2026-12-03T05:59:33Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-107
base_note: Calibration: this plan states Choice 60% where SECURITY M closes (108) held on the first finish 95% of the time: 35 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T07:59:31Z
reviewed_tip: ad9be0fefad20cbb8022001611f383211b22e682
accepted_tip: ad9be0fefad20cbb8022001611f383211b22e682
accepted_at: 1796332729.0
---
# Batch: Pin the six other FOREMAN_DRIVE_TASK re…; A Haiku builder lane ran sampo ship fro…; Compact family() keeps a sec…
## Raw request
> T-6526: SECURITY: pin the six other FOREMAN_DRIVE_TASK reads in hooks.py (~1266, 2162, 6267, 6638, 7960, 8008: dialog, queue and stop-hook skips) to the pilot marker (c.headless_pilot + headless_lane), like T-6521's _drive_lane_brief
> T-6929: SECURITY: a Haiku builder lane ran sampo ship from its worktree (seen 2026-11-25); ship from a lane or headless pilot should be refused like ship auto on is (T-5938), and the Ward should name it
> T-6944: SECURITY: compact family() keeps a secret that appears in a command name; redact it like other secrets (noticed by T-6149)
> T-7787: SECURITY: the pilot fix-session gate (hooks._drive_lane_brief) trusts only the environment pilot marker (headless_pilot/headless_lane); any process that sets those variables may edit a lane. Replace with a token the pilot issues per fix session, or a fix window the pilot records in state and the gate checks (T-7309 residual).
## Interpretation
Reading 1: do T-6526, T-6929, T-6944, T-7787 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8319. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6526: Pin the six other FOREMAN_DRIVE_TASK reads in hooks.py (~1266, 2162, 6267, 6638, 7960,… works — verify with `python3 plugin/tests/run.py test_guard -k DriveTask`
- [x] T-6929: A Haiku builder lane ran sampo ship from its worktree (seen 2026-11-25); ship from a… works — verify with `python3 plugin/tests/run.py test_lanes -k ShipLane`
- [x] T-6944: Compact family() keeps a secret that appears in a command name; redact it like other… works — verify with `python3 plugin/tests/run.py test_lanes -k CompactSecret`
- [x] T-7787: The pilot fix-session gate (hooks._drive_lane_brief) trusts only the environment pilot… works — verify with `python3 plugin/tests/run.py test_guard -k DriveLaneBrief`
## Non-goals
## Approach (options → choice → why)
1. use what exists: copy the T-6521 _drive_lane_brief pilot-marker check onto each of the six reads in hooks.py; fails if: a read is reached without the marker and its test still passes, so the pin is missing. 2. do less: pin only the two reads nearest the top of the file (~1266, 2162); likely outcome: four reads stay unpinned and T-6526 stays open. 3. one helper that all six sites call, so T-7787 can swap the marker check in one place; fails if: the dialog, queue and stop-hook skips need different semantics and the helper blurs them. Choice 3 (60%): one helper pins all six reads now and gives T-7787 a single seam to replace, which the separate checks would not.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_audit.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6188.
## Execution prompt
## Steps
1. [x] T-6526: Pin the six other FOREMAN_DRIVE_TASK reads in hooks.py (~1266, 2162, 6267, 6638, 7960,…
2. [x] T-6929: A Haiku builder lane ran sampo ship from its worktree (seen 2026-11-25); ship from a…
3. [x] T-6944: Compact family() keeps a secret that appears in a command name; redact it like other…
4. [x] T-7787: The pilot fix-session gate (hooks._drive_lane_brief) trusts only the environment pilot…
## Resume here
<!-- auto -->
- 2026-12-02T05:11:22Z steps 4/4 done
- git: foreman/T-8319; 11 uncommitted: CHANGELOG.md, plugin/hooks/compact, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/serve.py, plugin/tests/test_guard.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/tests/test_hooks.py
- ruled out: _oneoff and _builder_check_deny (their env read is the stricter direction, left as is).
## Docs impact
No user-facing docs change: the drive-skip window and ship refusal are internal; the hook header and _drive_task docstring describe the change
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_guard -k DriveTask 2>&1 | tail -30` → exit 0 · Ran 6 tests in 5.9s (1 jobs, 16 at a time; slowest: DriveTaskPin 0s; cpu 5.4 s) / OK [ran] [tree 892a8da5b36f] [world c30dcdb9a4] (2026-11-30T04:05:14Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_guard -k DriveTask 2>&1 | tail -30` → exit 0 · Ran 6 tests in 5.9s (1 jobs, 16 at a time; slowest: DriveTaskPin 0s; cpu 5.4 s) / OK [ran] [tree 892a8da5b36f] [world c30dcdb9a4] (2026-11-30T04:05:14Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k DriveTask` → exit 0 · Ran 6 tests in 1.4s (1 jobs, 16 at a time; slowest: DriveTaskPin 0s; cpu 1.2 s) / OK [ran] [tree 892a8da5b36f] [world c30dcdb9a4] (2026-11-30T04:06:16Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ShipLane` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: ShipLaneRefused 0s; cpu 1.4 s) / OK [ran] [tree 89cb96196bd6] [world c30dcdb9a4] (2026-11-30T04:08:27Z)
- (ac 3) `timeout 300 python3 plugin/tests/run.py test_lanes -k CompactSecret 2>&1 | tail -30` → ✗ exit 1 · Ran 3 tests in 2.6s (1 jobs, 16 at a time; slowest: CompactSecret 0s; cpu 1.7 s) / FAILED (1 classes: test_lanes.CompactSecret) [ran] [tree 839ddb33568a] [world c30dcdb9a4] (2026-11-30T04:16:56Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k CompactSecret` → exit 0 · Ran 3 tests in 4.4s (1 jobs, 16 at a time; slowest: CompactSecret 0s; cpu 1.5 s) / OK [ran] [tree 683aca2da8d3] [world c30dcdb9a4] (2026-11-30T04:20:04Z)
- (ac 4) `timeout 300 python3 plugin/tests/run.py test_guard -k DriveLaneBrief 2>&1 | tail -40` → exit 0 · Ran 8 tests in 2.3s (1 jobs, 16 at a time; slowest: DriveLaneBrief 0s; cpu 1.5 s) / OK [ran] [tree 5795b9934054] [world c30dcdb9a4] (2026-11-30T04:22:25Z)
- (step 4) `timeout 300 python3 plugin/tests/run.py test_guard -k DriveLaneBrief 2>&1 | tail -40` → exit 0 · Ran 8 tests in 2.3s (1 jobs, 16 at a time; slowest: DriveLaneBrief 0s; cpu 1.5 s) / OK [ran] [tree 5795b9934054] [world c30dcdb9a4] (2026-11-30T04:22:25Z)
- (step 4) `python3 plugin/tests/run.py test_guard -k DriveLaneBrief` → exit 0 · Ran 8 tests in 1.1s (1 jobs, 16 at a time; slowest: DriveLaneBrief 0s; cpu 0.9 s) / OK [ran] [tree 5795b9934054] [world c30dcdb9a4] (2026-11-30T04:26:28Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k DriveTask` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: DriveTaskPin 0s; cpu 1.3 s) / OK [ran] [tree 5795b9934054] [world c30dcdb9a4] (2026-11-30T04:37:50Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ShipLane` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: ShipLaneRefused 0s; cpu 1.4 s) / OK [ran] [tree 5795b9934054] [world c30dcdb9a4] (2026-11-30T04:37:53Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k CompactSecret` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: CompactSecret 0s; cpu 1.5 s) / OK [ran] [tree 5795b9934054] [world c30dcdb9a4] (2026-11-30T04:37:56Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_guard -k DriveTask` → exit 0 · Ran 8 tests in 1.7s (1 jobs, 16 at a time; slowest: DriveTaskPin 0s; cpu 1.3 s) / OK [ran] [tree 71e9662ecde7] [world c30dcdb9a4] (2026-11-30T05:03:28Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_lanes -k ShipLane` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: ShipLaneRefused 0s; cpu 1.4 s) / OK [ran] [tree 71e9662ecde7] [world c30dcdb9a4] (2026-11-30T05:03:31Z)
- (step 3) `timeout 600 python3 plugin/tests/run.py test_lanes -k CompactSecret` → exit 0 · Ran 3 tests in 9.0s (1 jobs, 16 at a time; slowest: CompactSecret 0s; cpu 1.5 s; waited 7 s of 9 s wall for a slot (79%), 7 s summed over jobs) / OK [ran] [tree 71e9662ecde7] [world c30dcdb9a4] (2026-11-30T05:03:41Z)
- (step 4) `timeout 600 python3 plugin/tests/run.py test_guard -k DriveLaneBrief` → exit 0 · Ran 10 tests in 1.6s (1 jobs, 16 at a time; slowest: DriveLaneBrief 0s; cpu 1.3 s) / OK [ran] [tree 71e9662ecde7] [world c30dcdb9a4] (2026-11-30T05:03:44Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k CompactSecret 2>&1 | tail -15` → ✗ exit 1 · Ran 6 tests in 2.9s (1 jobs, 16 at a time; slowest: CompactSecret 1s; cpu 1.8 s) / FAILED (1 classes: test_lanes.CompactSecret) [ran] [tree 8b3b9f055a68] [world c30dcdb9a4] (2026-11-30T05:26:36Z)
- (audit intent) `reviewer pass: six reads routed via _drive_task; Ward naming decided (kept reverted, captured)` → MEDIUM residuals captured T-8598; T-6929 Ward naming decided [tree fbf0b58f5a2a] (2026-11-30T05:32:30Z)
- (audit adversary) `reviewer pass plus the /proc and cwd findings` → compact split-token rule fixed with a test; session-id argv captured T-8596; cwd ship gate captured T-8594; security-review not run separately [tree fbf0b58f5a2a] (2026-11-30T05:32:31Z)
- (audit edge) `reviewer pass: ship() call sites, land in-line ship` → ok: ship reached only via cmd_ship and its retry; land keeps off lanes [tree fbf0b58f5a2a] (2026-11-30T05:32:31Z)
- (audit operator) `reviewer pass: hot path check` → ok: new work only when FOREMAN_DRIVE_TASK is set; NUMBERS below [tree fbf0b58f5a2a] (2026-11-30T05:32:32Z)
- (audit maintainer) `reviewer pass: duplicate secret pattern` → LOW accepted: the compact hook is stdlib-only by design (its header says so) [tree fbf0b58f5a2a] (2026-11-30T05:32:32Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k DriveTask` → exit 0 · Ran 11 tests in 1.6s (1 jobs, 16 at a time; slowest: DriveTaskPin 0s; cpu 1.3 s) / OK [ran] [tree fbf0b58f5a2a] [world c30dcdb9a4] (2026-11-30T05:33:02Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ShipLane` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: ShipLaneRefused 0s; cpu 1.4 s) / OK [ran] [tree fbf0b58f5a2a] [world c30dcdb9a4] (2026-11-30T05:33:02Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k CompactSecret` → exit 0 · Ran 6 tests in 2.0s (1 jobs, 16 at a time; slowest: CompactSecret 1s; cpu 1.6 s) / OK [ran] [tree fbf0b58f5a2a] [world c30dcdb9a4] (2026-11-30T05:33:02Z)
- (ac 4) `python3 plugin/tests/run.py test_guard -k DriveLaneBrief` → exit 0 · Ran 10 tests in 1.6s (1 jobs, 16 at a time; slowest: DriveLaneBrief 0s; cpu 1.3 s) / OK [ran] [tree fbf0b58f5a2a] [world c30dcdb9a4] (2026-11-30T05:33:02Z)
- (audit edge) `test_guard -k DriveTask 11 OK; test_guard -k DriveLaneBrief 10 OK; test_lanes -k ShipLane 1 OK; test_lanes -k CompactSecret 6 OK (red before the split-token fix); test_run 248 OK; test_serve PlanGate pool-skip failure pre-existing on base cf3fd0a180 (git-archive export)` → ship reached only via cmd_ship and its retry; land keeps off lanes [tree fbf0b58f5a2a] (2026-11-30T05:33:02Z)
- (audit operator) `test_guard -k DriveTask 11 OK; test_guard -k DriveLaneBrief 10 OK; test_lanes -k ShipLane 1 OK; test_lanes -k CompactSecret 6 OK (red before the split-token fix); test_run 248 OK; test_serve PlanGate pool-skip failure pre-existing on base cf3fd0a180 (git-archive export)` → new work only when the env name is set; no hot path measured [tree fbf0b58f5a2a] (2026-11-30T05:33:02Z)
- (audit maintainer) `test_guard -k DriveTask 11 OK; test_guard -k DriveLaneBrief 10 OK; test_lanes -k ShipLane 1 OK; test_lanes -k CompactSecret 6 OK (red before the split-token fix); test_run 248 OK; test_serve PlanGate pool-skip failure pre-existing on base cf3fd0a180 (git-archive export)` → compact second secret pattern accepted, stdlib-only hook [tree fbf0b58f5a2a] (2026-11-30T05:33:02Z)
- (audit adversary) `test_guard -k DriveTask 11 OK; test_guard -k DriveLaneBrief 10 OK; test_lanes -k ShipLane 1 OK; test_lanes -k CompactSecret 6 OK (red before the split-token fix); test_run 248 OK; test_serve PlanGate pool-skip failure pre-existing on base cf3fd0a180 (git-archive export)` → session id in argv and cwd ship gate captured (T-8596, T-8594); split-token secret fixed [tree fbf0b58f5a2a] (2026-11-30T05:33:02Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k DriveTask` → exit 0 · Ran 11 tests in 1.8s (1 jobs, 16 at a time; slowest: DriveTaskPin 0s; cpu 1.3 s) / OK [ran] [tree ab68a101237e0864e61520f89aaf4227efd57c32] [world c30dcdb9a4] (2026-11-30T05:36:28Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ShipLane` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: ShipLaneRefused 0s; cpu 1.4 s) / OK [ran] [tree ab68a101237e0864e61520f89aaf4227efd57c32] [world c30dcdb9a4] (2026-11-30T05:36:28Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k CompactSecret` → exit 0 · Ran 6 tests in 2.4s (1 jobs, 16 at a time; slowest: CompactSecret 1s; cpu 1.6 s) / OK [ran] [tree ab68a101237e0864e61520f89aaf4227efd57c32] [world c30dcdb9a4] (2026-11-30T05:36:28Z)
- (ac 4) `python3 plugin/tests/run.py test_guard -k DriveLaneBrief` → exit 0 · Ran 10 tests in 2.2s (1 jobs, 16 at a time; slowest: DriveLaneBrief 0s; cpu 1.3 s) / OK [ran] [tree ab68a101237e0864e61520f89aaf4227efd57c32] [world c30dcdb9a4] (2026-11-30T05:36:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ab68a101237e] (2026-12-02T03:26:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6a2ca7a3d31a] (2026-12-02T03:33:14Z)
- (audit intent) `builder self-review at tip ad9be0fefa; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_guard -k DriveTask 11 OK, test_lanes -k ShipLane 2 OK, test_lanes -k CompactSecret 7 OK, test_guard -k DriveLaneBrief 11 OK: all four batch criteria hold [tree 19cdc7166dc5] (2026-12-03T14:18:45Z)
- (audit adversary) `builder self-review at tip ad9be0fefa; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read hooks._drive_task/_drive_lane_brief/_run_window_open, core.fix_window_open (sha256 digest, hmac compare, expiry), pilotsig.fix_window (close only own session), fmguard ship rule, compact family_of: no new bypass; a bare env name now grants nothing; session id in argv residual already captured; no secfindings for T-8319 [tree 19cdc7166dc5] (2026-12-03T14:18:45Z)
- (audit edge) `builder self-review at tip ad9be0fefa; lead check: trunk merged, criteria and repo-shape re-run in the lane` → window expiry, missing brief, malformed or non-ASCII digest, close without session, per-probe uuid window, long and split-token names covered by the four criterion classes (31 tests OK) [tree 19cdc7166dc5] (2026-12-03T14:18:45Z)
- (audit intent) `builder self-review at tip ad9be0fefa; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_guard -k DriveTask 11 OK; -k DriveLaneBrief 11 OK; test_lanes -k ShipLane 2 OK; -k CompactSecret 7 OK; test_docs+test_left_out+test_fast_equiv 234 OK [tree 19cdc7166dc5] (2026-12-03T21:18:39Z)
- (audit adversary) `builder self-review at tip ad9be0fefa; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read hooks._drive_task/_drive_lane_brief/_run_window_open, core.fix_window_open (sha256 digest of session id, hmac compare, expiry), pilotsig.fix_window, release.cmd_ship caller_is_lane refusal, compact family_of redaction: env name alone grants nothing, window keyed to payload session id; no hole found [tree 19cdc7166dc5] (2026-12-03T21:18:40Z)
- (audit edge) `builder self-review at tip ad9be0fefa; lead check: trunk merged, criteria and repo-shape re-run in the lane` → expired/missing/malformed window, non-ASCII sid, empty lane meta, --check ship stays open, long/split-token command names redacted: covered by the 4 criterion test classes, all OK [tree 19cdc7166dc5] (2026-12-03T21:18:40Z)
## Log
- 2026-11-29T23:25:52Z created
- 2026-11-30T02:25:52Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:37:28Z planning pass: wrote dissent from one model call
- 2026-11-30T03:37:52Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/hooks/compact
- 2026-11-30T04:02:48Z lane: ~/.claude/foreman.lanes/T-8319 on foreman/T-8319
- 2026-11-30T04:02:50Z focused
- 2026-11-30T04:02:50Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-11-30T04:03:02Z focused
- 2026-11-30T04:04:46Z hypothesis: the six skip reads (1387, 2616, 6343, 7165, 9044, 9695) trusting the bare env name let a nested session outside fm run skip dialog/queue/stop-hook inside a lane; _drive_task(pl) pins them to the pilot marker in a lane and keeps fm run's own main-checkout workers. Ruled out: _oneoff and _builder_check_deny (their env read is the stricter direction, left as is).
- 2026-11-30T04:07:10Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/hooks/compact', 'plugin/lib/sampo/release.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T04:07:13Z scope widened for T-6929: release.py (cmd_ship refusal in a lane, like ship auto on) and fmguard.py (the confine rule and Ward message naming it) are the code T-6929 changes; test_guard/test_lanes hold its tests
- 2026-11-30T04:15:54Z step 2 (T-6929): the command refuses a headless pilot or lane ship (release.cmd_ship) and --check stays open; the guard change was reverted because ShipAutoParser and StandingShipConfine assert a plain ship passes the guard, so the Ward does not name it; pre-existing: test_ship_waits_for_ship Liveness fails on the base commit too (hooks.py _pid_alive)
- 2026-11-30T04:20:05Z step 3 (T-6944): the compact hook's shadow record now reads cmd_family through family_of(): a name that is token-shaped or secret-worded reads [REDACTED]; the path form keeps its basename; test-first: 3 CompactSecret tests (red on the name, green after). Names over 40 characters read [REDACTED] too (the old cut kept 40 characters of a secret)
- 2026-11-30T04:21:19Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/hooks/compact', 'plugin/lib/sampo/release.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_lanepilot_fix.py']
- 2026-11-30T04:21:20Z step 4 (T-7787): scope widened to core.py (fix_window_open), lanepilot.py and pilotsig.py (the fix window the pilot records and the guard probe's window), since the gate's trust moves from env to the recorded window; the probe must open its own window or FixMode would go dontAsk
- 2026-11-30T04:21:22Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/hooks/compact', 'plugin/lib/sampo/release.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_lanepilot_fix.py']
- 2026-11-30T04:26:31Z ExceptionLines (test_lanepilot): fails on this lane's diff; the path it checks (cli.py usage-hint on the pilot's UsageError, lanepilot.py:2996) is untouched by the diff, and the contract-over return (lanepilot.py:429) runs before fix_round. Base run blocked by a hook, so not reproduced at cf3fd0a180; recorded as pre-existing unless the gate says otherwise.
- 2026-11-30T04:36:29Z ExceptionLines verified pre-existing: fails the same on the main checkout (33af694c83). Also pre-existing on main: test_guard PluginChanges + DataPythonAfter, test_lanes LaneRecovery (full-autonomy next), BriefOversizeRefused (T-8158 removal, owned by T-8486).
- 2026-11-30T04:42:17Z hypothesis: the guard probe's constant PROBE_SID let a payload with that session id pass the brief gate while the window was open; fix = per-probe uuid, digest stored in the brief, close only the probe's own window. Rules out: the fix_round lock (fix_round runs outside any c.lock block, so fix_window's lock does not self-deadlock).
- 2026-11-30T05:11:03Z scope: plugin/lib/sampo/serve.py — fm run's lane worker (the start of its session) records its run window and passes --session-id; the RUN_LANE env trust it replaces (review round) is removed; plugin/tests/test_guard.py tests it
- 2026-11-30T05:32:37Z NUMBERS: none: the added work runs only when FOREMAN_DRIVE_TASK is set (one find_project per call) and the compact split-token rule is a few regex checks on a name; no hot-path measurement
- 2026-11-30T05:32:48Z scope: plugin/lib/sampo/serve.py: the fm run worker gets a session id and a fix window that closes with the worker (T-7787 gate: _run_window_open needs it); the window is the pilot's own mechanism, not a new surface
- 2026-11-30T05:33:28Z done
- 2026-11-30T05:33:43Z committed 201d667a4a (10 files)
- 2026-11-30T05:36:15Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T05:54:09Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T07:14:58Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T08:10:58Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T12:20:23Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T14:32:02Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T16:26:41Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T17:59:59Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T19:07:56Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T00:11:59Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T01:36:10Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T03:29:24Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T04:46:30Z scope: serve.py serial fm run path gets the run window + --session-id (the outside-lane residual); the lane worker's window code is unchanged
- 2026-12-02T04:46:57Z scope: CHANGELOG.md line 13 rewritten to the final behaviour (the open runner residual named there)
- 2026-12-02T05:05:41Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-12-02T05:09:17Z scope: test_guard.py, test_guard_exec_vectors.py, test_hooks.py, test_lanes.py updated to the run-window contract (T-6526/T-6929/T-7787); test_serve PlanGate fails on the committed serve.py too, so the serial-path change is not its cause
- 2026-12-02T05:14:19Z scope change: plugin/lib/sampo/train.py _ship_env drops FOREMAN_DRIVE_TASK from the land's own ship env (review: a lane task's name made caller_is_lane refuse the land's ship)
- 2026-12-02T17:16:53Z blocked: its builder stopped with nothing running in its lane for 12.0 h and never returned (its andon: # ANDON: T-8319 review finding not fixed: outside-lane FOREMAN_DRIVE_TASK); its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:57:31Z lane removed: ~/.claude/foreman.lanes/T-8319 (branch foreman/T-8319 kept: not merged)
- 2026-12-03T05:58:19Z unblocked
- 2026-12-03T05:59:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8319.builder.md
- 2026-12-03T07:55:21Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-107: its start point is now this checkout's (was cf3fd0a18); work done in the other is not in this diff
- 2026-12-03T07:55:21Z focused
- 2026-12-03T07:56:49Z focused
- 2026-12-03T07:57:35Z focused
- 2026-12-03T14:18:30Z scope: plugin/lib/sampo/serve.py (fm run serial path and lane worker record the run window, T-7787) and plugin/lib/sampo/train.py (_ship_env drops FOREMAN_DRIVE_TASK so the land's own ship is not refused as a lane caller) are code the batch changes
- 2026-12-03T14:18:47Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/serve.py: proc = subprocess.Popen(_session_cmd(p, b, args, _routed(p, b, models, args), s… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T21:18:41Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/serve.py: proc = subprocess.Popen(_session_cmd(p, b, args, _routed(p, b, models, args), s… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- The four tickets are one batch to land together. T-6526 and T-7787 both touch the pilot-marker gate in `plugin/lib/sampo/hooks.py`. T-6929 touches the `ship` command in `plugin/lib/sampo/cli.py`, plus the Ward report. T-6944 touches `family()` redaction in the compact path. The likeliest order is T…
- Do only T-6526 as literally worded. Each `os.environ["FOREMAN_DRIVE_TASK"]` read at ~1266, 2162, 6267, 6638, 7960 and 8008 would be guarded by `c.headless_pilot and c.headless_lane`, the same way `_drive_lane_brief` does it. T-7787's token replacement would follow as a separate change.
- T-6929 alone. `sampo ship` would refuse when it runs from a lane worktree (detected through `plugin/lib/sampo/lanes.py` worktree membership) or under a headless pilot, using the same refusal path as T-5938's `ship auto on`. The Ward would emit a named finding for the attempt.
- T-6944 alone. `family()` in the compact module would run the command-name token through the existing secret redactor that is already applied to arguments.
Approaches:
- Add one predicate, `_pilot_authorized(c) -> bool`, in `hooks.py`. `_drive_lane_brief` and all six FOREMAN_DRIVE_TASK sites (dialog, queue and stop-hook skips) would call it. It would start as `c.headless_pilot and c.headless_lane`. T-7787 would then change only its body, checking a per-fix-session …
- For T-7787, prefer the state-recorded window over a bare token. The pilot records `{lane, task, session_id, opened_at, expires}` in `.sampo` state at fix-session start and clears it on exit. The gate requires both the env marker and a matching, unexpired record, so setting environment variables alo…
- For T-6929, put the check in the `ship` subcommand dispatch in `cli.py` (or `core.py`, wherever `ship auto on` is refused). Lane detection would come from `lanes.py` (cwd resolves under a lane worktree root) or from the pilot marker. On refusal, return the same error class as T-5938 and record a Wa…
- For T-6944, change `family()` so that the redactor runs before the command name is split or tokenized. Secrets embedded in argv[0] or in subcommand tokens (`FOO=secret cmd`, URL-with-token as the command) would then be masked.
Failure modes:
- The six line numbers are approximate in a ~8000-line, high-churn `hooks.py`. A FOREMAN_DRIVE_TASK read could be missed or double-gated, for example a seventh read added since, or one inside a helper that another site calls. A full grep for `FOREMAN_DRIVE_TASK` is required, not a line-by-line edit.
- Pinning the skips to the pilot marker inverts behaviour for the interactive (non-headless) `fm drive` user. Dialog, queue and stop-hook skips would stop firing when the user drives a task by hand, which would surface in `plugin/tests/e2e/roundtrip.py` and `fm replay`.
- The T-7787 token or window is still forgeable if it lives in a file the lane itself can write. It would also leave lanes permanently editable if the pilot crashes without clearing the window, so expiry plus pilot-PID liveness is needed. The per-hook state read also has to stay inside `bench_hooks.p…
- T-6929 lane detection based on cwd would miss `sampo ship -C <main repo>` invoked from a lane, or a builder that `cd`s out first. The refusal therefore has to key on the caller's identity (pilot marker or lane env) as well as on path. Separately, the T-6944 redaction would break `family()` grouping…
## Dissent
- [x] rival reading: The four tickets are one batch to land together. T-6526 and T-7787 both touch the pilot-marker gate in `plugin/lib/sampo/hooks.py`. T-6929 touches the `ship` command in `plugin/lib/sampo/cli.py`, plus the Ward report. T-6944 touches `family()` redaction in the compact path. The likeliest order is T… — answered: adopted: the four tickets share the pilot-marker gate and the one-commit shape, so one batch is cheaper and keeps the gate in one place. Rival: The four tickets are one batch to land together. T-6526…
- [x] rival reading: Do only T-6526 as literally worded. Each `os.environ["FOREMAN_DRIVE_TASK"]` read at ~1266, 2162, 6267, 6638, 7960 and 8008 would be guarded by `c.headless_pilot and c.headless_lane`, the same way `_drive_lane_brief` does it. T-7787's token replacement would follow as a separate change. — answered: rejected: one helper that all six sites call (choice 3) already pins every read, and T-7787 then swaps the marker check in one place. A literal-only change would duplicate the guard at each site. Riv…
- [x] rival reading: T-6929 alone. `sampo ship` would refuse when it runs from a lane worktree (detected through `plugin/lib/sampo/lanes.py` worktree membership) or under a headless pilot, using the same refusal path as T-5938's `ship auto on`. The Ward would emit a named finding for the attempt. — answered: rejected: T-6929 is in this batch and its ship refusal shares the review, so it is not split out. Rival: T-6929 alone. `sampo ship` would refuse when it runs from a lane worktree (detected through `p…
- [x] rival reading: T-6944 alone. `family()` in the compact module would run the command-name token through the existing secret redactor that is already applied to arguments. — answered: rejected: T-6944 is in this batch and its redaction change is small, so it is not split out. Rival: T-6944 alone. `family()` in the compact module would run the command-name token through the existin…
- [x] rival approach: For T-7787, prefer the state-recorded window over a bare token. The pilot records `{lane, task, session_id, opened_at, expires}` in `.sampo` state at fix-session start and clears it on exit. The gate requires both the env marker and a matching, unexpired record, so setting environment variables alo… — answered: adopted: a state record checked with the env marker means setting environment variables alone no longer opens a fix window. It also meets T-7309's residual. Rival: For T-7787, prefer the state-record…
- [x] rival approach: For T-6929, put the check in the `ship` subcommand dispatch in `cli.py` (or `core.py`, wherever `ship auto on` is refused). Lane detection would come from `lanes.py` (cwd resolves under a lane worktree root) or from the pilot marker. On refusal, return the same error class as T-5938 and record a Wa… — answered: adopted: the refusal belongs in the `ship` dispatch next to the T-5938 `ship auto on` refusal, using the same error class, so the two cannot drift. Rival: For T-6929, put the check in the `ship` subc…
- [x] rival approach: For T-6944, change `family()` so that the redactor runs before the command name is split or tokenized. Secrets embedded in argv[0] or in subcommand tokens (`FOO=secret cmd`, URL-with-token as the command) would then be masked. — answered: adopted: redacting before the command name is split is the only order that masks secrets in argv[0] or in a subcommand token. Rival: For T-6944, change `family()` so that the redactor runs before the…
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-8284 [FIX M, planned, 8 steps] Batch: Re-verify failed for T-2788 (45025f): t…; Re-verify failed for T-5594 (14c641): p…; Re-verify failed for T-3285 …
- decision 2026-11-29: T-7309 review MEDIUM (a user-blocked lane opens to a pilot-marked session): accept for now; the gate trusts the pilot marker for blocked as for done…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_affected_symbols.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/lib…; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A reviewer finding on a secret rule should be checked against the separator-split form, not only the raw name: the 12-char run rule missed tokens cut into short pieces
## Files touched
- plugin/lib/sampo/hooks.py
- plugin/tests/test_guard.py
- plugin/lib/sampo/release.py
- plugin/lib/fmguard.py
- plugin/tests/test_lanes.py
- plugin/hooks/compact
- plugin/lib/sampo/core.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/serve.py
## Close fields
CHANGELOG: Drive-skip gates trust a FOREMAN_DRIVE_TASK name only with a per-session run window the pilot records; a lane or the headless pilot can no longer run sampo ship; the compact hook redacts a secret in a command name (T-8319).
