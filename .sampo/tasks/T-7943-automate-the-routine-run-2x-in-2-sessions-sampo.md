---
id: T-7943
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_prep.py, plugin/lib/sampo/cli.py, docs/map/files-lib-1.md]
depends_on: []
source: discovered
created: 2026-11-29T08:31:03Z
updated: 2026-12-03T17:57:41Z
asked: derived
trigger: repeats
trigger_key: fa38a29d9dd8ccc1
done_in: T-8410
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_audit_prep]
base: 253e48e3ea4f09bd2e61754efd17e350286f30d7
base_tree: 3679683e76f61665d9b75fbe254b4c0949aa67bd
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-12-01T16:05:50Z
plan0_scope: [plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_prep.py]
builder_model: haiku
review_tree: 591c9c70cb7e
changes_asked: ad3667f52601503cc
changes_asked_at: 2026-12-01T16:35:53Z
changes_asked_tree: dda738a0dcc3
ptier: normal
ptier_why: claimed M; 4 files; 117 changed lines; no linked test for plugin/lib/sampo/auditrun.py, plugin/lib/sampo/cli.py
verified: strong
unproven: [docs, meaning]
builder_returned: 2026-12-01T16:43:40Z
returned_tip: 89f5d3ae0a55da9de98eba97b32eb875976c8ec1
deferred_to: T-9587
deferred_tree: 591c9c70cb7e
reviewed_tip: aeee813b74a32fcbf51538ecdcf4b30c52070878
accepted_tip: aeee813b74a32fcbf51538ecdcf4b30c52070878
accepted_at: 1796143610.2
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T17:57:02Z
---
# Automate the routine run 2x in 2 sessions: sampo gates T-ID … → sampo audit prep … →…
## Raw request
> Automate the routine run 2x in 2 sessions: sampo gates T-ID … → sampo audit prep … → Agent sampo:fm-reviewer
> 
> routine: sampo gates T-ID … > sampo audit prep … > Agent sampo:fm-reviewer
> 
> fm repeats --all-projects --file (T-6388) filed it from the transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if it is worth one, then `fm repeats dismiss` the key.
## Interpretation
Reading 1: one command runs sampo gates, sampo audit prep, and the sampo:fm-reviewer agent together. Reading 2: one command runs the two sampo steps and prints the reviewer invocation for the user to start. Reading 2 holds, because a shell script cannot spawn an agent, so the reviewer hand-off has to stay a prompt.
## Assumptions (confidence)
## Acceptance criteria
- [x] the routine runs gates and audit prep for a task ID in one command — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
## Non-goals
## Approach (options → choice → why)
1. use what exists: a script that runs sampo gates T-ID and sampo audit prep, then prints the agent invocation; fails if: sampo gates needs a task ID that the script cannot derive. 2. do less: a script that runs only sampo gates and leaves the audit prep and reviewer steps manual; likely outcome: the routine is still three manual steps. 3. a skill that launches the reviewer agent itself; fails if: skills cannot start agents from a shell step. Choice 1 (70%): it removes the repeated typing and stays within what a shell script can do.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_audit_run.py, plugin/lib/sampo/core.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/ideas.py; past FIXes T-7418.
## Execution prompt
## Steps
1. [x] Read the gates, audit prep, and reviewer steps from the T-6388 repeat record.
2. [x] Write one script that takes a task ID, runs sampo gates on it, then sampo audit prep, stopping on the first failure.
3. [x] Have the script print the exact reviewer agent invocation at the end.
4. [x] Run the script on a test task and confirm both sampo steps complete, then run fm repeats dismiss for the key.
## Resume here
<!-- auto -->
- 2026-12-01T16:35:06Z steps 4/4 done
- git: foreman/T-7943; 4 uncommitted: docs/map/files-lib-1.md, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/cli.py, plugin/tests/test_audit_prep.py
## Docs impact
docs/map/files-lib-1.md: fmauditrun.ready bullet for sampo audit ready ID
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_audit_prep` → exit 0 · Ran 19 tests in 68.5s (19 jobs, 14 at a time; slowest: ImportCards.test_audit_prep_of_an_l_task_that_used_a_card_runs 2s, AuditPrepTrunkBase.test_audit_prep_trunk_base_a_detached_checkout_reads_origins_default_branch 2s, AuditPrepTrunkBase.test_audit_prep_trunk_base_a_checkout_detached_between_start_and_the_merged_trunk_is_no_base 2s; cpu 40.9 s; waited 35 s of 69 s wall for a slot (51%), 200 s summed over jobs; left free slots to others: a priority run 4 s of 69 s wall) / OK [ran] [tree bca898779891] [world c30dcdb9a4] (2026-12-01T16:09:18Z)
- (step 2) `python3 -m unittest plugin.tests.test_audit_prep` → ✗ exit 1 · Ran 23 tests in 71.7s (19 jobs, 14 at a time; slowest: AuditReadyRoutine 3s, ImportCards 3s, AuditPrepTrunkBase.test_audit_prep_trunk_base_a_detached_checkout_reads_origins_default_branch 2s; cpu 38.8 s; waited 39 s of 72 s wall for a slot (55%), 329 s summed over jobs; left free slots to others: a priority run 24 s of 72 s wall) / FAILED (1 classes: test_audit_prep.AuditReadyRoutine) [ran] [tree 9fb7cd9df35c] [world c30dcdb9a4] (2026-12-01T16:11:58Z)
- (step 2) `python3 -m unittest plugin.tests.test_audit_prep.AuditReadyRoutine` → exit 0 · Ran 4 tests in 44.2s (1 jobs, 14 at a time; slowest: AuditReadyRoutine 4s; cpu 23.0 s; waited 15 s of 44 s wall for a slot (35%), 15 s summed over jobs) / OK [ran] [tree dda738a0dcc3] [world c30dcdb9a4] (2026-12-01T16:27:55Z)
- (step 3) `python3 -m unittest plugin.tests.test_audit_prep.AuditReadyRoutine` → exit 0 · Ran 0 tests in 18.3s (0 jobs, 14 at a time; slowest: ; cpu 13.6 s); 4 more green in the cache / OK [ran] [tree dda738a0dcc3] [world c30dcdb9a4] (2026-12-01T16:28:15Z)
- (step 4) `python3 -m unittest plugin.tests.test_audit_prep` → exit 0 · Ran 17 tests in 100.4s (19 jobs, 14 at a time; slowest: ImportCards.test_audit_prep_of_an_l_task_that_used_a_card_runs 2s, AuditPrepTrunkBase.test_aud … _base_a_detached_checkout_reads_origins_default_branch 2s, AuditPrepTrunkBase.test_audit_prep_trunk_base_a_forged_self_merge_is_no_base_and_hides_nothing 1s; cpu 36.8 s; waited 74 s of 100 s wall for a slot (74%), 696 s summed over jobs; left free slots to others: a priority run 2 s of 100 s wall); 4 more green in the cache; joined 2 classes from a run beside this one (test_execution.PlanCheck, test_verifying.Forge: 2 of this run's tests) / OK [ran] [tree dda738a0dcc3] [world c30dcdb9a4] (2026-12-01T16:29:58Z)
- (step 4) `python3 -m unittest plugin.tests.test_audit_prep` → exit 0 · Ran 6 tests in 109.6s (19 jobs, 14 at a time; slowest: Flow 1s, LensSkills 1s, MergedTrunkLaneGates 1s; cpu 25.0 s; waited 84 s of 110 s wall for a slot (77%), 274 s summed over jobs); 4 more green in the cache; joined 4 classes from a run beside this one (test_audit_prep.AuditPrepTrunkBase, test_cli.RoundFiveWorkflow, test_diff_gates.DiffGates, +1 more: 13 of this run's tests) / OK [ran] [tree dda738a0dcc3] [world c30dcdb9a4] (2026-12-01T16:31:12Z)
- (step 4) `python3 -m unittest plugin.tests.test_audit_prep` → exit 0 · Ran 26 tests in 38.5s (19 jobs, 14 at a time; slowest: AuditReadyRoutine 8s, ImportCards 2s, AuditPrepTrunkBase.test_audit_prep_trunk_base_a_detached_checkout_reads_origins_default_branch 1s; cpu 40.7 s; waited 14 s of 39 s wall for a slot (36%), 106 s summed over jobs) / OK [ran] [tree 3c397d1cea53] [world c30dcdb9a4] (2026-12-01T16:38:12Z)
- (step 2) `python3 -m unittest plugin.tests.test_audit_prep.AuditReadyRoutine` → exit 0 · Ran 0 tests in 16.6s (0 jobs, 14 at a time; slowest: ; cpu 13.6 s); 7 more green in the cache / OK [ran] [tree 3c397d1cea53] [world c30dcdb9a4] (2026-12-01T16:38:31Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 16.4s (0 jobs, 14 at a time; slowest: ; cpu 12.8 s); 128 more green in the cache / OK [ran] [tree 3c397d1cea53] [world c30dcdb9a4] (2026-12-01T16:40:39Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on the T-7943 brief. Real findings fixed test-first: the reviewer hand-off dropped prep's save step; --rehearse and other shared flags were silently ignored; -p did not reach the child verbs. Also bounded the child verbs at 600 s. test_audit_prep 16 tests OK; test_lanepilot_trigger OK` → AC1 verify (test_lanepilot_trigger) is green but never reaches ready; test_audit_prep.AuditReadyRoutine covers it [tree 3c397d1cea53] (2026-12-01T16:40:39Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge) on the T-7943 brief. Real findings fixed test-first: the reviewer hand-off dropped prep's save step; --rehearse and other shared flags were silently ignored; -p did not reach the child verbs. Also bounded the child verbs at 600 s. test_audit_prep 16 tests OK; test_lanepilot_trigger OK` → a hung child verb could block ready forever; now bounded at 600 s [tree 3c397d1cea53] (2026-12-01T16:40:39Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the T-7943 brief. Real findings fixed test-first: the reviewer hand-off dropped prep's save step; --rehearse and other shared flags were silently ignored; -p did not reach the child verbs. Also bounded the child verbs at 600 s. test_audit_prep 16 tests OK; test_lanepilot_trigger OK` → -p dropped for child verbs and ignored flags accepted; both fixed with tests [tree 3c397d1cea53] (2026-12-01T16:40:39Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 16.3s (0 jobs, 14 at a time; slowest: ; cpu 13.2 s); 128 more green in the cache / OK [ran] [tree c8f05f9559115265a6a54a7c1632ef084583b85b] [world c30dcdb9a4] (2026-12-01T16:44:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c8f05f955911] (2026-12-01T16:45:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c8f05f955911] (2026-12-01T16:45:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 591c9c70cb7e] (2026-12-01T16:46:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 591c9c70cb7e] (2026-12-01T16:46:36Z)
- (audit intent) `fm audit run (findings deferred to T-9587)` → ok [tree 591c9c70cb7e] (2026-12-01T16:46:37Z)
## Log
- 2026-11-29T08:31:03Z created
- 2026-11-29T23:27:43Z batched into T-8410
- 2026-12-01T16:03:28Z done in T-8410 (batch)
- 2026-12-01T16:04:07Z set status=planned
- 2026-12-01T16:04:17Z reopened: the batch close of T-8410 marked it done without its own work; split out as its own FEATURE task, still to build
- 2026-12-01T16:05:06Z planning pass: wrote interpretation, approach, criteria, steps from one model call
- 2026-12-01T16:05:18Z planning pass: scope plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_prep.py
- 2026-12-01T16:05:47Z lane: ~/.claude/foreman.lanes/T-7943 on foreman/T-7943
- 2026-12-01T16:05:50Z focused
- 2026-12-01T16:05:50Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-12-01T16:06:11Z focused
- 2026-12-01T16:09:20Z step 1: the routine is sampo gates ID, sampo audit prep ID, then one reviewer hand-off line; new verb 'sampo audit ready ID' in auditrun.py; the audit-prep test's last case fixture fixed (base had no parent)
- 2026-12-01T16:10:06Z set scope=['plugin/lib/sampo/auditrun.py', 'plugin/tests/test_audit_prep.py', 'plugin/lib/sampo/cli.py']
- 2026-12-01T16:10:10Z scope widened to plugin/lib/sampo/cli.py: the audit verb's choices and dispatch ('sampo audit ready', T-7943) live in cmd_audit and _build_parser
- 2026-12-01T16:10:41Z set scope=['plugin/lib/sampo/auditrun.py', 'plugin/tests/test_audit_prep.py', 'plugin/lib/sampo/cli.py', 'docs/map/files-lib-1.md']
- 2026-12-01T16:10:43Z scope widened to docs/map/files-lib-1.md: the map line for fmauditrun.ready (docs impact)
- 2026-12-01T16:10:44Z set scope=['plugin/lib/sampo/auditrun.py', 'plugin/tests/test_audit_prep.py', 'plugin/lib/sampo/cli.py', 'docs/map/files-lib-1.md']
- 2026-12-01T16:41:07Z done
- 2026-12-01T16:41:19Z committed e2eefcb908 (5 files)
- 2026-12-01T16:43:40Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T17:57:02Z merged foreman/T-7943 in merge train
- 2026-12-01T17:57:07Z lane removed: ~/.claude/foreman.lanes/T-7943
- 2026-12-03T17:57:39Z includes T-8721: Automate the routine run 2x in 2 sessions: sampo task evidence … → sampo gates T-ID … →…
- 2026-12-03T17:57:41Z includes T-8722: Automate the routine run 2x in 2 sessions: sampo audit prep … → Agent sampo:fm-reviewer…
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8447 [FEATURE M, blocked, 8 steps] Batch: Automate the routine run 5x in 2 sessio…; Automate the routine run 4x in 2 sessio…; Automate the routine run 2x …
- T-8410 [FEATURE M, done, 5 steps] Batch: Make the script `plan_4*.sh` a sampo ve…; Make the script `close_4*.sh` a sampo v…; Make the script `plan*.py` a… — lesson: T-77…
- T-7934 [FEATURE M, active, 4 steps] Automate the routine run 5x in 2 sessions: sampo task evidence … → sampo task finish … →…
- decision 2026-11-28: [cites: user steer 2026-11-25: every failed turn and command across all sessions, multichain sequences into cards and automations] [check: python3 p…
- the similar finished task took 5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/tests/test_audit_prep.py; re-ground the plan against them before editing
## Lessons
- A routine repeated by hand is one verb that runs its steps as child sampo processes: children need the project (-p) and a timeout, and a flag the verb does not take is a refusal, not a no-op.
## Plan gaps
- failed first: step 2 Write one script that takes a task ID, runs sampo gates on it, then sampo audit prep, stopping on t…
## Files touched
- plugin/tests/test_audit_prep.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-1.md
