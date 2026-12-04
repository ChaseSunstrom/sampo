---
id: T-3929
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/moonscale.py, plugin/lib/sampo/night.py, plugin/lib/sampo/rune.py, plugin/tests/test_kalevala.py, plugin/tests/test_moons_scale.py, plugin/tests/test_night.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-08T15:44:23Z
updated: 2026-11-09T07:45:27Z
builder_model: haiku
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T16:24:46Z
plan0_scope: []
builder_returned: 2026-11-08T17:43:15Z
group: exam spend reservations and bench stops
recoveries: [red_after_merge@2026-11-09T06:23:20Z]
base: 09350a0dc3ba37658ae2b43eca545f7e9a84ecbf
base_tree: 375d80a23e4575f71661521baeffe0f9dc87bc57
verified: strong
lane_stop: merged 2026-11-09T07:40:44Z
lane_verified: 6ad755a89167e2b7c88ca6518cfbd0f2d573c6c8
---
# The night's local model bench hasn't run since at least 2026-11-06: two stop rules end the night before it. With a $0 limit the spend stop (night_usd >= limit) fires on the first job even though every job is free, and the 'moons grow'/'moons funnel' busy refusals (another funnel holds the moons store) count as failures, so the 2-failures breaker fires
## Raw request
> The night's local model bench hasn't run since at least 2026-11-06: two stop rules end the night before it. With a $0 limit the spend stop (night_usd >= limit) fires on the first job even though every job is free, and the 'moons grow'/'moons funnel' busy refusals (another funnel holds the moons store) count as failures, so the 2-failures breaker fires
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a night whose limit is $0 runs every free (est 0) job and skips only paid ones; a busy refusal (moonscale.Busy) exits with its own code that the night logs as busy and never counts toward the 2-failures breaker; the model bench runs when the jobs before it were busy or free — verify with `python3 plugin/tests/run.py test_night`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_night.py: $0 limit with free jobs runs them all; two busy exits in a row don't trip the breaker; two real failures still do
2. [x] night.py run loop: the spend stop applies to jobs with usd > 0 (or spend strictly over the limit); moons grow/funnel exit 75 on Busy; the night treats 75 as busy (logged, not a failure)
3. [x] sampo check --affected and commit
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_night` → ✗ exit 1 · Ran 57 tests in 151.8s (17 jobs, 16 at a time; slowest: Night 10s, NightGuards 3s, NightInstall 3s; cpu 26.7 s); 8 more green in the cache / FAILED (1 classes: test_night.NightStops) [ran] [tree fa0d13cc388d] [world 3c28630d6b] (2026-11-08T16:28:41Z)
- (step 2) `python3 plugin/tests/run.py test_night` → ✗ exit 1 · Ran 55 tests in 116.9s (22 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 4s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 3s, Nig [ran] [tree f683e1c3ddf5] [world 3c28630d6b] (2026-11-08T16:31:05Z)
- (step 2) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 49 tests in 378.9s (20 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 4s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 3s, Nig [ran] [tree 5b13d0ab1bec] [world 3c28630d6b] (2026-11-08T16:37:41Z)
- (step 2) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 49 tests in 382.8s (20 jobs, 16 at a time; slowest: NightInstall 3s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 3s, Night.test_a_night_runs_its_jobs_and_the_diges [ran] [tree 5b13d0ab1bec] [world 3c28630d6b] (2026-11-08T16:37:44Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_night` → exit 0 · Ran 21 tests in 131.0s (6 jobs, 16 at a time; slowest: NightTick 1s, GuardCases 0s, Draft 0s; cpu 8.1 s); 37 more green in the cache / OK [ran] [tree 5b13d0ab1bec] [world 3c28630d6b] (2026-11-08T16:40:13Z)
- (audit self) `read the diff (night.py run loop, moonscale.BUSY_EXIT, rune grow/funnel exits) against night's plan selection (night.py:604-609 already drops paid jobs over the limit)` → clean: free jobs run at $0, paid ones at the limit skip, busy (75) neither trips nor resets the breaker; real spend past the limit still stops; gap: grow's 75 path has no test (captured by the builder's Noticed) [tree 2e10ced241f2] (2026-11-08T16:40:47Z)
- `python3 plugin/tests/run.py test_night` → exit 0 · Ran 52 tests in 294.4s (15 jobs, 16 at a time; slowest: Night 16s, NightTimers 4s, NightTick 3s; cpu 27.0 s); 17 more green in the cache / OK (start tree + this task's tests) [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:47:41Z)
- `python3 plugin/tests/run.py test_night` → exit 0 · Ran 3 tests in 106.2s (3 jobs, 16 at a time; slowest: GuardCases 0s, Draft 0s, ScoutDrive 0s; cpu 5.4 s); 66 more green in the cache / OK [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:47:41Z)
- (audit intent) `re-read after e0428f0bb: night pays nothing past its limit with free jobs still running, a busy moons store exits 75 and neither trips nor resets the breaker; the train's red (test_kalevala asserted exit 1 for a refused grow) fixed to assert BUSY_EXIT with the message kept; test_kalevala test_breaker test_cost test_night test_rune 164 OK uncached` → pass [tree cb2ac1283a5c] (2026-11-08T17:43:33Z)
- (audit edge) `exit-code readers of 75 grepped (kalevala, rune, night, tests); a busy exit amid real failures; the limit reached mid-run` → pass: real = exits other than BUSY count toward the breaker [tree cb2ac1283a5c] (2026-11-08T17:43:33Z)
- (step 1) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 57 tests in 54.4s (17 jobs, 16 at a time; slowest: Night 10s, NightTimers 3s, NightInstall 2s; cpu 23.9 s); 8 more green in the cache / OK [ran] [tree 685c14627472] [world 3c28630d6b] (2026-11-09T06:28:03Z)
- (ac 1) `python3 plugin/tests/run.py test_night test_kalevala test_moons_scale test_breaker test_cost` → exit 0 · Ran 145 tests in 208.3s (37 jobs, 16 at a time; slowest: KeepGrow 6s, SkillUsage 2s, KalevalaNight 2s; cpu 27.7 s); 145 more green in the cache / OK [ran] [tree 685c14627472] [world 3c28630d6b] (2026-11-09T06:31:32Z)
- `python3 plugin/tests/run.py test_night` → ✗ exit 1 · Ran 49 tests in 109.5s (10 jobs, 16 at a time; slowest: Night 10s, NightInstall 3s, NightTimers 2s; cpu 24.9 s); 40 more green in the cache / FAILED (1 classes: test_night.NightStops) (start tree + this task's tests) [ran] [tree 685c14627472] [world 3c28630d6b] (2026-11-09T06:35:51Z)
- `python3 plugin/tests/run.py test_night` → exit 0 · Ran 15 tests in 147.6s (12 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 3s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 3s, Nig [ran] [tree 685c14627472] [world 3c28630d6b] (2026-11-09T06:35:51Z)
- (ac 1) `python3 plugin/tests/run.py test_night` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:35:51Z [ran] [tree 685c14627472] [world 3c28630d6b] (2026-11-09T06:35:56Z)
- (audit edge) `self: read the night.py, rune.py and moonscale.py diff on today's tree: at a 0 dollar limit a free job (usd 0) still runs and a paid one is skipped once spend reaches the limit; the spend stop ends the night only when real spend passes the limit; grow and funnel refused for a held moons store exit 75 (EX_TEMPFAIL), logged as busy with a dot, and the breaker counts only non-busy exits, so busy runs neither trip nor reset it; red-after-merge on 2026-11-08 (test_breaker, test_cost, test_kalevala) is green on today's build in the lane` → all jobs busy (never trips, night continues), limit 0 with only paid jobs (all skipped, nothing runs), spend exactly at the limit (paid waits, free runs), a funnel verb vs other moon verbs (only funnel and grow return 75) [tree 685c14627472] (2026-11-09T06:35:56Z)
- (audit self) `self: read the night.py, rune.py and moonscale.py diff on today's tree: at a 0 dollar limit a free job (usd 0) still runs and a paid one is skipped once spend reaches the limit; the spend stop ends the night only when real spend passes the limit; grow and funnel refused for a held moons store exit 75 (EX_TEMPFAIL), logged as busy with a dot, and the breaker counts only non-busy exits, so busy runs neither trip nor reset it; red-after-merge on 2026-11-08 (test_breaker, test_cost, test_kalevala) is green on today's build in the lane` → no findings [tree 685c14627472] (2026-11-09T06:35:56Z)
## Log
- 2026-11-08T15:44:23Z created
- 2026-11-08T16:24:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3929.builder.md
- 2026-11-08T16:24:46Z focused
- 2026-11-08T16:24:46Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T16:40:28Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T17:30:59Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 280 affected test module(s), failing test_breaker.Breaker, test_cost.SkillUsage, test_kalevala.KalevalaStep; blamed: bisection, 3 probe(s) of only test_breaker.Breaker, test_cost.SkillUsage, test_kalevala.KalevalaStep
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 4 != 3 : paused: skipped, nothing more logged
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.751s
    
    FAILED (failures=1)
    
      failed class: test_cost.SkillUsage.test_only_real_skills_count_and_a_long_name_is_not_logged
      failed class: test_kalevala.KalevalaStep
      failed class: test_breaker.Breaker
    
    Ran 4714 tests in 286.2s (2749 jobs, 16 at a time; slowest: Rendered 95s, LeanKindGateHookDelay 44s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 44s; cpu 2956.0 s); 2148 more green in the cache
    
    FAILED (3 classes: test_cost.SkillUsage.test_only_real_skills_count_and_a_long_name_is_not_logged, test_kalevala.KalevalaStep, test_breaker.Breaker)
- 2026-11-08T17:43:15Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T19:54:46Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 280 affected test module(s), failing test_breaker.Breaker, test_cost.SkillUsage, test_kalevala.KalevalaStep; blamed: bisection, 3 probe(s) of only test_breaker.Breaker, test_cost.SkillUsage, test_kalevala.KalevalaStep
        ~~~~~~~~~~~…
- 2026-11-09T06:23:20Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ae998d0a6555ec6ff removed, work kept on worktree-agent-ae998d0a6555ec6ff — recovery 1 of 2: red after merge
- 2026-11-09T06:23:48Z lane: ~/.claude/foreman.lanes/T-3929 on foreman/T-3929
- 2026-11-09T06:23:59Z focused
- 2026-11-09T06:26:56Z set scope=['plugin/lib/sampo/moonscale.py', 'plugin/lib/sampo/night.py', 'plugin/lib/sampo/rune.py', 'plugin/tests/test_kalevala.py', 'plugin/tests/test_moons_scale.py', 'plugin/tests/test_night.py', 'CHANGELOG.md']
- 2026-11-09T06:52:25Z done
- 2026-11-09T07:40:44Z merged foreman/T-3929 in merge train
- 2026-11-09T07:40:47Z lane removed: ~/.claude/foreman.lanes/T-3929
- 2026-11-09T07:45:27Z verified: the full suite is green on 49075ce31, which contains 6ad755a89
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3842 [FIX S, planned, 1 steps] FIX: sampo night stops after two failed jobs in a row, and on 2026-11-07 the two were…
- T-2916 [FEATURE M, done, 3 steps] The night shift runs on the local models: sampo night adds zero-dollar moons grow and moons funnel jobs while an own or loopback model …
- T-2865 [FEATURE L, done, 5 steps] Moons at scale: grow the Moons catalogue to 10,000 candidate moons about what Sampo can do for its user, by grid, through a cheap-first…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- similar past tasks were L: consider --tier L
- similar finished tasks took 3–5 steps
## Close fields
CHANGELOG: `sampo night` runs its free jobs at a $0 limit and no longer counts a busy moons store as a failed job (T-3929).
TITLE: sampo night: free jobs run at a $0 limit, busy moons exits 75 and never trip the breaker (T-3929)
LESSON: a stop rule must test what the job costs and what the job's failure means, not only the running total.
NUMBERS: none: the outcome is a boolean (the bench runs or doesn't); the test cases cover it.
## Measurements
none: the outcome is a boolean (the bench runs or doesn't); the test cases cover it.
## Why not caught
no test ran the night loop at a 0 dollar limit or with a busy moons store; test_night now does both
## Lessons
- a stop rule must test what the job costs and what the job's failure means, not only the running total.
## Plan gaps
- failed first: step 1 red tests in plugin/tests/test_night.py: $0 limit with free jobs runs them all; two busy exits in a…
- failed first: step 2 night.py run loop: the spend stop applies to jobs with usd > 0 (or spend strictly over the limit); …
## Files touched
- plugin/lib/sampo/moonscale.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/rune.py
- plugin/tests/test_kalevala.py
- plugin/tests/test_moons_scale.py
- plugin/tests/test_night.py
