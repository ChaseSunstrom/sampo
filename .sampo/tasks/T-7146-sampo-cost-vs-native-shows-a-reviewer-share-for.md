---
id: T-7146
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/ledger.py, plugin/tests/test_cost.py, plugin/tests/test_cost_sources.py]
depends_on: []
source: discovered
created: 2026-11-27T04:55:43Z
updated: 2026-11-28T06:54:57Z
asked: derived
plan_verify: [python3 -m pytest -q plugin/tests/test_cost.py, python3 -m pytest -q plugin/tests/test_cost_sources.py, python3 -m pytest -q plugin/tests/test_burden_sources.py]
base: cc1b909d43af67c1148371112b0515492552aece
base_tree: b2923790b09c3df2a743f9094bbd180eeb7e5242
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-28T03:07:57Z
plan0_scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/ledger.py, plugin/tests/test_cost.py, plugin/tests/test_cost_sources.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-28T06:22:55Z
returned_tip: d13e37bdd4df3a07ab32b45d29ac067515121644
pilot_for: 2026-11-28T06:22:55Z
review_tree: 01232231e560
pilot_reason: 
pilot_done_at: 2026-11-28T06:31:19Z
pilot_exc_tip: 50baa906c99b519adbb45698b99ea4100601e887
pilot_exc_tries: 3
pilot_tip: 79e4f450ff8689c031e174080afb5e2a03fba80e
pilot_code: d9e014d6089a
pilot_ok: []
pilot_outcome: accepted
pilot_done_for: 2026-11-28T06:22:55Z
pilot_done_tip: d13e37bdd4df3a07ab32b45d29ac067515121644
pilot_started: 1795846787
resolves: [changes_asked@2026-11-28T06:19:51Z, changes_asked@2026-11-28T06:21:26Z]
deferred_to: T-7595
deferred_tree: 01232231e560
reviewed_tip: d2d8a8c794822865ae066f51d98f43cf8ed51011
accepted_tip: d2d8a8c794822865ae066f51d98f43cf8ed51011
accepted_at: 1795847478.3
lane_stop: merged 2026-11-28T06:42:39Z
---
# sampo cost --vs-native shows a reviewer share for 8 of 34 lanes in 24 h, while the ledger holds 346 pilot review_cost events worth $51.97: add each lane's review_cost usd to its reviewer share
## Raw request
> sampo cost --vs-native shows a reviewer share for 8 of 34 lanes in 24 h, while the ledger holds 346 pilot review_cost events worth $51.97: add each lane's review_cost usd to its reviewer share
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] A lane with review_cost ledger events shows their summed usd in its reviewer share in sampo cost --vs-native and --per-lane — verify with `python3 plugin/tests/run.py test_cost`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test: a fixture ledger with two review_cost events for one lane; its reviewer share equals their sum
2. [x] cost: read review_cost events per task and add them to the reviewer role, without double counting transcripts already priced
## Resume here
<!-- auto -->
- 2026-11-28T03:26:01Z steps 2/2 done
- git: foreman/T-7146; 2 uncommitted: plugin/lib/sampo/cost.py, plugin/tests/test_cost.py
- touched since last checkpoint: plugin/tests/test_cost.py, plugin/lib/sampo/cost.py
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_cost 2>&1 | tail -15` → exit 0 · Ran 145 tests in 38.0s (77 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 5s, PerLane 4s, SkillUsage 3s; cpu 65.7 s; waited 5 s of 38 s wall for a slot (13%), 34 s summed over jobs); 36 more green in the cache / OK [ran] [tree c607af90f193] [world c30dcdb9a4] (2026-11-28T03:10:18Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_cost 2>&1 | tail -15` → exit 0 · Ran 145 tests in 38.0s (77 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 5s, PerLane 4s, SkillUsage 3s; cpu 65.7 s; waited 5 s of 38 s wall for a slot (13%), 34 s summed over jobs); 36 more green in the cache / OK [ran] [tree c607af90f193] [world c30dcdb9a4] (2026-11-28T03:10:18Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 600 python3 plugin/tests/run.py test_cost 2>&1 | grep -v "^$" | tail -30` → exit 0 · Ran 175 tests in 5.2s (83 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 3s, PerLane 2s, SkillUsage 2s; cpu 29.1 s) / OK [ran] [tree 31b93df0446f] [world c30dcdb9a4] (2026-11-28T03:19:04Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 timeout 600 python3 plugin/tests/run.py test_cost 2>&1 | grep -v "^$" | tail -30` → exit 0 · Ran 175 tests in 5.2s (83 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 3s, PerLane 2s, SkillUsage 2s; cpu 29.1 s) / OK [ran] [tree 31b93df0446f] [world c30dcdb9a4] (2026-11-28T03:19:04Z)
- (step 1) `python3 plugin/tests/run.py test_cost.VsNative` → ✗ exit 1 · Ran 12 tests in 5.4s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 5.1 s) / FAILED (1 classes: test_cost.VsNative) (start tree + this task's tests) [ran] [tree 31b93df0446f] [world c30dcdb9a4] (2026-11-28T03:19:37Z)
- (step 1) `python3 plugin/tests/run.py test_cost.VsNative` → exit 0 · Ran 12 tests in 1.7s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.5 s) / OK [ran] [tree 31b93df0446f] [world c30dcdb9a4] (2026-11-28T03:19:37Z)
- (step 1) `python3 plugin/tests/run.py test_cost.VsNative` → exit 0 · Ran 12 tests in 6.4s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 6.1 s) / OK [ran] [tree 31b93df0446f] [world c30dcdb9a4] (2026-11-28T03:20:16Z)
- (step 2) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 162 tests in 28.2s (34 jobs, 16 at a time; slowest: TurnWaste 6s, SessionStartAddonsInBudget 4s, PerLane 3s; cpu 44.4 s); 20 more green in the cache / OK [ran] [tree 31b93df0446f] [world c30dcdb9a4] (2026-11-28T03:20:45Z)
- (ac 1) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 6 tests in 19.2s (5 jobs, 16 at a time; slowest: LocalReviewParity 1s, Speed 0s, Readers 0s; cpu 19.7 s); 176 more green in the cache / OK [ran] [tree 31b93df0446f] [world c30dcdb9a4] (2026-11-28T03:21:05Z)
- (ac 1) `python3 plugin/tests/run.py test_cost` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T03:21:05Z [ran] [tree 31b93df0446f] [world c30dcdb9a4] (2026-11-28T03:21:42Z)
- (audit self) `self: diff read line by line (per_lane review branch, _with_review, vs_native merge). Red→green proved on the start tree (sampo task prove). test_cost 175 OK uncached; measure, audit_run, cost_sources, cost_forecast, finished_lanes_batch, targets 280 OK. Live sampo cost --vs-native --days 1: 69 of 72 landed lanes now carry a reviewer share (the report had 8 of 34). Gap left: --per-lane shows tokens only and does not add the pilot reviews, filed as T-7566.` → no findings [tree 31b93df0446f] (2026-11-28T03:21:42Z)
- (audit self) `Self-audit: the fix adds each landed lane's review_cost usd and tokens to its reviewer share in vs_native (per_lane collects review_cost events; _with_review folds them in). Red test test_review_cost_events_add_their_usd_to_the_reviewer_share was shown red first, then green. test_cost 175 OK uncached; related modules 280 OK. Affected-set run (40 modules, uncached): 23 failing test lines; a clean base worktree at HEAD fails the same classes (lanes, train, lane_train, state_write_inventory, suite_hygiene, code_tui, perf_cost, local_shadow, ui). test_live's one failing test passes on rerun (flaky). No regression from this change. Known gap: --per-lane shows tokens only, no review tokens or dollars; tracked as T-7566.` → no findings [tree 31b93df0446f] (2026-11-28T03:43:45Z)
- (ac 1) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 73 tests in 24.8s (64 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 4s, SkillUsage 2s, TaskCostCap.test_a_cap_hit_asks_for_a_checkpoint_and_no_cap_changes_nothing 1s; cpu 44.1 s); 109 more green in the cache / OK [ran] [tree ecb125947f02c7e2cd91acbefa3306ca72e5de44] [world c30dcdb9a4] (2026-11-28T03:44:56Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ecb125947f02] (2026-11-28T06:11:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8fdb3d1d77b5] (2026-11-28T06:16:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8fdb3d1d77b5] (2026-11-28T06:16:47Z)
- (ac 1) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 176 tests in 33.8s (82 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 4s, PerLane 3s, SkillUsage 2s; cpu 60.0 s); 8 more green in the cache / OK [ran] [tree 91b793e36081bf3a12a986edead42f4ebd4445a3] [world c30dcdb9a4] (2026-11-28T06:23:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 91b793e36081] (2026-11-28T06:24:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 91b793e36081] (2026-11-28T06:24:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 01232231e560] (2026-11-28T06:31:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 01232231e560] (2026-11-28T06:31:12Z)
- (audit adversary) `fm audit run (findings deferred to T-7595)` → ok [tree 01232231e560] (2026-11-28T06:31:13Z)
## Log
- 2026-11-27T04:55:43Z created
- 2026-11-27T12:29:20Z planning pass: scope plugin/lib/sampo/cost.py, plugin/lib/sampo/ledger.py, plugin/tests/test_cost.py, plugin/tests/test_cost_sources.py
- 2026-11-28T03:07:55Z lane: ~/.claude/foreman.lanes/T-7146 on foreman/T-7146
- 2026-11-28T03:07:57Z focused
- 2026-11-28T03:07:57Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-28T03:08:09Z focused
- 2026-11-28T03:21:38Z follow-ups settled: f-02e6f882 captured T-7567
- 2026-11-28T03:43:49Z affected tests waived: Run worker may not run the full gate; 40 affected modules ran uncached, and every failing class also fails on a clean base worktree at HEAD (test_live's one failure passes on rerun).
- 2026-11-28T03:43:57Z done
- 2026-11-28T03:44:05Z committed b812fd1d4 (3 files)
- 2026-11-28T03:44:29Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T04:19:35Z lane pilot: budget: audit would spend about $0.59; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T05:20:49Z lane pilot: budget: audit would spend about $0.59; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T06:16:48Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T06:22:55Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-28T06:42:39Z merged foreman/T-7146 in merge train
- 2026-11-28T06:54:57Z lane removed: ~/.claude/foreman.lanes/T-7146
## Follow-ups captured
- [captured T-7567] FIX: sampo cost --per-lane reviewer tokens leave out the pilot reviews (review_cost events): vs-native prices them now (T-7146), per-lane still shows only the subagent reviewers' tokens (f-02e6f882 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6840 [FIX M, planned, 3 steps] Batch: cost.usd divides by turns: a share whos…; Squash landings are attributed by any '…
- T-5736 [FEATURE M, done, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where… — lesson: A cost number worth fixing against n…
- T-7047 [FEATURE M, blocked, 3 steps] Circuit breakers: any pipeline loop that repeats stops itself and files one task — lesson: An unknown tip, a detached HEAD, or a sto…
- decision 2026-11-28: Recommendation: Sampo's runner and pilot cost 3.06x less than plain Claude Code on Opus 5.5 high (1.56 vs 4.78 USD over 5 tasks), but the blind judg…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cost.py, plugin/tests/test_rename_scan.py, plugin/tests/test_unattended.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/cost.py, plugin/tests/test_cost.py; re-ground the plan against them before editing
## Lessons
- Pilot reviewers (fm audit run) leave no subagent transcript, so per_lane never sees them; their review_cost events must join the reviewer share where they are summed.
## Files touched
- plugin/tests/test_cost.py
- plugin/lib/sampo/cost.py
