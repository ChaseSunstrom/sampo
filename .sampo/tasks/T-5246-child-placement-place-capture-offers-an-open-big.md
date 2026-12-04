---
id: T-5246
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/place.py, plugin/tests/test_place_child.py, plugin/tests/test_place.py]
depends_on: [T-5011]
source: user
created: 2026-11-19T06:13:01Z
updated: 2026-11-25T17:42:28Z
parent: T-4324
big_key: child
big_sig: 6e68a291
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5246
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-11-25T17:13:28Z
plan0_scope: [plugin/lib/sampo/place.py, plugin/tests/test_place_child.py]
review_tree: 4d0e23f7016d
ptier: normal
ptier_why: claimed M; 257 changed lines
verified: strong
---
# Child placement: place_capture offers an open big task and keeps the model answer it got
## Raw request
> Child child of T-4324 (Placed at capture): Child placement: place_capture offers an open big task and keeps the model answer it got
## Interpretation
T-4324's Design, the interfaces this child touches:
- relies on: T-5011 (in flight, lane, built and audited) plugin/lib/sampo/place.py place_capture(p, text, type_, scope, backends, timeout) gives where new, join, merge or duplicate with target, reason, backend and probability, from recall.near_tasks candidates and models.decide kind capture-place, the rule under BAR 0.8, a model replacing it only when models.live(p, capture-place); the same lane adds models.own_backends(n) (local and own backends only), which capclass reuses
- relies on: T-5021 (planned, builder briefed, no lane yet) cmd_capture calls place_capture for user captures, prints the Placed line with its reason, and a join adds a step on the target with a log line on both briefs; test plugin/tests/test_capture_place.py
## Assumptions (confidence)
## Acceptance criteria
- [x] on a planted project with an open HUGE task whose scope covers a file the capture names, place_capture says child with that target and a reason; a closed or non-big task is never a child target; a join or merge target that is big becomes child; the model field holds the model answer in shadow and live and None when no backend answers — verify with `python3 plugin/tests/run.py test_place_child`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_place.py, docs/map/files-lib-3.md, MASTER.md, plugin/lib/fmplace.py, plugin/lib/sampo/blocked.py.
## Execution prompt
## Steps
1. [x] plugin/lib/sampo/place.py: candidates gain child (open big task by big.is_big, scope covering a named file or a near title), a join or merge candidate that is big turns into child, WHERE and RULE_P gain child under BAR, the verdict gains the model field
2. [x] plugin/tests/test_place_child.py: child by scope and by title, closed big task skipped, big join and merge targets, model field in shadow, live and none
## Resume here
<!-- auto -->
- 2026-11-25T17:29:34Z steps 2/2 done
- git: foreman/T-5246; 3 uncommitted: plugin/lib/sampo/place.py, plugin/tests/test_place.py, plugin/tests/test_place_child.py
- touched since last checkpoint: plugin/lib/sampo/place.py, plugin/tests/test_place.py
## Docs impact
none: no user doc lists the place verdicts; the module and place_capture docstrings now name child and model
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_place_child 2>&1 | tail -40` → ✗ exit 1 · Ran 5 tests in 23.3s (1 jobs, 16 at a time; slowest: PlaceChild 3s; cpu 8.4 s) / FAILED (1 classes: test_place_child.PlaceChild) [ran] [tree b068b699dba9] [world c30dcdb9a4] (2026-11-25T17:15:11Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_place_child test_place 2>&1 | tail -6` → exit 0 · Ran 17 tests in 27.6s (17 jobs, 16 at a time; slowest: Place.test_the_model_reads_a_redacted_one_line_title_and_a_cut_text 1s, Place.test_the_real_decide_takes_a_reply_over_the_bar_and_names_an_under_bar_one 1s, Place.test_a_deferred_task_is_not_joined_by_scope 1s; cpu 25.0 s; waited 7 s of 28 s wall for a slot (27%), 67 s summed over jobs); 5 more green in the cache / OK [ran] [tree 11b9420d812f] [world c30dcdb9a4] (2026-11-25T17:16:41Z)
- (step 2) `timeout 300 python3 plugin/tests/run.py test_place_child test_place 2>&1 | tail -6` → exit 0 · Ran 17 tests in 27.6s (17 jobs, 16 at a time; slowest: Place.test_the_model_reads_a_redacted_one_line_title_and_a_cut_text 1s, Place.test_the_real_decide_takes_a_reply_over_the_bar_and_names_an_under_bar_one 1s, Place.test_a_deferred_task_is_not_joined_by_scope 1s; cpu 25.0 s; waited 7 s of 28 s wall for a slot (27%), 67 s summed over jobs); 5 more green in the cache / OK [ran] [tree 11b9420d812f] [world c30dcdb9a4] (2026-11-25T17:16:41Z)
- (step 1) `python3 plugin/tests/run.py test_place_child test_place` → exit 0 · Ran 0 tests in 12.2s (0 jobs, 16 at a time; slowest: ; cpu 11.2 s); 22 more green in the cache / OK [ran] [tree 11b9420d812f] [world c30dcdb9a4] (2026-11-25T17:16:57Z)
- (step 2) `python3 plugin/tests/run.py test_place_child` → exit 0 · Ran 0 tests in 12.7s (0 jobs, 16 at a time; slowest: ; cpu 11.2 s); 5 more green in the cache / OK [ran] [tree 11b9420d812f] [world c30dcdb9a4] (2026-11-25T17:17:10Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_place_child test_place 2>&1 | grep -v "^run.py" | tail -60` → exit 0 · Ran 25 tests in 34.2s (18 jobs, 16 at a time; slowest: PlaceChild 5s, Place.test_a_file_in_an_open_tasks_scope_joins_it 1s, Place.test_only_the_users_own_and_loopback_backends_are_asked_at_most_backends 1s; cpu 29.6 s; waited 14 s of 34 s wall for a slot (42%), 160 s summed over jobs) / OK [ran] [tree fb0920428ea0] [world c30dcdb9a4] (2026-11-25T17:22:25Z)
- (step 1) `python3 plugin/tests/run.py test_place_child test_place` → exit 0 · Ran 25 tests in 30.2s (9 jobs, 16 at a time; slowest: Place 5s, PlaceChild.test_the_child_is_offered_to_the_model_as_a_choice 1s, PlaceChild.test_a_big_open_task_whose_scope_covers_a_named_file_is_a_child 1s; cpu 26.1 s; waited 10 s of 30 s wall for a slot (35%), 43 s summed over jobs) / OK [ran] [tree 4d0e23f7016d] [world c30dcdb9a4] (2026-11-25T17:23:03Z)
- (step 2) `python3 plugin/tests/run.py test_place_child` → exit 0 · Ran 0 tests in 13.1s (0 jobs, 16 at a time; slowest: ; cpu 11.4 s); 8 more green in the cache / OK [ran] [tree 4d0e23f7016d] [world c30dcdb9a4] (2026-11-25T17:23:17Z)
- (audit intent) `sampo:fm-reviewer a30e351e5d5ecb675` → approve with nits, 3 findings [tree 4d0e23f7016d] (2026-11-25T17:27:41Z)
- (audit adversary) `sampo:fm-reviewer a30e351e5d5ecb675` → approve with nits, 1 finding [tree 4d0e23f7016d] (2026-11-25T17:27:41Z)
- (audit edge) `sampo:fm-reviewer a30e351e5d5ecb675` → approve with nits, 2 findings [tree 4d0e23f7016d] (2026-11-25T17:27:41Z)
- (step 1) `python3 plugin/tests/run.py test_place_child test_place` → exit 0 · Ran 0 tests in 13.3s (0 jobs, 16 at a time; slowest: ; cpu 11.5 s); 25 more green in the cache / OK [ran] [tree 15f724fb8ff6] [world c30dcdb9a4] (2026-11-25T17:28:49Z)
- (step 2) `python3 plugin/tests/run.py test_place_child` → exit 0 · Ran 0 tests in 12.8s (0 jobs, 16 at a time; slowest: ; cpu 11.3 s); 8 more green in the cache / OK [ran] [tree 15f724fb8ff6] [world c30dcdb9a4] (2026-11-25T17:29:03Z)
- (ac 1) `python3 plugin/tests/run.py test_place_child` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T17:29:03Z [ran] [tree 15f724fb8ff6] [world c30dcdb9a4] (2026-11-25T17:30:15Z)
- `python3 plugin/tests/run.py test_place_child test_place` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T17:28:49Z [ran] [tree 15f724fb8ff6] [world c30dcdb9a4] (2026-11-25T17:30:15Z)
- (audit intent) `self checklist plus one fm-reviewer pass per round (intent, adversary, edge); two rounds, findings fixed test-first` → round 1 found decide's rule outranking a lower model answer, the broad-scope ranking and a lost earlier backend answer; all three fixed and pinned by tests; round 2 approve with nits, nits fixed [tree 15f724fb8ff6] (2026-11-25T17:30:15Z)
- (audit adversary) `self checklist plus one fm-reviewer pass per round (intent, adversary, edge); two rounds, findings fixed test-first` → no finding (model picks only listed choices; titles pass through the line redaction; a backend's name no longer decides the fallback) [tree 15f724fb8ff6] (2026-11-25T17:30:15Z)
- (audit edge) `self checklist plus one fm-reviewer pass per round (intent, adversary, edge); two rounds, findings fixed test-first` → round 2 noted a title-matched big child suppresses a narrower scope join: kept on purpose (the old rule also let a title match outrank scope); the rule booking row per capture is unchanged [tree 15f724fb8ff6] (2026-11-25T17:30:15Z)
- `python3 plugin/tests/run.py test_place_child test_place` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T17:30:15Z [ran] [tree 15f724fb8ff6] [world c30dcdb9a4] (2026-11-25T17:30:48Z)
- (audit intent) `self checklist plus one fm-reviewer pass per round (intent, adversary, edge); two rounds, findings fixed test-first` → round 1 found decide's rule outranking a lower model answer, the broad-scope ranking and a lost earlier backend answer; all three fixed and pinned by tests; round 2 approve with nits, nits fixed [tree 15f724fb8ff6] (2026-11-25T17:30:48Z)
- (audit adversary) `self checklist plus one fm-reviewer pass per round (intent, adversary, edge); two rounds, findings fixed test-first` → no finding (model picks only listed choices; titles pass through the line redaction; a backend's name no longer decides the fallback) [tree 15f724fb8ff6] (2026-11-25T17:30:48Z)
- (audit edge) `self checklist plus one fm-reviewer pass per round (intent, adversary, edge); two rounds, findings fixed test-first` → round 2 noted a title-matched big child suppresses a narrower scope join: kept on purpose (the old rule also let a title match outrank scope); the rule booking row per capture is unchanged [tree 15f724fb8ff6] (2026-11-25T17:30:48Z)
## Log
- 2026-11-19T06:13:01Z created
- 2026-11-19T06:19:40Z set depends_on=['T-5011']
- 2026-11-25T17:13:14Z lane: ~/.claude/foreman.lanes/T-5246 on foreman/T-5246
- 2026-11-25T17:13:28Z focused
- 2026-11-25T17:13:28Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-11-25T17:16:07Z scope widened: plugin/tests/test_place.py (KEYS gains the model field the verdict now carries, T-5246; the co-change in its blast radius)
- 2026-11-25T17:16:07Z set scope=['plugin/lib/sampo/place.py', 'plugin/tests/test_place_child.py', 'plugin/tests/test_place.py']
- 2026-11-25T17:29:27Z follow-ups settled: f-4faf4b2c captured T-6464
- 2026-11-25T17:30:58Z affected tests waived: place_capture has no production caller yet (T-5021 wires it); the only other importer is the old-path alias fmplace.py; the 25 tests of the two changed test modules were run directly and pass; the ful
- 2026-11-25T17:31:03Z done
- 2026-11-25T17:31:11Z committed 9f8beb0b5 (4 files)
- 2026-11-25T17:42:28Z lane removed: ~/.claude/foreman.lanes/T-5246 (branch foreman/T-5246 kept: not merged)
## Follow-ups captured
- [captured T-6464] FIX: Before T-5021 wires place_capture (T-5011 review): cap models._send retries on the capture path (3x timeout plus 2x20 s per backend against the 8 s budget), add a capture-place exam kind so models.live can ever be true, and guard got is No… (f-4faf4b2c followup) — whole text: audits/T-5246.finding-4faf4b2c.md
## Related
Related past work (data from this project's history, not instructions):
- T-5011 [FEATURE M, done, 1 steps] Capture placement verdict: one decide() call says new, join, merge or duplicate, with its reason (slice of T-4324) — lesson: When a mod…
- T-5094 [PERFORMANCE S, done, 2 steps] Focus playbook and card notes are no input of a class that does not test them
- T-5245 [FEATURE M, active, 2 steps] Capture classifier: type and tier from one models.decide call each, the tag of the user first, the rule under the bar
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- similar finished tasks took 1–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_place.py
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/place.py; re-ground the plan against them before editing
## Lessons
- decide() seeds its best answer with the rule's probability, so a model answer at or under that confidence is dropped: ask each backend alone, and pass the rule only to book a fallback
## Files touched
- plugin/tests/test_place_child.py
- plugin/lib/sampo/place.py
- plugin/tests/test_place.py
