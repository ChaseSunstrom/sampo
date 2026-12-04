---
id: T-7912
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/claims.py, plugin/lib/sampo/session.py, plugin/lib/sampo/lanes.py, plugin/tests/test_focus_lock.py, plugin/tests/test_session.py, plugin/tests/test_claims.py, plugin/lib/sampo/bus.py, plugin/tests/test_leases.py, plugin/lib/sampo/cli.py]
depends_on: []
source: discovered
created: 2026-11-29T07:51:24Z
updated: 2026-11-30T03:59:53Z
asked: derived
planned_by: run-plan
rival_at: 2026-11-29T14:47:41Z
rival_split: true
plan_verify: [python3 -I -m pytest plugin/tests/test_claims.py plugin/tests/test_focus_lock.py -q, python3 -I -m pytest plugin/tests/test_session.py -q, python3 -I -m pytest plugin/tests/test_session_files.py -q]
lane_branch: foreman/T-7912
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T23:04:07Z
plan0_scope: [plugin/lib/sampo/claims.py, plugin/lib/sampo/session.py, plugin/lib/sampo/lanes.py, plugin/tests/test_focus_lock.py, plugin/tests/test_session.py, plugin/tests/test_claims.py]
builder_model: haiku
review_tree: b9a0d71118ce
changes_asked: a84bfb6e028fcbba3
changes_asked_at: 2026-11-29T23:17:27Z
changes_asked_tree: c73cb7e85a2b
ptier: normal
ptier_why: claimed M; 5 files; 96 changed lines; no linked test for plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py
verified: strong
builder_returned: 2026-11-30T00:06:14Z
returned_tip: 068d1583d24f3487c2ec11d5f5c86316efa2ab3c
deferred_to: T-8477
deferred_tree: b9a0d71118ce
reviewed_tip: 3957aaafd6a9d48a455bf97fbb74b5909e1210d2
accepted_tip: 3957aaafd6a9d48a455bf97fbb74b5909e1210d2
accepted_at: 1795997657.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: refused 2026-11-30T03:29:51Z
lane_stop_tip: 3957aaafd6a9d48a455bf97fbb74b5909e1210d2
---
# Lead's whole-file leases outlive its focus and block runner workers; a session's own lease drop needs --force
## Raw request
> Lead's whole-file leases outlive its focus and block runner workers; a session's own lease drop needs --force
## Interpretation
Reading 1: a task's whole-file leases are released automatically when its focus moves or its work passes to a lane, and a session dropping its own leases does not need --force. Reading 2: only the explicit lease-drop command changes, and focus or handoff just warns about leftover leases. Reading 1 holds, because the brief says the drop happens on refocus and lane handoff, and the criterion requires that a session's own drop works without --force.
## Assumptions (confidence)
## Acceptance criteria
- [x] a task's leases drop when its focus moves or its work passes to a lane, and a session's own drop releases its leases without --force — verify with `python3 plugin/tests/run.py test_leases`
## Non-goals
## Approach (options → choice → why)
1. Drop leases inside the focus command only: fails if the same file is leased by another session, since the drop would release a lease it does not own, and it misses lane handoff. 2. Drop leases inside the lane handoff path only: likely outcome is that refocus still leaks leases, so the criterion's first clause fails. 3. Use what exists: call the existing lease-drop routine that 'fm lease drop' already runs, from both refocus and lane handoff, passing the current session id and matching leases on the id the lease records; fails if that routine currently demands --force for a session's own leases, in which case the force check must be relaxed only when the owner id matches. 4. Do less: fix refocus and leave lane handoff for a later task; likely outcome is that the criterion fails because it requires both paths. Choice 3 (72%): it reuses the code that already defines lease release, covers both paths the brief names, and ownership matching by session id keeps other sessions' leases safe; the remaining uncertainty is whether the --force check lives in that routine or in the CLI wrapper.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6332.
## Execution prompt
## Steps
1. [x] Reproduce: focus a task that takes whole-file leases, refocus, check fm lease list
2. [x] Drop leases on refocus and on lane handoff; match the dropping session by the same id the lease records
## Resume here
<!-- auto -->
- 2026-11-29T23:11:05Z step 1/2: Reproduce: focus a task that takes whole-file leases, refocus, check fm lease list
- git: foreman/T-7912; 5 uncommitted: plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_claims.py, plugin/tests/test_leases.py
- touched since last checkpoint: plugin/tests/test_leases.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_claims.py
## Docs impact
none: the rule is stated in the release_own docstring and the cmd_focus and lanes.py comments
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_leases 2>&1 | tail -60` → ✗ exit 1 · Ran 4 tests in 35.4s (2 jobs, 16 at a time; slowest: LeaseDropsWithFocus 2s, Recover 0s; cpu 32.0 s) / FAILED (1 classes: test_leases.LeaseDropsWithFocus) [ran] [tree 4467693ff544] [world c30dcdb9a4] (2026-11-29T23:07:04Z)
- (step 1) `python3 plugin/tests/run.py test_leases` → ✗ exit 1 · Ran 4 tests in 30.6s (2 jobs, 16 at a time; slowest: LeaseDropsWithFocus 2s, Recover 0s; cpu 28.3 s) / FAILED (1 classes: test_leases.LeaseDropsWithFocus) [ran] [tree 4467693ff544] [world c30dcdb9a4] (2026-11-29T23:07:37Z)
- (step 2) `python3 plugin/tests/run.py test_leases test_claims test_focus_lock test_session test_session_files test_claims_remote test_bus` → exit 0 · Ran 38 tests in 35.5s (28 jobs, 16 at a time; slowest: Approvals 4s, RefusedStartBlocks 2s, Stop 2s; cpu 46.3 s; waited 5 s of 36 s wall for a slot (15%), 46 s summed over jobs); 227 more green in the cache / OK [ran] [tree c73cb7e85a2b] [world c30dcdb9a4] (2026-11-29T23:14:48Z)
- (audit intent) `fm-reviewer pass: acceptance and implicit decisions read from the code` → changes needed: blocked or deferred tasks keep their leases (design, T-8262); lane start catches only lock/IO errors (T-8261) [tree c73cb7e85a2b] (2026-11-29T23:18:13Z)
- (audit adversary) `fm-reviewer pass: release_own drops only the caller's own session's leases in its project` → ok: no destructive sink reachable from the CLI [tree c73cb7e85a2b] (2026-11-29T23:18:14Z)
- (audit edge) `fm-reviewer pass: failure paths of the focus and lane release` → LOW: lane start aborts on a non-lock error from release_own (T-8261); LOW: a bus-lock timeout leaves leases with only a warning (noted, no retry) [tree c73cb7e85a2b] (2026-11-29T23:18:15Z)
- (step 2) `python3 plugin/tests/run.py test_leases` → ✗ exit 1 · Ran 4 tests in 40.5s (2 jobs, 16 at a time; slowest: LeaseDropsWithFocus 2s, Recover 0s; cpu 35.2 s) / FAILED (1 classes: test_leases.LeaseDropsWithFocus) (start tree + this task's tests) [ran] [tree c73cb7e85a2b] [world c30dcdb9a4] (2026-11-29T23:19:31Z)
- (step 2) `python3 plugin/tests/run.py test_leases` → exit 0 · Ran 1 tests in 29.8s (1 jobs, 16 at a time; slowest: Recover 0s; cpu 27.2 s); 3 more green in the cache / OK [ran] [tree c73cb7e85a2b] [world c30dcdb9a4] (2026-11-29T23:19:31Z)
- (ac 1) `python3 plugin/tests/run.py test_leases` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T23:19:31Z [ran] [tree c73cb7e85a2b] [world c30dcdb9a4] (2026-11-29T23:19:54Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) read the diff; test_leases red before the fix, green after; 167-test run of the lease, claim, focus, session and bus classes OK` → changes needed; a blocked or deferred task keeps its leases by design (T-8262) [tree c73cb7e85a2b] (2026-11-29T23:19:54Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) read the diff; test_leases red before the fix, green after; 167-test run of the lease, claim, focus, session and bus classes OK` → ok; release_own drops only the caller's own session's leases in its project [tree c73cb7e85a2b] (2026-11-29T23:19:54Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) read the diff; test_leases red before the fix, green after; 167-test run of the lease, claim, focus, session and bus classes OK` → LOW lane start aborts on a non-lock error from release_own (T-8261); LOW lock timeout is a warning only (noted) [tree c73cb7e85a2b] (2026-11-29T23:19:54Z)
- (ac 1) `python3 plugin/tests/run.py test_leases` → exit 0 · Ran 4 tests in 40.8s (2 jobs, 16 at a time; slowest: LeaseDropsWithFocus 2s, Recover 0s; cpu 36.0 s) / OK [ran] [tree 66a0a45a7786877a11b55ca4aa41100e8c5fca5e] [world c30dcdb9a4] (2026-11-30T00:06:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 66a0a45a7786] (2026-11-30T00:10:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b9a0d71118ce] (2026-11-30T00:14:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b9a0d71118ce] (2026-11-30T00:14:15Z)
- (audit intent) `fm audit run (findings deferred to T-8477)` → ok [tree b9a0d71118ce] (2026-11-30T00:14:15Z)
## Log
- 2026-11-29T07:51:24Z created
- 2026-11-29T07:51:58Z set priority=urgent
- 2026-11-29T14:46:34Z planning pass: wrote interpretation, approach from one model call
- 2026-11-29T15:17:01Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T16:37:15Z planning pass: wrote dissent from one model call
- 2026-11-29T16:37:20Z planning pass: scope plugin/lib/sampo/claims.py, plugin/lib/sampo/session.py, plugin/lib/sampo/lanes.py, plugin/tests/test_focus_lock.py, plugin/tests/test_session.py, plugin/tests/test_claims.py
- 2026-11-29T23:04:05Z lane: ~/.claude/foreman.lanes/T-7912 on foreman/T-7912
- 2026-11-29T23:04:07Z focused
- 2026-11-29T23:04:07Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T23:04:19Z focused
- 2026-11-29T23:08:01Z set scope=['plugin/lib/sampo/claims.py', 'plugin/lib/sampo/session.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_focus_lock.py', 'plugin/tests/test_session.py', 'plugin/tests/test_claims.py', 'plugin/lib/sampo/bus.py', 'plugin/tests/test_leases.py']
- 2026-11-29T23:08:03Z scope widened: bus.py holds the lease rules (take, drop, release); the focus and lane-start calls are in cli.py and lanes.py. test_leases.py is the criterion's test (python3 plugin/tests/run.py test_leases).
- 2026-11-29T23:08:06Z set scope=['plugin/lib/sampo/claims.py', 'plugin/lib/sampo/session.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_focus_lock.py', 'plugin/tests/test_session.py', 'plugin/tests/test_claims.py', 'plugin/lib/sampo/bus.py', 'plugin/tests/test_leases.py', 'plugin/lib/sampo/cli.py']
- 2026-11-29T23:08:07Z scope widened: cli.py cmd_focus is where a focus moves (it pauses the task it leaves); the release goes there.
- 2026-11-29T23:18:13Z NUMBERS: none: a focus move that leaves a task adds one bus lock and one leases.json read; a lane start adds the same; no hot loop touched
- 2026-11-29T23:19:46Z follow-ups settled: f-933b5def dropped
- 2026-11-29T23:19:46Z follow-ups settled: f-615abbe1 dropped
- 2026-11-29T23:20:15Z done
- 2026-11-29T23:20:24Z committed ac6f397167 (6 files)
- 2026-11-30T00:06:14Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:51Z land: parked: its change lands in plugin/lib/sampo/bus.py::* (task T-6827 (session 654ce701)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T03:59:53Z lane removed: ~/.claude/foreman.lanes/T-7912 (branch foreman/T-7912 kept: not merged)
## Follow-ups captured
- [dropped: filed as T-8261] FIX: lane start catches every error from release_own, not only lock and OSError (lanes.py:1084; review of T-7912) (f-933b5def folded)
- [dropped: filed as T-8262] FIX: a blocked or deferred task keeps its whole-file lease after its own drop; decide whether T-2870's keep-open rule should release it too (review of T-7912) (f-615abbe1 folded)
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- In `plugin/lib/sampo/lanes.py`, “outlive its focus” means a lead-created whole-file lease is not released when the lead’s focus/session ends, so runner workers remain blocked.
- In `plugin/lib/sampo/lanes.py`, “whole-file leases” means the focus lease is too broad: it should be scoped to the lead’s active focus region, but currently locks the whole file and blocks runner workers.
- In `plugin/lib/fmcli.py`, “own lease drop needs --force” means the `drop` command’s ownership check rejects a current session’s own lease unless `--force` is passed.
- In `plugin/lib/sampo/hooks.py`, the focus/session lifecycle is the missing trigger: focus change should invalidate the lead lease, but the hook path does not reach lease release.
Approaches:
- In `plugin/lib/sampo/lanes.py`, bind lead whole-file leases to focus lifetime: when a lead session’s focus ends, release leases with `owner == session_id` and `scope == whole_file`, then wake blocked runner workers.
- In `plugin/lib/fmcli.py`, make `drop` compare the lease’s owner session token from `plugin/lib/sampo/core.py` against the invoking session; allow drop without `--force` on match and keep `--force` only for mismatched owners.
- In `plugin/lib/sampo/lanes.py`, narrow lead focus leases from whole-file to the active focus span, such as line/function/range, so runner workers can take disjoint portions of the same file.
- In `plugin/lib/sampo/hooks.py` and `plugin/lib/sampo/lanes.py`, add a focus-release event that lets runner workers re-evaluate pending leases instead of waiting indefinitely on a stale whole-file lease.
Failure modes:
- If `plugin/lib/sampo/lanes.py` releases on focus end while `plugin/lib/sampo/core.py` still has an active lead edit session, a runner worker can acquire the file mid-edit and race the lead.
- If `plugin/lib/fmcli.py` authorizes drop by OS user, cwd, or stale env session id instead of a signed session token from `plugin/lib/sampo/core.py`, one session can drop another session’s lease without `--force`.
- If `plugin/lib/sampo/hooks.py` misses focus end because of process crash, timeout, or direct `plugin/bin/fm` exit, `plugin/lib/sampo/lanes.py` still shows the lease as held and runner workers block.
- If `plugin/lib/sampo/lanes.py` narrows focus leases but leaves whole-file fallback or line-level lock tokens in `plugin/lib/sampo/core.py`, runner workers can still be blocked by residual lock state.
## Dissent
- [x] rival reading: In `plugin/lib/sampo/lanes.py`, “outlive its focus” means a lead-created whole-file lease is not released when the lead’s focus/session ends, so runner workers remain blocked. — answered: adopted: the brief itself says leases drop on refocus and lane handoff, so the lease-outlives-focus problem is the one this plan fixes, for: rival reading: In `plugin/lib/sampo/lanes.py`, 'outlive it…
- [x] rival reading: In `plugin/lib/sampo/lanes.py`, “whole-file leases” means the focus lease is too broad: it should be scoped to the lead’s active focus region, but currently locks the whole file and blocks runner workers. — answered: rejected: narrowing the lease scope changes the lease model, and the criterion only checks that leases drop on focus move, lane handoff, and own-session drop without --force, for: rival reading: In `…
- [x] rival reading: In `plugin/lib/fmcli.py`, “own lease drop needs --force” means the `drop` command’s ownership check rejects a current session’s own lease unless `--force` is passed. — answered: adopted: the criterion tests exactly this ownership check, so the --force requirement for a session's own drop is the core defect to fix, for: rival reading: In `plugin/lib/fmcli.py`, 'own lease drop…
- [x] rival reading: In `plugin/lib/sampo/hooks.py`, the focus/session lifecycle is the missing trigger: focus change should invalidate the lead lease, but the hook path does not reach lease release. — answered: adopted: the focus-change path must reach the release routine, so the plan's refocus step has to be verified through the hook path as well, for: rival reading: In `plugin/lib/sampo/hooks.py`, the foc…
- [x] rival approach: In `plugin/lib/sampo/lanes.py`, bind lead whole-file leases to focus lifetime: when a lead session’s focus ends, release leases with `owner == session_id` and `scope == whole_file`, then wake blocked runner workers. — answered: adopted: this matches choice 3 and adds a scope filter, so only whole-file leases owned by the dropping session are released, for: rival approach: In `plugin/lib/sampo/lanes.py`, bind lead whole-file…
- [x] rival approach: In `plugin/lib/fmcli.py`, make `drop` compare the lease’s owner session token from `plugin/lib/sampo/core.py` against the invoking session; allow drop without `--force` on match and keep `--force` only for mismatched owners. — answered: adopted: this is the ownership relaxation in choice 3, where --force is skipped only when the owner id matches the invoking session and is kept for mismatched owners, for: rival approach: In `plugin/…
- [x] rival approach: In `plugin/lib/sampo/lanes.py`, narrow lead focus leases from whole-file to the active focus span, such as line/function/range, so runner workers can take disjoint portions of the same file. — answered: rejected: this changes lease granularity and lets workers share a file in ways the brief does not ask for, and the 'do less' option already covers the fix-scope question, for: rival approach: In `plu…
- [x] rival approach: In `plugin/lib/sampo/hooks.py` and `plugin/lib/sampo/lanes.py`, add a focus-release event that lets runner workers re-evaluate pending leases instead of waiting indefinitely on a stale whole-file lease. — answered: rejected: waking blocked workers is not needed for the criterion, which checks only that leases drop, so the wake event is deferred to a later task and the risk is that workers wait for their next po…
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6238 [FEATURE M, done, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself… — lesson: A lease rule that exempts one session nee…
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
- similar finished tasks took 3–10 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_claims.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_leases.LeaseDropsWithFocus: the refocus drop and the own drop without --force; both red before the fix
## Lessons
- a lead's take under a task is the lead's, so a focus move has to release it; tests that assumed it survived now tag it as a lane's (builder_tag)
## Plan gaps
- failed first: step 1 Reproduce: focus a task that takes whole-file leases, refocus, check fm lease list
## Files touched
- plugin/tests/test_leases.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_claims.py
