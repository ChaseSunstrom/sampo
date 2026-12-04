---
id: T-5771
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/drill.py, plugin/lib/sampo/night.py, plugin/tests/test_drill.py]
depends_on: []
source: user
created: 2026-11-22T08:17:47Z
updated: 2026-11-27T23:31:02Z
builder_model: haiku
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T08:29:21Z
plan0_scope: []
pilot_for: 2026-11-22T09:09:39Z
review_tree: 68a4eb8db602
lane_stop_tip: 68c8f2c56ce253612f60c2c17f1e5035af163562
pilot_kind: resolve
resolves: [merge_conflict@2026-11-22T18:07:47Z, merge_conflict@2026-11-22T18:08:25Z]
resolve_reported: cap
recoveries: [merge_conflict@2026-11-22T18:58:30Z, run_unfinished@2026-11-27T22:47:52Z]
plan_verify: [python3 -m pytest -q plugin/tests/test_drill.py, python3 -m pytest -q plugin/tests/test_night.py]
lane_branch: foreman/T-5771
base: 609876433e8e71cfc03ba0dc2c0469bae5aea179
base_tree: 443466d01b85c13649dfcb5e540371cf8511714e
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T23:10:00Z
changes_asked_tree: 68a4eb8db602
ptier: normal
ptier_why: claimed M; 10 files; 579 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/drill.py, 2 left out
verified: strong
unproven: [docs]
deferred_to: T-7512
deferred_tree: 68a4eb8db602
reviewed_tip: 88df179549f870345d60d32cca1c64144d771510
accepted_tip: 88df179549f870345d60d32cca1c64144d771510
accepted_at: 1795821075.9
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-27T23:30:58Z
resume_why: the land parked the lane: red_after_merge
builder_returned: 2026-11-27T23:09:14Z
returned_tip: 957f7460f8742165582dfbc55fb2b33673fa6ac5
pilot_tip: 88df179549f870345d60d32cca1c64144d771510
pilot_code: d718e1a88781
pilot_ok: [adversary:957f7460f8742165582dfbc55fb2b33673fa6ac5, edge:957f7460f8742165582dfbc55fb2b33673fa6ac5]
---
# The no-lead drill. Each night, one real queued S task runs end to end with the lead's…
## Raw request
> FEATURE: The no-lead drill. Each night, one real queued S task runs end to end with the lead's tool calls forbidden: headless `sampo run`, pilot review, land, close. Every place it had to stop for the lead is filed as a task tagged no-lead, and `sampo status` shows the count, so the remaining lead dependence is a number that falls.
> CONTEXT: the user 2026-11-22 02:15: "I want everything to be super super cheap, fast, efficient, smarter, etc. you can do brainstorms for all of these, and then implement as much as possible within the next 10 hours, without getting stuck in analysis paralysis and micro optimizations instead of genuine useful things and the rest of the queue and cards and skills and moons". At 02:20: "I genuinely want to be shocked and surprised when I wake up with how much better everything is". Brainstorm research/brainstorm-20261122-005149 (T-5719, 259 ideas). The strongest clusters are: take the lead out of the chore loop; risk-scaled ceremony; one spawn chokepoint; a compact lead context; local models first; a no-lead drill. Measured: the lead's turns cap throughput near 125 lanes a day, and each lane costs ~256 core-minutes.
## Interpretation
Reading 1: a nightly drill runs one real queued S task end to end with the lead forbidden (headless sampo run, pilot, land, close). Each stop that needed the lead is filed as a no-lead task, so lead dependence becomes a falling count. Reading 2: a synthetic exam task in a throwaway repo. Chosen: Reading 1, because a real task meets the real gates, and a throwaway repo hides the gaps the lead fills.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo drill no-lead runs one S task with SAMPO_NO_LEAD=1, each lead-needing point records a no-lead stop and files a deduped task, and status shows the count — verify with `python3 plugin/tests/run.py test_drill -k no_lead`
## Non-goals
## Approach (options → choice → why)
1) use what exists: `sampo run` headless works the queue, and night.py schedules jobs. Outcome: the parts exist. Fails because nothing forbids the lead or records where the run waited for it. 2) do less: count lead turns per lane from the ledger. Outcome: a number. Fails because it doesn't say which step needed the lead. 3) a night job `sampo drill no-lead` that picks one ready S task. It runs `sampo run --task ID` headless with SAMPO_NO_LEAD=1. With that set, every point that would ask the lead (an ask, a refusal naming a lead verb, a wait for an accept) records a no-lead stop with its reason instead, and the run moves on or ends. Each distinct stop is filed as a task tagged no-lead (deduped by reason), and `sampo status` shows open no-lead stops. Outcome: a nightly falling count and a task per gap. Fails if the task can't finish headless at all; that stop is itself the finding. Choice 3 (80%): real gates, one task a night, every gap filed.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/tests/test_night.py, docs/map/files-lib-4.md, plugin/lib/sampo/long.py, MASTER.md.
## Execution prompt
## Steps
1. [x] Write red tests with a stub run for the stop recording and dedup
2. [x] Add the drill verb, the SAMPO_NO_LEAD stop points and the night job
3. [x] Add the status line, docs/map and MASTER.md
## Resume here
<!-- auto -->
- 2026-11-27T22:56:26Z steps 3/3 done
- git: foreman/T-5771; 0 uncommitted
## Docs impact
MASTER.md, docs/map/files-lib-5.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_drill -k no_lead` → ✗ exit 1 · Ran 11 tests in 8.9s (1 jobs, 16 at a time; slowest: NoLead 2s; cpu 5.0 s) / FAILED (1 classes: test_drill.NoLead) [ran] [tree a70b0781f1ea] [world c30dcdb9a4] (2026-11-22T08:32:25Z)
- (ac 1) `python3 plugin/tests/run.py test_drill -k no_lead` → exit 0 · Ran 11 tests in 20.7s (1 jobs, 16 at a time; slowest: NoLead 2s; cpu 2.0 s; waited 17 s of 21 s wall for a slot (80%), 17 s summed over jobs) / OK [ran] [tree 7ec4e5eadd68] [world c30dcdb9a4] (2026-11-22T08:35:13Z)
- (step 2) `python3 plugin/tests/run.py test_drill -k no_lead` → exit 0 · Ran 11 tests in 21.4s (1 jobs, 16 at a time; slowest: NoLead 2s; cpu 2.0 s; waited 18 s of 21 s wall for a slot (83%), 18 s summed over jobs) / OK [ran] [tree 18ef10853b0b] [world c30dcdb9a4] [rewound] (2026-11-22T08:37:36Z)
- (step 3) `python3 plugin/tests/run.py test_drill -k no_lead` → exit 0 · Ran 11 tests in 8.3s (1 jobs, 16 at a time; slowest: NoLead 1s; cpu 1.9 s; waited 5 s of 8 s wall for a slot (65%), 5 s summed over jobs) / OK [ran] [tree a1840b6df0f7] [world c30dcdb9a4] [rewound] (2026-11-22T08:39:39Z)
- (ac 1) `python3 plugin/tests/run.py test_drill -k no_lead 2>&1 | grep -v "^ File\|^ " | tail -50` → ✗ exit 1 · Ran 22 tests in 7.9s (1 jobs, 16 at a time; slowest: NoLead 3s; cpu 2.5 s) / FAILED (1 classes: test_drill.NoLead) [ran] [tree 05c6d18550d1] [world c30dcdb9a4] (2026-11-22T08:56:19Z)
- (ac 1) `python3 plugin/tests/run.py test_drill -k no_lead 2>&1 | grep -v "^ File\|^ " | tail -40` → ✗ exit 1 · Ran 22 tests in 31.0s (1 jobs, 16 at a time; slowest: NoLead 4s; cpu 2.8 s; waited 21 s of 31 s wall for a slot (69%), 21 s summed over jobs) / FAILED (1 classes: test_drill.NoLead) [ran] [tree 9a25e0a465d4] [world c30dcdb9a4] (2026-11-22T08:59:55Z)
- (ac 1) `python3 plugin/tests/run.py test_drill -k no_lead 2>&1 | grep -v "^ File\|^ " | tail -30` → exit 0 · Ran 22 tests in 24.6s (1 jobs, 16 at a time; slowest: NoLead 4s; cpu 2.6 s; waited 19 s of 25 s wall for a slot (77%), 19 s summed over jobs) / OK [ran] [tree dc9c911e614e] [world c30dcdb9a4] (2026-11-22T09:01:06Z)
- (step 2) `python3 plugin/tests/run.py test_drill -k no_lead` → exit 0 · Ran 22 tests in 13.5s (1 jobs, 16 at a time; slowest: NoLead 4s; cpu 2.6 s; waited 8 s of 13 s wall for a slot (58%), 8 s summed over jobs) / OK [ran] [tree dc9c911e614e] [world c30dcdb9a4] [rewound] (2026-11-22T09:01:53Z)
- (step 3) `python3 plugin/tests/run.py test_drill -k no_lead` → exit 0 · Ran 22 tests in 7.4s (1 jobs, 16 at a time; slowest: NoLead 5s; cpu 2.6 s) / OK [ran] [tree 84d1d8fe7d3c] [world c30dcdb9a4] [rewound] (2026-11-22T09:09:10Z)
- (audit intent) `round-2 lead read of 0a16262e9 against the round-1 findings` → the no-lead drill verifies outcomes: a queued land is 'landed, close unverified' and rechecked next run; one task per blocked run [tree 84d1d8fe7d3c] (2026-11-22T09:10:10Z)
- (audit adversary) `reason text read` → defanged and collapsed to one line before filing; lead-only refusals flagged on PolicyError, regex as fallback [tree 84d1d8fe7d3c] (2026-11-22T09:10:10Z)
- (audit edge) `builder ran test_drill -k no_lead (22), test_drill and test_night (123), test_serve -k task_works` → same-prefix gaps stay distinct (hash of point+reason); a returning closed gap refiled with #N [tree 84d1d8fe7d3c] (2026-11-22T09:10:10Z)
- (audit operator) `deadline read` → both stages share one 150-minute deadline; a timeout kills the process group; night's queue skips the drill's task [tree 84d1d8fe7d3c] (2026-11-22T09:10:10Z)
- (audit maintainer) `docs line unfused (MapShards green)` → setsid escape from killpg noted; stub-tested [tree 84d1d8fe7d3c] (2026-11-22T09:10:11Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_drill -k no_lead 2>&1 | grep -v "^ File\|^ " | tail -40` → exit 0 · Ran 22 tests in 9.8s (1 jobs, 8 at a time; slowest: NoLead 4s; cpu 7.2 s) / OK [ran] [tree ecac3eba2725] [world c30dcdb9a4] (2026-11-27T20:18:14Z)
- (step 2) `python3 plugin/tests/run.py test_drill -k no_lead` → exit 0 · Ran 22 tests in 6.9s (1 jobs, 8 at a time; slowest: NoLead 5s; cpu 3.0 s) / OK [ran] [tree ecac3eba2725] [world c30dcdb9a4] (2026-11-27T20:19:32Z)
- (step 3) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 24 tests in 21.5s (20 jobs, 8 at a time; slowest: Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 6s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 6s, NightTimers 4s; cpu 34.2 s); 64 more green in the cache / OK [ran] [tree ecac3eba2725] [world c30dcdb9a4] (2026-11-27T20:19:57Z)
- (step 1) `python3 plugin/tests/run.py test_drill` → exit 0 · Ran 15 tests in 22.6s (9 jobs, 8 at a time; slowest: Drill.test_a_dropped_ledger_class_passes_a_reader_that_names_it_and_fails_one_that_prints_a_zero 7s, Drill.test_every_kind_at_once_still_passes 5s, RestoreDrill 4s; cpu 28.1 s); 23 more green in the cache / OK [ran] [tree ecac3eba2725] [world c30dcdb9a4] (2026-11-27T20:20:21Z)
- (audit intent) `fm-reviewer pass T-5771-review: --task refused unless an open S task` → two MEDIUM fixed with tests; criterion covered [tree 7cbad6e24cea] (2026-11-27T20:24:58Z)
- (audit edge) `fm-reviewer pass T-5771-review: stage double-filing fixed; ledger_tail cleared (kinds filter)` → one fix test-first, 24 drill tests green [tree 7cbad6e24cea] (2026-11-27T20:24:59Z)
- (audit adversary) `fm-reviewer pass T-5771-review: HIGH deadline escape captured as T-7460` → HIGH not fixed here: captured across the sibling runners [tree 7cbad6e24cea] (2026-11-27T20:24:59Z)
- (step 2) `python3 plugin/tests/run.py test_drill -k no_lead` → exit 0 · Ran 24 tests in 4.7s (1 jobs, 8 at a time; slowest: NoLead 3s; cpu 3.0 s) / OK [ran] [tree 7cbad6e24cea] [world c30dcdb9a4] (2026-11-27T20:25:10Z)
- (step 3) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 40 tests in 44.7s (21 jobs, 8 at a time; slowest: Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 5s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 5s, NightInstall 3s; cpu 36.3 s; waited 29 s of 45 s wall for a slot (66%), 122 s summed over jobs); 48 more green in the cache / OK [ran] [tree 7cbad6e24cea] [world c30dcdb9a4] (2026-11-27T20:25:56Z)
- (step 1) `python3 plugin/tests/run.py test_drill` → exit 0 · Ran 40 tests in 46.5s (11 jobs, 8 at a time; slowest: Drill.test_a_dropped_ledger_class_passes_a_reader_that_names_it_and_fails_one_that_prints_a_zero 6s, NoLead 4s, Drill.test_every_kind_at_once_still_passes 3s; cpu 30.9 s; waited 29 s of 47 s wall for a slot (62%), 121 s summed over jobs) / OK [ran] [tree 7cbad6e24cea] [world c30dcdb9a4] (2026-11-27T20:26:44Z)
- (ac 1) `python3 plugin/tests/run.py test_drill -k no_lead` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T20:25:10Z [ran] [tree 7cbad6e24cea] [world c30dcdb9a4] (2026-11-27T20:27:36Z)
- (audit intent) `fm-reviewer pass T-5771-review (intent, edge, adversary): 2 MEDIUM fixed test-first (stage double-filing, --task tier/status); HIGH deadline escape captured T-7460; LOW captured T-7461; criterion test_drill -k no_lead 24 green, test_drill 40, test_night 40-88 green, test_serve task_works green` → --task must be an open S task, refused otherwise; the merged drill verb, status count and night job match the brief [tree 7cbad6e24cea] (2026-11-27T20:27:36Z)
- (audit edge) `fm-reviewer pass T-5771-review (intent, edge, adversary): 2 MEDIUM fixed test-first (stage double-filing, --task tier/status); HIGH deadline escape captured T-7460; LOW captured T-7461; criterion test_drill -k no_lead 24 green, test_drill 40, test_night 40-88 green, test_serve task_works green` → a child stop plus a nonzero exit files one task; ledger_tail kinds filter verified [tree 7cbad6e24cea] (2026-11-27T20:27:36Z)
- (audit adversary) `fm-reviewer pass T-5771-review (intent, edge, adversary): 2 MEDIUM fixed test-first (stage double-filing, --task tier/status); HIGH deadline escape captured T-7460; LOW captured T-7461; criterion test_drill -k no_lead 24 green, test_drill 40, test_night 40-88 green, test_serve task_works green` → deadline kills only the stage group (HIGH, captured as T-7460) [tree 7cbad6e24cea] (2026-11-27T20:27:36Z)
- (audit intent) `fm-reviewer pass T-5771-review (intent, edge, adversary): 2 MEDIUM fixed test-first (stage double-filing, --task tier/status); HIGH deadline escape captured T-7460; LOW captured T-7461; criterion test_drill -k no_lead 24 green, test_drill 40, test_night 40 green, test_serve task_works green` → --task must be an open S task, refused otherwise; the merged drill verb, status count and night job match the brief [tree 7cbad6e24cea] (2026-11-27T20:28:22Z)
- (audit edge) `fm-reviewer pass T-5771-review (intent, edge, adversary): 2 MEDIUM fixed test-first (stage double-filing, --task tier/status); HIGH deadline escape captured T-7460; LOW captured T-7461; criterion test_drill -k no_lead 24 green, test_drill 40, test_night 40 green, test_serve task_works green` → a child stop plus a nonzero exit files one task; ledger_tail kinds filter verified [tree 7cbad6e24cea] (2026-11-27T20:28:22Z)
- (audit adversary) `fm-reviewer pass T-5771-review (intent, edge, adversary): 2 MEDIUM fixed test-first (stage double-filing, --task tier/status); HIGH deadline escape captured T-7460; LOW captured T-7461; criterion test_drill -k no_lead 24 green, test_drill 40, test_night 40 green, test_serve task_works green` → deadline kills only the stage group (HIGH, captured as T-7460) [tree 7cbad6e24cea] (2026-11-27T20:28:22Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0ddae908bcd7] (2026-11-27T20:41:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0ddae908bcd7] (2026-11-27T20:41:48Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 503aec86b4eb] (2026-11-27T20:43:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 503aec86b4eb] (2026-11-27T20:43:11Z)
- (audit adversary) `fm audit run (findings deferred to T-7465)` → ok [tree 503aec86b4eb] (2026-11-27T20:43:12Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.3 s) / OK [ran] [tree 62073251d8c4] [world c30dcdb9a4] (2026-11-27T22:52:27Z)
- (step 2) `python3 plugin/tests/run.py test_drill` → exit 0 · Ran 0 tests in 14.5s (0 jobs, 16 at a time; slowest: ; cpu 12.2 s); 41 more green in the cache / OK [ran] [tree 62073251d8c4] [world c30dcdb9a4] (2026-11-27T22:52:42Z)
- (step 3) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 7 tests in 18.9s (7 jobs, 16 at a time; slowest: GuardCases 1s, CliTest 1s, Draft 1s; cpu 15.6 s); 81 more green in the cache / OK [ran] [tree 62073251d8c4] [world c30dcdb9a4] (2026-11-27T22:53:03Z)
- (ac 1) `python3 plugin/tests/run.py test_drill -k no_lead` → exit 0 · Ran 25 tests in 6.3s (1 jobs, 16 at a time; slowest: NoLead 4s; cpu 3.4 s) / OK [ran] [tree 62073251d8c4] [world c30dcdb9a4] (2026-11-27T22:53:10Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 62073251d8c4] (2026-11-27T22:57:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 62073251d8c4] (2026-11-27T22:57:35Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 62073251d8c4] (2026-11-27T22:57:35Z)
- `python3 plugin/tests/run.py test_drill test_killguard test_run test_night` → exit 0 · Ran 324 tests in 250.6s (178 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 34s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 17s, ClosureReuse.test_only_the_land_skips_on_a_full_run_the_ship_and_the_verify_without_its_switch_run_every_class 12s; cpu 457.0 s; waited 217 s of 251 s wall for a slot (87%), 2801 s summed over jobs; left free slots to others: a priority run 36 s of 251 s wall); 341 more green in the cache / OK [ran] [tree 6f5cffb7c06d] [world c30dcdb9a4] (2026-11-27T23:07:06Z)
- (audit intent) `fm-reviewer pass T-5771-review, three lenses; its HIGH (raw killpg, drill and shadow) and its MEDIUM (ready_s without p.root) fixed and re-run green; the rest captured as T-7503..T-7507` → the NO_LEAD switch fixes the red repo-shape EnvClassified; the drill's criterion holds (test_drill -k no_lead 25 OK) [tree 6f5cffb7c06d] (2026-11-27T23:07:06Z)
- (audit adversary) `fm-reviewer pass T-5771-review, three lenses; its HIGH (raw killpg, drill and shadow) and its MEDIUM (ready_s without p.root) fixed and re-run green; the rest captured as T-7503..T-7507` → raw os.killpg swapped for killsafe.killpg in drill.py and shadow.py; test_killguard TheShape green; killsafe refuses a pid the process did not start [tree 6f5cffb7c06d] (2026-11-27T23:07:06Z)
- (audit edge) `fm-reviewer pass T-5771-review, three lenses; its HIGH (raw killpg, drill and shadow) and its MEDIUM (ready_s without p.root) fixed and re-run green; the rest captured as T-7503..T-7507` → ready_s now judges waits_on_user with p.root like serve.py; nightly re-run of a stuck task and hex-token dedupe captured as T-7504 and T-7505 [tree 6f5cffb7c06d] (2026-11-27T23:07:06Z)
- `python3 plugin/tests/run.py test_drill test_killguard test_run test_night` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T23:07:06Z [ran] [tree 6f5cffb7c06d] [world c30dcdb9a4] (2026-11-27T23:08:09Z)
- (audit intent) `fm-reviewer pass T-5771-review, three lenses; its HIGH (raw killpg, drill and shadow) and its MEDIUM (ready_s without p.root) fixed and re-run green; the rest captured as T-7503..T-7507` → the NO_LEAD switch fixes the red repo-shape EnvClassified; the drill's criterion holds (test_drill -k no_lead 25 OK) [tree 6f5cffb7c06d] (2026-11-27T23:08:09Z)
- (audit adversary) `fm-reviewer pass T-5771-review, three lenses; its HIGH (raw killpg, drill and shadow) and its MEDIUM (ready_s without p.root) fixed and re-run green; the rest captured as T-7503..T-7507` → raw os.killpg swapped for killsafe.killpg in drill.py and shadow.py; test_killguard TheShape green [tree 6f5cffb7c06d] (2026-11-27T23:08:09Z)
- (audit edge) `fm-reviewer pass T-5771-review, three lenses; its HIGH (raw killpg, drill and shadow) and its MEDIUM (ready_s without p.root) fixed and re-run green; the rest captured as T-7503..T-7507` → ready_s judges waits_on_user with p.root like serve.py; nightly re-run of a stuck task and hex-token dedupe captured as T-7504 and T-7505 [tree 6f5cffb7c06d] (2026-11-27T23:08:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6f5cffb7c06d] (2026-11-27T23:09:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6f5cffb7c06d] (2026-11-27T23:09:49Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 6f5cffb7c06d] (2026-11-27T23:10:00Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 6f5cffb7c06d] (2026-11-27T23:10:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 68a4eb8db602] (2026-11-27T23:11:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 68a4eb8db602] (2026-11-27T23:11:11Z)
- (audit intent) `fm audit run (findings deferred to T-7512)` → ok [tree 68a4eb8db602] (2026-11-27T23:11:11Z)
## Log
- 2026-11-22T08:17:47Z created
- 2026-11-22T08:19:36Z steer (the user 2026-11-22 02:30): "everything shouldn't be specific to Claude code but all of sampo". The headless agent is a models.py profile (the Claude CLI, or sampo code with a local model), not a hard-coded claude -p, so it works in every Sampo harness.
- 2026-11-22T08:24:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5771.builder.md
- 2026-11-22T08:29:21Z focused
- 2026-11-22T08:29:21Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T08:40:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T09:09:40Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T17:58:47Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py
- 2026-11-22T18:09:04Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:58:30Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aa4b23622d94274ba removed, work kept on worktree-agent-aa4b23622d94274ba — recovery 1 of 2: merge conflict
- 2026-11-27T11:52:52Z planning pass: scope plugin/lib/sampo/drill.py, plugin/lib/sampo/night.py, plugin/tests/test_drill.py
- 2026-11-27T20:17:01Z lane: ~/.claude/foreman.lanes/T-5771 on foreman/T-5771
- 2026-11-27T20:17:03Z focused
- 2026-11-27T20:17:15Z rewind: the working files (tree f11087c156cc) are back to before the proof of step(s) 2, 3: reopened, their proofs kept as rewound
- 2026-11-27T20:20:31Z scope: the merge of the review-round tip 0a16262e9 onto current main touched cli.py (focus refusals carry lead_only, the drill verb and the refusal hook), core.py, serve.py (the drill's task-only run), MASTER.md and docs/map/files-lib-5.md (the drill line), and the matching test_night/test_serve tests; each is part of the no-lead drill
- 2026-11-27T20:27:20Z follow-ups settled: f-b3ed02cd x
- 2026-11-27T20:28:35Z affected tests waived: sampo run worker: the affected set (217 of 740 test files) is run by the lane merge's gates, which sampo run executes once; the linked tests were run here: test_drill -k no_lead (24), test_drill (40),
- 2026-11-27T20:28:53Z done
- 2026-11-27T20:29:14Z committed 48ac351ed (1 file)
- 2026-11-27T20:39:54Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T20:53:07Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-27T20:55:31Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-27T22:49:20Z scope widened to plugin/tests/run.py: the EnvClassified test that the shape bisection runs fails on NO_LEAD (SAMPO_NO_LEAD) until it is an operator switch; this is the red_after_merge cause
- 2026-11-27T22:53:43Z scope: plugin/tests/run.py is the one file beyond the drill's scope; it registers NO_LEAD as an operator switch, the cause of the red_after_merge (the EnvClassified test fails on SAMPO_NO_LEAD without it)
- 2026-11-27T23:01:06Z scope: plugin/lib/sampo/shadow.py: its one raw os.killpg is the guard test's second red (test_killguard TheShape); the same killsafe.killpg swap as drill.py
- 2026-11-27T23:02:29Z follow-ups settled: f-7d2aeed3 captured T-7504
- 2026-11-27T23:02:29Z follow-ups settled: f-4aadc6be captured T-7505
- 2026-11-27T23:02:29Z follow-ups settled: f-b0fa4d25 captured T-7506
- 2026-11-27T23:02:29Z follow-ups settled: f-d23acb59 captured T-7507
- 2026-11-27T23:08:31Z affected tests waived: the affected set is 663 of 740 test files, too many for a close; a run's lane gates run once at its land (train), so the full gate covers this tree
- 2026-11-27T23:08:47Z done
- 2026-11-27T23:09:14Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T23:30:58Z merged foreman/T-5771 in merge train
- 2026-11-27T23:31:02Z lane removed: ~/.claude/foreman.lanes/T-5771 (branch foreman/T-5771 kept: not merged)
## Follow-ups captured
- [x] CLEAN: CLEAN: the no-lead drill dedupes gaps by the whole normalized reason, so a random token in a reason defeats dedupe; key on the stage and the first stable line. And child_stops reads the whole ledger, so a concurrent drill's stops can suppr… (f-b3ed02cd folded) — whole text: audits/T-5771.finding-b3ed02cd.md
- [captured T-7504] FIX: FIX: no-lead drill: a night re-runs a stuck S task every night (one headless session each) because ready_s never skips a task that already has an open no-lead stop; skip it or cap the retries (T-5771 review, MEDIUM, confirmed) (f-7d2aeed3 folded)
- [captured T-7505] FIX: FIX: no-lead drill dedupe: _norm_reason masks digits only, so hex or tmp tokens split one gap into many keys; mask hex ids and path tokens too (T-5771 review, MEDIUM, plausible) (f-4aadc6be folded)
- [captured T-7506] FIX: FIX: sampo drill no-lead --task <closed id> exits 0 with ok false; return non-zero (T-5771 review, LOW, confirmed) (f-b0fa4d25 folded)
- [captured T-7507] CLEAN: CLEAN: no-lead drill tests use only stub runners; add one test that runs a real sampo run child through a fake FM_BIN (T-5771 review, LOW, plausible) (f-d23acb59 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5766 [FEATURE M, planned, 3 steps] The lane pilot clears conflicts and stops headlessly. For a lane the land parked for a…
- T-5770 [FEATURE M, planned, 3 steps] Local models first for review chores. The pilot's low-risk lens and the capture…
- T-5767 [PERFORMANCE L, planned, 4 steps] Risk-scaled review depth. `sampo audit prep` and the lane pilot pick the lenses and…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: sampo drill no-lead runs one real queued S task headless under SAMPO_NO_LEAD=1, files each point that needed the lead as a deduped no-lead task, runs nightly, and sampo status counts the open stops (T-5771).
TITLE: The no-lead drill (T-5771)
LESSON: A dependence you want to shrink must be a number the status line shows; record each stop where it happens and dedupe by a masked title so a rerun does not inflate it.
NUMBERS: none: a new drill verb, no measured metric moved
DOCS: MASTER.md, docs/map/files-lib-5.md
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/night.py; re-ground the plan against them before editing
## Measurements
none: a new drill verb, no measured metric moved
## Lessons
- A review-round tip that predates main can be ported by merging it: resolve the conflicts by taking main's code and re-applying the new markers, then re-run the tests the old tip proved
- A dependence you want to shrink must be a number the status line shows; record each stop where it happens and dedupe by a masked title so a rerun does not inflate it.
## Files touched
- MASTER.md
- docs/map/files-lib-5.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/drill.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_drill.py
- plugin/tests/test_night.py
- plugin/tests/test_serve.py
- CHANGELOG.md
- plugin/tests/run.py
- plugin/lib/sampo/shadow.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
