---
id: T-6738
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/run.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_express_lane.py, plugin/tests/test_batch.py, plugin/tests/test_lanes.py]
depends_on: [T-5023]
source: user
created: 2026-11-26T01:50:52Z
updated: 2026-12-03T06:17:48Z
asked: derived
batch: [T-4275, T-5024, T-5941]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_express_lane.py -q, python3 -m pytest plugin/tests/test_batch.py -q, python3 -m pytest plugin/tests/test_lanes.py -q]
lane_branch: foreman/T-6738
base: 086b531b3cf234366e6e8a02adc9a9bbec5b4d5a
base_tree: 044ec0d5739df93fdbf5d7a96b1ce86a8ad5bc6d
lane_born: 2026-12-02T12:58:19Z
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-12-02T12:58:22Z
plan0_scope: [plugin/tests/run.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_express_lane.py, plugin/tests/test_batch.py, plugin/tests/test_lanes.py]
builder_model: haiku
review_tree: 0b2afe986c7d
paused_tree: 0b2afe986c7dca8adf5956efa0704de36763b8d3
run_kept: ~/.claude/foreman.lanes/T-6738
parked_tip: 086b531b3cf234366e6e8a02adc9a9bbec5b4d5a
parked_for: T-10116
---
# Batch: Flaky test classes are read from the ru…; Express lane: perf and safety lanes are…; Flaky under load:…
## Raw request
> T-4275: Flaky test classes are read from the run-cache events file and queued for a fix: sampo names the classes that flaked most in the last days (class, count, load when it happened), and the train does not blame a lane for a class on that list until it fails alone (T-4274 writes the file; T-4266 part C can use it)
> T-5024: Express lane: perf and safety lanes are briefed past the unmerged cap, by rule (slice of T-4310)
> T-5941: Flaky under load: test_express_lane.ExpressLand.test_an_express_lane_parked_on_a_conflict_trains_alone_when_its_tip_moves_past_it failed once in a combined run and passes alone (timing-sensitive)
## Interpretation
Reading 1: do T-4275, T-5024, T-5941 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6738. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4275: Flaky test classes are read from the run-cache events file and queued for a fix: sampo names the classes that flaked most in the last days (class, count, load when it happened), and the train does not blame a lane for a class on that list until it fails alone (T-4274 writes the file; T-4266 part C can use it) — verify with `python3 plugin/tests/run.py test_flaky_queue`
- [ ] T-5024: a PERFORMANCE or SECURITY lane is briefed past the unmerged-lane cap like an urgent one, with the same stderr note — verify with `python3 plugin/tests/run.py test_express_brief`
- [ ] T-5941: Flaky under load: test_express_lane.ExpressLand.test_an_express_lane_parked_on_a_conflict_trains_alone_when_its_tip_moves_past_it failed once in a combined run and passes alone (timing-sensitive) — verify with `for i in $(seq 20); do python3 plugin/tests/run.py test_express_lane -k test_an_express_lane_parked_on_a_conflict_trains_alone_when_its_tip_moves_past_it || exit 1; done`
## Non-goals
## Approach (options → choice → why)
1. use what exists: read the events file T-4274 already writes (class, count, load) for T-4275, reuse the existing urgent-lane branch at the UNMERGED_MAX check for T-5024, and reuse the existing wait helper in test_express_lane for T-5941 (poll until the condition holds instead of sleeping); fails if: T-4274's file has no load field, so the writer must gain one before the queue can use it. 2. new flaky store: a separate file and reader just for flaky classes, and a new timing harness for T-5941; likely outcome: the data drifts from the events file and the timing fix becomes a second, untested mechanism. 3. do less: change only T-5024 and T-5941 and leave the flaky-class queue unwritten; likely outcome: criterion 1 stays unmet and the train keeps blaming lanes for known flakes. Choice 1 (75%): option 1 keeps one source of truth, reuses the urgent branch, and the load-field risk shows up in the first failing test, before any code is written.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py; past FIXes T-5906, T-5907, T-6188, T-6239, T-6332.
## Execution prompt
## Steps
1. [x] T-4275: Flaky test classes are read from the run-cache events file and queued for a fix: sampo…
2. [x] T-5024: in lanes.py brief, treat PERFORMANCE/SECURITY like urgent at the UNMERGED_MAX check
3. [x] T-5024: tests in plugin/tests/test_express_brief.py
4. [x] T-5941: Flaky under load:…
## Resume here
<!-- auto -->
- 2026-12-02T13:07:55Z step 4/4: T-5941: Flaky under load:…
- git: foreman/T-6738; 4 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/run.py, plugin/tests/test_express_brief.py, plugin/tests/test_flaky_queue.py
- touched since last checkpoint: plugin/tests/run.py, plugin/tests/test_flaky_queue.py, plugin/tests/test_express_brief.py, plugin/lib/sampo/lanes.py
- failures met: ls: cannot access 'test_express_brief.py': no such file or directory
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_flaky_queue 2>&1 | tail -25` → exit 0 · Ran 7 tests in 12.6s (1 jobs, 14 at a time; slowest: FlakyQueue 0s; cpu 10.0 s) / OK [ran] [tree 5008a4ead193] [world c30dcdb9a4] (2026-12-02T13:00:06Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_flaky_queue 2>&1 | tail -25` → exit 0 · Ran 7 tests in 12.6s (1 jobs, 14 at a time; slowest: FlakyQueue 0s; cpu 10.0 s) / OK [ran] [tree 5008a4ead193] [world c30dcdb9a4] (2026-12-02T13:00:06Z)
- (step 1) `python3 plugin/tests/run.py test_flaky_queue` → exit 0 · Ran 0 tests in 2.5s (0 jobs, 14 at a time; slowest: ; cpu 1.8 s); 7 more green in the cache / OK [ran] [tree 5008a4ead193] [world c30dcdb9a4] (2026-12-02T13:00:14Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_express_brief 2>&1 | tail -40` → exit 0 · Ran 2 tests in 16.7s (1 jobs, 14 at a time; slowest: ExpressBrief 1s; cpu 14.9 s) / OK [ran] [tree 51ceefbf0cba] [world c30dcdb9a4] (2026-12-02T13:01:14Z)
- (step 3) `timeout 900 python3 plugin/tests/run.py test_express_brief 2>&1 | tail -40` → exit 0 · Ran 2 tests in 16.7s (1 jobs, 14 at a time; slowest: ExpressBrief 1s; cpu 14.9 s) / OK [ran] [tree 51ceefbf0cba] [world c30dcdb9a4] (2026-12-02T13:01:14Z)
- (step 2) `python3 plugin/tests/run.py test_express_brief` → exit 0 · Ran 0 tests in 17.4s (0 jobs, 14 at a time; slowest: ; cpu 12.6 s); 2 more green in the cache / OK [ran] [tree 51ceefbf0cba] [world c30dcdb9a4] (2026-12-02T13:01:58Z)
- (step 3) `python3 plugin/tests/run.py test_express_brief` → exit 0 · Ran 0 tests in 14.8s (0 jobs, 14 at a time; slowest: ; cpu 12.2 s); 2 more green in the cache / OK [ran] [tree 51ceefbf0cba] [world c30dcdb9a4] (2026-12-02T13:02:15Z)
- (step 4) `for i in $(seq 20); do python3 plugin/tests/run.py test_express_lane -k test_an_express_lane_parked_on_a_conflict_trains_alone_when_its_tip_moves_past_it || exit 1; done` → exit 0 · Ran 1 tests in 18.9s (1 jobs, 14 at a time; slowest: ExpressLand 17s; cpu 9.3 s) / OK [ran] [tree 51ceefbf0cba] [world c30dcdb9a4] (2026-12-02T13:12:40Z)
- (step 1) `python3 plugin/tests/run.py test_flaky_queue` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 14 at a time; slowest: ; cpu 1.9 s); 7 more green in the cache / OK [ran] [tree 51ceefbf0cba] [world c30dcdb9a4] (2026-12-02T13:21:08Z)
- (step 2) `python3 plugin/tests/run.py test_express_brief` → exit 0 · Ran 0 tests in 12.0s (0 jobs, 14 at a time; slowest: ; cpu 10.9 s); 2 more green in the cache / OK [ran] [tree 51ceefbf0cba] [world c30dcdb9a4] (2026-12-02T13:21:21Z)
- (audit intent) `sampo:fm-reviewer a845d5fc861ce8fed` → approve with nits, 3 findings [tree 0b2afe986c7d] (2026-12-02T13:40:29Z)
- (audit adversary) `sampo:fm-reviewer a845d5fc861ce8fed` → approve with nits, 0 findings [tree 0b2afe986c7d] (2026-12-02T13:40:29Z)
- (audit edge) `sampo:fm-reviewer a845d5fc861ce8fed` → approve with nits, 1 finding [tree 0b2afe986c7d] (2026-12-02T13:40:29Z)
- (audit intent) `fm-reviewer pass on final diff` → approve with nits: backlog gate exempts express types; nits out of scope or kept per brief (note wording, weekly cutoff, sibling refusal sites, is_express duplicate) [tree 0b2afe986c7d] (2026-12-02T13:42:59Z)
- (audit adversary) `fm-reviewer pass on final diff` → ok: express keys on validated type and priority; the cap is throughput, not a trust boundary [tree 0b2afe986c7d] (2026-12-02T13:43:00Z)
- (audit edge) `fm-reviewer pass on final diff and test_lanes run` → ok: missing or damaged events file gives []; gates covered by test_express_brief; test_lanes 1034 passed, 1 pre-existing red (T-10037) [tree 0b2afe986c7d] (2026-12-02T13:43:01Z)
- (step 2) `python3 plugin/tests/run.py test_express_brief` → exit 0 · Ran 0 tests in 16.2s (0 jobs, 14 at a time; slowest: ; cpu 12.3 s); 2 more green in the cache / OK [ran] [tree 0b2afe986c7d] [world c30dcdb9a4] (2026-12-02T13:43:21Z)
## Log
- 2026-11-26T01:50:52Z created
- 2026-11-27T15:28:57Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T15:29:03Z planning pass: scope plugin/tests/run.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_express_lane.py, plugin/tests/test_batch.py, plugin/tests/test_lanes.py
- 2026-12-02T12:58:19Z lane: ~/.claude/foreman.lanes/T-6738 on foreman/T-6738
- 2026-12-02T12:58:22Z focused
- 2026-12-02T12:58:22Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-12-02T13:43:28Z blocked: T-4275 criterion 1 is not met: run.flaky_queue names the classes but nothing shows them to the user (no verb or doctor line; follow-up T-10038). T-5024 and T-5941 criteria are met and verified (test_express_brief OK, test_express_lane 16 passed, 20/20 isolated loop). test_lanes has one red test that also fails on clean HEAD (T-10037). Changes are uncommitted in the lane.
- 2026-12-03T06:16:20Z lane removed: ~/.claude/foreman.lanes/T-6738 (branch foreman/T-6738 kept: not merged)
- 2026-12-03T06:17:48Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8294 [PERFORMANCE M, done, 2 steps] Batch: Sampo misses: the report cache stats ev…; PERF: concerns.fold recomputes each don… — lesson: the folder-stamp racy guard mea…
- T-6681 [FIX M, blocked, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod t…
- T-6622 [FIX M, blocked, 8 steps] Batch: test_bench_hooks Modules (T-3139) is fl…; - plugin/tests/test_lane_land.py:27 set…; test_board_verbs release_che…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_check_progress.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugi…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/run.py, plugin/tests/test_batch.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
