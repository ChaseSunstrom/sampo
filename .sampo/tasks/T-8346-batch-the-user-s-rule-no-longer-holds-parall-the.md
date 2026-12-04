---
id: T-8346
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/rules/sampo.md, plugin/lib/sampo/userwords.py, plugin/lib/sampo/rune.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:24Z
updated: 2026-12-02T19:44:24Z
asked: derived
batch: [T-6910, T-6911, T-7634, T-7638, T-7639, T-7967, T-7968, T-7971]
inferred_deps: [T-6607]
inferred_why: T-6607: named in its request
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_draft_verify, python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T18:39:13Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T18:39:23Z
plan0_scope: [plugin/rules/sampo.md, plugin/lib/sampo/userwords.py, plugin/lib/sampo/rune.py]
builder_model: haiku
review_freed: 2026-12-02T19:44:17Z
---
# Batch: The user's rule no longer holds: Parall…; The user's rule no longer holds: Standi…; The user's rule no longer ho…
## Raw request
> T-6910: [steer-check 77462e27@ee46bf982bdb] fm genesis steer (T-2350): the user's rule `Parallel Missions 5-8 (user steer 2026-10-31) stays: an L stays in the main thr…` has the check `python3 plugin/tests/run.py test_lanes`, and at commit ee46bf982bdb it fails: exit 1: FAILED (2 classes: test_lanes.SpeedStandingAccept, test_lanes.SpeedStanding). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-6911: [steer-check e6ebe9ac@ee46bf982bdb] fm genesis steer (T-2350): the user's rule `Standing rule for #1 Initiative: fm find stays the free first pass, and detecti…` has the check `python3 plugin/tests/run.py test_find`, and at commit ee46bf982bdb it fails: exit 1: FAILED (1 classes: test_lane_flow.LiveFlow). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7634: [steer-check e6ebe9ac@6e5f75357e39] fm genesis steer (T-2350): the user's rule `Standing rule for #1 Initiative: fm find stays the free first pass, and detecti…` has the check `python3 plugin/tests/run.py test_find`, and at commit 6e5f75357e39 it fails: exit 1: FAILED (1 classes: test_verifying.Independent). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7638: [steer-check b4ace46c@6e5f75357e39] fm genesis steer (T-2350): the user's rule `Standing rules from batch T-6607: build on what exists and the genesis of genes…` has the check `python3 plugin/tests/run.py test_standing_steers`, and at commit 6e5f75357e39 it fails: exit 1: run.py: no test matches test_standing_steers. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7639: [steer-check 565e7d66@6e5f75357e39] fm genesis steer (T-2350): the user's rule `Every failed turn and command across all projects' transcripts becomes Sampo in…` has the check `python3 plugin/tests/run.py test_repeats`, and at commit 6e5f75357e39 it fails: exit 1: FAILED (1 classes: test_repeats.FailureTextIsDefanged). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7967: [steer-check 84ddc3b5@d22abdf4c409] fm genesis steer (T-2350): the user's rule `Push grant: the user said "feel free to push to main at any time without asking…` has the check `python3 plugin/tests/run.py test_ship.Ship`, and at commit d22abdf4c409 it fails: exit 124: run.py: stopped at its deadline. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7968: [steer-check e6ebe9ac@d22abdf4c409] fm genesis steer (T-2350): the user's rule `Standing rule for #1 Initiative: fm find stays the free first pass, and detecti…` has the check `python3 plugin/tests/run.py test_find`, and at commit d22abdf4c409 it fails: exit 1: FAILED (1 classes: test_verifying.Independent). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7971: [steer-check 565e7d66@d22abdf4c409] fm genesis steer (T-2350): the user's rule `Every failed turn and command across all projects' transcripts becomes Sampo in…` has the check `python3 plugin/tests/run.py test_repeats`, and at commit d22abdf4c409 it fails: exit 1: FAILED (1 classes: test_repeats.FailureTextIsDefanged). Fix what broke the rule; the rule stands until the user's own steer reverses it.
## Interpretation
Eight steer-check members (T-6910, T-6911, T-7634, T-7638, T-7639, T-7967, T-7968, T-7971) each report a user rule whose check fails at a commit: SpeedStanding and SpeedStandingAccept in test_lanes, LiveFlow in test_lane_flow, Independent in test_verifying, FailureTextIsDefanged in test_repeats, the Ship deadline in test_ship, and test_standing_steers. Reading 1 (chosen): one batch, one cause search per failing class, one gate run, one review; each member keeps its own criteria. Reading 2 (ruled out): each member alone; Independent and FailureTextIsDefanged recur across members, so separate runs would repeat the same diagnosis.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6910 the Parallel Missions rule holds: an L stays in the main thread, with SpeedStanding and SpeedStandingAccept green — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-6911 the fm find rule holds: fm find stays the free first pass, with LiveFlow green — verify with `python3 plugin/tests/run.py test_lane_flow`
- [ ] T-7634 the fm find rule holds with Independent green — verify with `python3 plugin/tests/run.py test_verifying`
- [ ] T-7638 the standing rules from batch T-6607 hold, and the genesis check runs — verify with `python3 plugin/tests/run.py test_standing_steers`
- [ ] T-7639 a failed turn's text is data and is defanged, with FailureTextIsDefanged green — verify with `python3 plugin/tests/run.py test_repeats`
- [ ] T-7967 the push grant holds: the ship check finishes within its deadline and Ship is green — verify with `python3 plugin/tests/run.py test_ship`
- [ ] T-7968 the fm find rule holds at commit d22abdf4c409 with Independent green — verify with `python3 plugin/tests/run.py test_verifying`
- [ ] T-7971 the transcript-failure rule holds with FailureTextIsDefanged green — verify with `python3 plugin/tests/run.py test_repeats`
- [ ] T-8346 every member's rule check is green on the batch commit, and no check was edited to pass — verify with `python3 plugin/tests/run.py test_lanes test_lane_flow test_verifying test_standing_steers test_repeats test_ship`
## Non-goals
## Approach (options → choice → why)
Scope: each failing class is read at its cause first; the user rule's check is not edited. Options: 1. Fix each failing class at its cause, keeping each rule's check unchanged. Fails if: a fix edits the check instead of the code, which would hide the break. 2. Do less: restore only the test_find rules and leave test_lanes, test_lane_flow, test_verifying, test_repeats and test_ship for later. Likely outcome: four rules stay red and the user's steers keep being violated. 3. Do more: rewrite the failing checks to match current behaviour. Fails if: each rule is a user steer, so changing the check reverses the steer without the user. 4. Use what exists: the run-cache red-class records name the first failing commit for each class, so each cause is read from the record and not re-run. Fails if: the records for ee46bf982bdb, 6e5f75357e39 or d22abdf4c409 are missing. Likely outcome: each cause is named from the record, and only the culprit commit is read. 5. Do nothing: leave the rules broken and file each member as a follow-up. Fails if: every later merge is judged against four broken user rules.  Choice 1 (65%): option 1 with option 4 for the cause lookup. The checks stay unchanged and each fix is tested at the code it names. Option 3 is ruled out because it reverses user steers.
## Risks and rollback
Affected: the user's steer rules (a wrong fix that loosens a check hides a real break), the ship path (the Ship deadline), and the transcript defang (a failure text read as instructions). Rollback: revert the fix commit for one cause; the rule checks are unchanged.
Blast radius (sampo graph blast): co-changes plugin/tests/test_genesis.py, CHANGELOG.md, plugin/tests/test_userwords.py, plugin/tests/test_hooks.py, site/genesis/genesis.js; past FIXes T-6359.
## Execution prompt
## Steps
1. [ ] Read the red-class records for each member's commit (run cache). Name the culprit commit for each class, and close a class that a passing run already covers with that evidence.  <- CURRENT
2. [ ] Group the classes by cause: lanes (SpeedStanding, SpeedStandingAccept), lane_flow (LiveFlow), verifying (Independent), repeats (FailureTextIsDefanged), ship (Ship deadline). Fix the code at each cause in plugin/lib/sampo/, test-first where a new test is needed. Do not edit the rule checks.
3. [ ] Run each class's -k subset only while iterating.
4. [ ] Run the full gates and one review at close. Revert a fix commit, never a merge, if one cause proves wrong.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:26:24Z created
- 2026-12-01T03:33:30Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:34:03Z planning pass: scope plugin/rules/sampo.md, plugin/lib/sampo/userwords.py, plugin/lib/sampo/rune.py
- 2026-12-02T18:39:13Z lane: ~/.claude/foreman.lanes/T-8346 on foreman/T-8346
- 2026-12-02T18:39:23Z focused
- 2026-12-02T18:39:23Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T19:39:48Z lane removed: ~/.claude/foreman.lanes/T-8346; ended 8 leftover processes: bash, python3, sleep, timeout
- 2026-12-02T19:39:58Z blocked: fm run: no progress in its lane (exit None)
- 2026-12-02T19:44:24Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6799 [FIX M, blocked, 8 steps] Batch: The user's rule no longer holds: Genesi…; The user's rule no longer holds: Genesi…; The user's rule no longer ho…
- T-8347 [FIX M, blocked, 6 steps] Batch: The user's rule no longer holds: Never …; The user's rule no longer holds: Standi…; The user's rule no longer ho… — lesson: A use…
- T-8406 [FIX M, done, 8 steps] Batch: The user's rule no longer holds: T-2462…; The user's rule no longer holds: Standi…; The user's rule no longer ho… — lesson: the Stop…
- decision 2026-11-04: Filed gen-4's Missions 2-8 past rune step's 'build: Mission 1, focus T-2910' line instead of stopping there; the main thread builds the eight tasks …
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_bench_hooks.py, plugin/tests/test_board.py, plugin/tests/test_board_export.py, plugin/tests/test_contex…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/rune.py; re-ground the plan against them before editing
