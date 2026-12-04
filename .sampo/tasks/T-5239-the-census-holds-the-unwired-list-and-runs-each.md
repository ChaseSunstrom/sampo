---
id: T-5239
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/outcomes.py, plugin/lib/sampo/night.py, plugin/tests/test_census_night.py]
depends_on: [T-5236, T-5016]
source: user
created: 2026-11-19T06:12:51Z
updated: 2026-11-26T03:20:48Z
parent: T-4322
big_key: c3
big_sig: 90c92c92
harness_plan: big
builder_model: haiku
base: 45edb7b7ed2b13afb8ff6c08b3bfdf33dcc22ae7
base_tree: 3cccfe0cddc9ab56dd3e6876a92326a5470b599d
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-25T18:58:42Z
plan0_scope: [plugin/lib/sampo/outcomes.py, plugin/lib/sampo/night.py, plugin/tests/test_census_night.py]
review_tree: 516fac52faf7
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T21:35:41Z
changes_asked_tree: 516fac52faf7
ptier: normal
ptier_why: claimed M; 5 files; 243 changed lines; no linked test for plugin/lib/sampo/night.py, plugin/lib/sampo/outcomes.py
verified: strong
unproven: [docs]
builder_returned: 2026-11-25T19:26:00Z
pilot_tip: 9de492005c4d76a31a6cc3830ede4b8501c20dcb
pilot_code: 39d00cbaae73
pilot_ok: [intent:9de492005c4d76a31a6cc3830ede4b8501c20dcb, adversary:9de492005c4d76a31a6cc3830ede4b8501c20dcb]
pilot_outcome: accepted
reviewed_tip: 9de492005c4d76a31a6cc3830ede4b8501c20dcb
accepted_tip: 9de492005c4d76a31a6cc3830ede4b8501c20dcb
accepted_at: 1795662089.9
lane_stop: merged 2026-11-26T03:20:46Z
---
# The census holds the unwired list and runs each night
## Raw request
> Child c3 of T-4322 (Built means used, done means seen): The census holds the unwired list and runs each night
## Interpretation
T-4322's Design, the interfaces this child touches:
- relies on: T-3934 (done): outcomes.census(p, days) and census_captures, sampo outcomes --census --capture (exists, used, effective over 14 days), doctor.check_outcomes; census_captures already caps at limit=10 and skips a title already on the board (plugin/lib/sampo/outcomes.py census_captures), so c3 extends it; census --capture has never run on its own (no Outcome census capture exists, night.NAMES has no census job)
- note: c3 and c6 share outcomes.py, night.py and doctor.py with lanes T-3951 (outcomes.py +84), T-3265 (night.py +49 -12) and T-5039 (doctor.py +49): additive edits, not rewrites; T-4319 children touch cli.py, not concerns.py
## Assumptions (confidence)
## Acceptance criteria
- [x] census rows include wired functions and verbs, night.jobs runs outcomes --census --capture, captures stay at 10 a run and never repeat a title (a done or dropped capture included), and each run saves census.json with this and the previous unwired count — verify with `python3 plugin/tests/run.py test_census_night`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/tests/test_night.py, plugin/tests/test_outcomes.py, docs/map/files-lib-4.md, plugin/lib/sampo/long.py.
## Execution prompt
## Steps
1. [x] write failing test_census_night on a temp project with a stubbed scan and the local-model probes of night.jobs stubbed (no model call)
2. [x] outcomes.census folds wired rows and saves census.json; night.jobs and NAMES gain the census job
## Resume here
<!-- auto -->
- 2026-11-25T19:15:06Z steps 2/2 done
- git: foreman/T-5239; 5 uncommitted: README.md, plugin/lib/sampo/night.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_night.py, plugin/tests/test_census_night.py
- touched since last checkpoint: plugin/lib/sampo/outcomes.py
## Docs impact
README.md outcomes paragraph: the census lists unwired public functions and verbs, and the night runs it as the census job with census.json.
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_census_night` → exit 0 · Ran 0 tests in 13.8s (0 jobs, 16 at a time; slowest: ; cpu 11.2 s); 5 more green in the cache / OK [ran] [tree 892233e51e3e] [world c30dcdb9a4] (2026-11-25T19:02:51Z)
- (step 1) `python3 plugin/tests/run.py test_census_night` → red as expected (exit 1) · Ran 5 tests in 16.0s (1 jobs, 16 at a time; slowest: CensusNight 1s; cpu 11.8 s) / FAILED (1 classes: test_census_night.CensusNight) [ran] [tree 7fa95a8adbb5] [world c30dcdb9a4] (2026-11-25T19:03:15Z)
- (ac 1) `python3 plugin/tests/run.py test_census_night` → exit 0 · Ran 0 tests in 13.1s (0 jobs, 16 at a time; slowest: ; cpu 11.1 s); 5 more green in the cache / OK [ran] [tree 892233e51e3e] [world c30dcdb9a4] (2026-11-25T19:03:48Z)
- (ac 1) `python3 plugin/tests/run.py test_census_night 2>&1 | tail -40` → ✗ exit 1 · Ran 9 tests in 15.1s (1 jobs, 16 at a time; slowest: CensusNight 1s; cpu 11.9 s) / FAILED (1 classes: test_census_night.CensusNight) [ran] [tree f456116e3199] [world c30dcdb9a4] (2026-11-25T19:16:56Z)
- (ac 1) `python3 plugin/tests/run.py test_census_night 2>&1 | tail -30` → exit 0 · Ran 9 tests in 20.8s (1 jobs, 16 at a time; slowest: CensusNight 1s; cpu 17.6 s) / OK [ran] [tree 171653b3b10b] [world c30dcdb9a4] (2026-11-25T19:17:28Z)
- (ac 1) `python3 plugin/tests/run.py test_night test_census_night test_outcomes test_wired 2>&1 | tail -8` → exit 0 · Ran 106 tests in 82.2s (81 jobs, 16 at a time; slowest: ModelRouter.test_a_cheaper_model_that_keeps_needing_rework_escalates_to_opus 9s, ModelRouter.test_too_few_samples_or_a_small_gap_keeps_sonnet_and_says_so 8s, Survival.test_settling_logs_one_grade_per_task_and_shows_in_digest_and_history 7s; cpu 119.1 s; waited 44 s of 82 s wall for a slot (53%), 490 s summed over jobs); 98 more green in the cache / OK [ran] [tree 8d7db8e9e6e7] [world c30dcdb9a4] (2026-11-25T19:20:21Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_night test_census_night 2>&1 | tail -4` → exit 0 · Ran 95 tests in 10.6s (29 jobs, 16 at a time; slowest: NightTimers 2s, NightInstall 2s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 2s; cpu 22.4 s; waited 7 s of 11 s wall for a slot (65%), 72 s summed over jobs) / OK [ran] [tree 8d7db8e9e6e7] [world c30dcdb9a4] (2026-11-25T19:20:36Z)
- (ac 1) `python3 plugin/tests/run.py test_census_night` → exit 0 · Ran 0 tests in 12.0s (0 jobs, 16 at a time; slowest: ; cpu 10.6 s); 9 more green in the cache / OK [ran] [tree 8d7db8e9e6e7] [world c30dcdb9a4] (2026-11-25T19:20:58Z)
- (ac 1) `python3 plugin/tests/run.py test_census_night` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T19:20:58Z [ran] [tree 8d7db8e9e6e7] [world c30dcdb9a4] (2026-11-25T19:21:43Z)
- (audit intent) `fresh-eyes review (sampo:fm-reviewer): five findings checked against the code and fixed: census job gated to Sampo's home project; partial scan (any skipped module) gives no unwired rows; census.json written only by a capture run; captures take turns across kinds and dedupe by kind and name; unwired key renamed. test_census_night 9/9 green with the cache off; test_night, test_outcomes, test_wired green` → criterion holds: rows carry the unwired functions and verbs; night runs outcomes --census --capture at home only; captures cap at 10 and never repeat a title, archived included; census.json keeps this and the previous unwired count [tree 8d7db8e9e6e7] (2026-11-25T19:21:43Z)
- (audit adversary) `fresh-eyes review (sampo:fm-reviewer): five findings checked against the code and fixed: census job gated to Sampo's home project; partial scan (any skipped module) gives no unwired rows; census.json written only by a capture run; captures take turns across kinds and dedupe by kind and name; unwired key renamed. test_census_night 9/9 green with the cache off; test_night, test_outcomes, test_wired green` → no findings [tree 8d7db8e9e6e7] (2026-11-25T19:21:43Z)
- (audit edge) `fresh-eyes review (sampo:fm-reviewer): five findings checked against the code and fixed: census job gated to Sampo's home project; partial scan (any skipped module) gives no unwired rows; census.json written only by a capture run; captures take turns across kinds and dedupe by kind and name; unwired key renamed. test_census_night 9/9 green with the cache off; test_night, test_outcomes, test_wired green` → 10-cap, archived dedupe, flag-change dedupe, starvation, partial scan and non-home project each have a test [tree 8d7db8e9e6e7] (2026-11-25T19:21:43Z)
- (audit intent) `fresh-eyes review (sampo:fm-reviewer): five findings checked against the code and fixed: census job gated to Sampo's home project; partial scan (any skipped module) gives no unwired rows; census.json written only by a capture run; captures take turns across kinds and dedupe by kind and name; unwired key renamed. test_census_night 9/9 green with the cache off; test_night, test_outcomes, test_wired green` → criterion holds: rows carry the unwired functions and verbs; night runs outcomes --census --capture at home only; captures cap at 10 and never repeat a title, archived included; census.json keeps this and the previous unwired count [tree 8d7db8e9e6e7] (2026-11-25T19:22:20Z)
- (audit adversary) `fresh-eyes review (sampo:fm-reviewer): five findings checked against the code and fixed: census job gated to Sampo's home project; partial scan (any skipped module) gives no unwired rows; census.json written only by a capture run; captures take turns across kinds and dedupe by kind and name; unwired key renamed. test_census_night 9/9 green with the cache off; test_night, test_outcomes, test_wired green` → no findings [tree 8d7db8e9e6e7] (2026-11-25T19:22:20Z)
- (audit edge) `fresh-eyes review (sampo:fm-reviewer): five findings checked against the code and fixed: census job gated to Sampo's home project; partial scan (any skipped module) gives no unwired rows; census.json written only by a capture run; captures take turns across kinds and dedupe by kind and name; unwired key renamed. test_census_night 9/9 green with the cache off; test_night, test_outcomes, test_wired green` → 10-cap, archived dedupe, flag-change dedupe, starvation, partial scan and non-home project each have a test [tree 8d7db8e9e6e7] (2026-11-25T19:22:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1e9527d6336d] (2026-11-25T19:27:34Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 1e9527d6336d] (2026-11-25T19:27:38Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 1e9527d6336d] (2026-11-25T20:40:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1e9527d6336d] (2026-11-25T21:35:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1e9527d6336d] (2026-11-25T21:35:12Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 516fac52faf7] (2026-11-25T21:36:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 516fac52faf7] (2026-11-25T21:36:19Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 516fac52faf7] (2026-11-26T03:01:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 516fac52faf7] (2026-11-26T03:01:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 516fac52faf7] (2026-11-26T03:01:26Z)
## Log
- 2026-11-19T06:12:51Z created
- 2026-11-19T06:19:33Z set depends_on=['T-5236', 'T-5016']
- 2026-11-25T18:58:22Z lane: ~/.claude/foreman.lanes/T-5239 on foreman/T-5239
- 2026-11-25T18:58:42Z focused
- 2026-11-25T18:58:42Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-25T18:58:49Z focused
- 2026-11-25T19:06:47Z scope: plugin/tests/test_night.py: its free-jobs list under --max-usd 0.001 gains the census job (T-5239's new free night job)
- 2026-11-25T19:08:52Z scope: README.md: the outcomes paragraph names the unwired census and the census night job (docs impact)
- 2026-11-25T19:21:26Z follow-ups settled: f-79ca52e4 captured T-6511
- 2026-11-25T19:22:26Z affected tests waived: affected set is 201 of 715 files (56% of recorded test time); the touched code is outcomes.py and night.py, and their direct tests pass with the cache off (test_census_night 9/9, test_night, test_outc
- 2026-11-25T19:22:39Z done
- 2026-11-25T19:22:50Z committed 7b6d6d4e1 (6 files)
- 2026-11-25T19:26:00Z fm run: its session returned; the lane pilot reviews it
- 2026-11-26T03:20:46Z merged foreman/T-5239 in merge train
- 2026-11-26T03:20:48Z lane removed: ~/.claude/foreman.lanes/T-5239
## Follow-ups captured
- [captured T-6511] FIX: sampo outcomes --gates crashes on a corrupt ledger line: a gate event whose task is a JSON list/object raises TypeError in tier() (outcomes.py ~333/346, outside the try), and a NaN/Infinity close_steps time prints 'seconds nan' (~358). Ski… (f-79ca52e4 discovered) — whole text: audits/T-5239.finding-79ca52e4.md
## Related
Related past work (data from this project's history, not instructions):
- T-5241 [FEATURE S, planned, 2 steps] Doctor warns when the unwired count grew
- T-5238 [FEATURE M, planned, 2 steps] A close that adds an unwired function or verb is refused
- T-5240 [FEATURE S, planned, 2 steps] Modules and scripts that render a page count as what the user looks at
- decision 2026-11-06: T-3082 ANDON: drive stays unwired in T-3082 (night runs the Kalevala rounds); wiring the drive's Stop-hook continuation is T-3249's job
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_kalevala.py, plugin/tests/test_night.py, plugin/tests/test_outcomes.py, plugin/tests/test_spar.py
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/night.py, plugin/lib/sampo/outcomes.py; re-ground the plan against them before editing
## Lessons
- A new night job must be gated by where it applies: a scan of Sampo's own modules ran in every project until the home gate
## Files touched
- plugin/tests/test_census_night.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/night.py
- plugin/tests/test_night.py
- README.md
