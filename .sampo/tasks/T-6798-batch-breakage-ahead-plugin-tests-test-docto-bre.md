---
id: T-6798
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py]
depends_on: []
source: foresight
created: 2026-11-26T01:51:23Z
updated: 2026-12-03T06:11:41Z
asked: derived
batch: [T-5390, T-5415, T-5582, T-5583, T-6205, T-6206, T-6288, T-6289]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_doctor.py -q, python3 -m pytest plugin/tests/test_ahead.py -q]
lane_branch: foreman/T-6798
base: 874ba0a5182b6eebd3a141ccc203fd108d81ec1c
base_tree: c607af90f193665fbe55b22fd3173190154f953c
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-28T03:07:45Z
plan0_scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py]
base_note: Calibration: this plan states Choice 65% where FIX M closes (373) held on the first finish 89% of the time: 24 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
review_tree: 80b5fb94b3be
ptier: trivial
ptier_why: tests only
paused_tree: f0aa2b20c8bd9edc5fa2cb5f243bd6ccea46a586
run_kept: ~/.claude/foreman.lanes/T-6798
parked_tip: 874ba0a5182b6eebd3a141ccc203fd108d81ec1c
parked_for: T-9513
---
# Batch: Breakage ahead: plugin/tests/test_docto…; Breakage ahead: plugin/tests/test_docto…; Breakage ahead: plugin/tests…
## Raw request
> T-5390: Breakage ahead: plugin/tests/test_doctor.py:976 holds the date 2026-11-30, which passes in 10 days
> foresight-date plugin/tests/test_doctor.py:976
> Probe: the file compares the clock
> T-5415: Breakage ahead: plugin/tests/test_doctor.py:983 holds the date 2026-11-30, which passes in 9 days
> foresight-date plugin/tests/test_doctor.py:983
> Probe: the file compares the clock
> T-5582: Breakage ahead: plugin/tests/test_doctor.py:977 holds the date 2026-11-30, which passes in 8 days
> foresight-date plugin/tests/test_doctor.py:977
> Probe: the file compares the clock
> T-5583: Breakage ahead: plugin/tests/test_doctor.py:984 holds the date 2026-11-30, which passes in 8 days
> foresight-date plugin/tests/test_doctor.py:984
> Probe: the file compares the clock
> T-6205: Breakage ahead: plugin/tests/test_doctor.py:1029 holds the date 2026-11-30, which passes in 7 days
> foresight-date plugin/tests/test_doctor.py:1029
> Probe: the file compares the clock
> T-6206: Breakage ahead: plugin/tests/test_doctor.py:1036 holds the date 2026-11-30, which passes in 7 days
> foresight-date plugin/tests/test_doctor.py:1036
> Probe: the file compares the clock
> T-6288: Breakage ahead: plugin/tests/test_site.py:475 holds the date 2026-12-09, which passes in 14 days
> foresight-date plugin/tests/test_site.py:475
> Probe: site/build.py compares the clock
> T-6289: Breakage ahead: plugin/tests/test_site.py:478 holds the date 2026-12-07, which passes in 12 days
> foresight-date plugin/tests/test_site.py:478
> Probe: site/build.py compares the clock
## Interpretation
Reading 1: do T-5390, T-5415, T-5582, T-5583, T-6205, T-6206, T-6288, T-6289 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6798. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5390: Breakage ahead: plugin/tests/test_doctor.py:976 holds the date 2026-11-30, which passes… works — verify with `! sed -n '976p' plugin/tests/test_doctor.py | grep -q '2026-11-30'`
- [x] T-5415: Breakage ahead: plugin/tests/test_doctor.py:983 holds the date 2026-11-30, which passes… works — verify with `! sed -n '983p' plugin/tests/test_doctor.py | grep -q '2026-11-30'`
- [x] T-5582: Breakage ahead: plugin/tests/test_doctor.py:977 holds the date 2026-11-30, which passes… works… — verify with `! sed -n '977p' plugin/tests/test_doctor.py | grep -q '2026-11-30'`
- [x] T-5583: Breakage ahead: plugin/tests/test_doctor.py:984 holds the date 2026-11-30, which passes… works — verify with `! sed -n '984p' plugin/tests/test_doctor.py | grep -q '2026-11-30'`
- [x] T-6205: Breakage ahead: plugin/tests/test_doctor.py:1029 holds the date 2026-11-30, which passes… works — verify with `! sed -n '1029p' plugin/tests/test_doctor.py | grep -q '2026-11-30'`
- [x] T-6206: Breakage ahead: plugin/tests/test_doctor.py:1036 holds the date 2026-11-30, which passes… works — verify with `! sed -n '1036p' plugin/tests/test_doctor.py | grep -q '2026-11-30'`
- [x] T-6288: Breakage ahead: plugin/tests/test_site.py:475 holds the date 2026-12-09, which passes in… works — verify with `! sed -n '475p' plugin/tests/test_site.py | grep -q '2026-12-09'`
- [x] T-6289: Breakage ahead: plugin/tests/test_site.py:478 holds the date 2026-12-07, which passes in… works — verify with `! sed -n '478p' plugin/tests/test_site.py | grep -q '2026-12-07'`
## Non-goals
## Approach (options → choice → why)
1. use what exists: replace each hardcoded future date in test_doctor.py and test_site.py with one computed from the test clock, using an existing clock helper if one exists, otherwise a small local helper; fails if: no clock helper exists and the probe for test_site/build.py needs its own injection point. 2. do less: move the literal dates later; likely outcome: the same breakage returns in a few weeks. 3. do more: drop the date comparison and test behavior on fixed fixtures; fails if: production code still compares the real clock, so the fixtures would not match production. Choice 1 (65%): a computed date removes the fragile literal at low cost and keeps the production comparison under test. Each criterion checks its own line so the batch closes line by line.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_doctor_hook_fallback.py, plugin/tests/test_recordings.py, plugin/tests/test_census_doctor.py, plugin/lib/sampo/hooks.py, CHANGELOG.md.
## Execution prompt
## Steps
1. [x] T-5390: Breakage ahead: plugin/tests/test_doctor.py:976 holds the date 2026-11-30, which passes…
2. [x] T-5415: Breakage ahead: plugin/tests/test_doctor.py:983 holds the date 2026-11-30, which passes…
3. [x] T-5582: Breakage ahead: plugin/tests/test_doctor.py:977 holds the date 2026-11-30, which passes…
4. [x] T-5583: Breakage ahead: plugin/tests/test_doctor.py:984 holds the date 2026-11-30, which passes…
5. [x] T-6205: Breakage ahead: plugin/tests/test_doctor.py:1029 holds the date 2026-11-30, which passes…
6. [x] T-6206: Breakage ahead: plugin/tests/test_doctor.py:1036 holds the date 2026-11-30, which passes…
7. [x] T-6288: Breakage ahead: plugin/tests/test_site.py:475 holds the date 2026-12-09, which passes in…
8. [x] T-6289: Breakage ahead: plugin/tests/test_site.py:478 holds the date 2026-12-07, which passes in…
## Resume here
<!-- auto -->
- 2026-11-28T03:23:58Z steps 8/8 done
- git: foreman/T-6798; 2 uncommitted: plugin/tests/test_doctor.py, plugin/tests/test_site.py
- touched since last checkpoint: plugin/tests/test_site.py, plugin/tests/test_doctor.py
- ruled out: clock dependence; tests run: doctor, ahead, breakage_probe, RecordFromData/StaleSiteStats pass; site has 2 pre-existing failures
## Docs impact
none: test-only change; no doc describes these fixtures
## Verification evidence
- (step 1) `! sed -n '976p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree d6bf33ac86c2] [world c30dcdb9a4] (2026-11-28T03:10:52Z)
- (step 2) `! sed -n '983p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree d6bf33ac86c2] [world c30dcdb9a4] (2026-11-28T03:10:52Z)
- (step 3) `! sed -n '977p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree d6bf33ac86c2] [world c30dcdb9a4] (2026-11-28T03:10:53Z)
- (step 4) `! sed -n '984p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree d6bf33ac86c2] [world c30dcdb9a4] (2026-11-28T03:10:53Z)
- (step 5) `! sed -n '1029p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree d6bf33ac86c2] [world c30dcdb9a4] (2026-11-28T03:10:53Z)
- (step 6) `! sed -n '1036p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree d6bf33ac86c2] [world c30dcdb9a4] (2026-11-28T03:10:54Z)
- (step 7) `! sed -n '475p' plugin/tests/test_site.py | grep -q '2026-12-09'` → exit 0 · (no output) [ran] [tree d6bf33ac86c2] [world c30dcdb9a4] (2026-11-28T03:10:54Z)
- (step 8) `! sed -n '478p' plugin/tests/test_site.py | grep -q '2026-12-07'` → exit 0 · (no output) [ran] [tree d6bf33ac86c2] [world c30dcdb9a4] (2026-11-28T03:10:55Z)
- (step 5) `sh -c 'cd plugin/tests && python3 -m unittest test_doctor.StaleSiteStats test_site.RecordFromData test_doctor test_ahead test_site test_breakage_probe 2>&1 | tail -3'` → exit 0 · Models: settings already keep the newest alias (or models.newest is off). / Native fast path: ok (x). [ran] [tree d6bf33ac86c2] [world c30dcdb9a4] (2026-11-28T03:11:38Z)
- (step 1) `! sed -n '976p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree 80b5fb94b3be] [world c30dcdb9a4] (2026-11-28T03:18:41Z)
- (step 2) `! sed -n '983p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree 80b5fb94b3be] [world c30dcdb9a4] (2026-11-28T03:18:41Z)
- (step 3) `! sed -n '977p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree 80b5fb94b3be] [world c30dcdb9a4] (2026-11-28T03:18:42Z)
- (step 4) `! sed -n '984p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree 80b5fb94b3be] [world c30dcdb9a4] (2026-11-28T03:18:42Z)
- (step 5) `! sed -n '1029p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree 80b5fb94b3be] [world c30dcdb9a4] (2026-11-28T03:18:42Z)
- (step 6) `! sed -n '1036p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree 80b5fb94b3be] [world c30dcdb9a4] (2026-11-28T03:18:43Z)
- (step 7) `! sed -n '475p' plugin/tests/test_site.py | grep -q '2026-12-09'` → exit 0 · (no output) [ran] [tree 80b5fb94b3be] [world c30dcdb9a4] (2026-11-28T03:18:43Z)
- (step 8) `! sed -n '478p' plugin/tests/test_site.py | grep -q '2026-12-07'` → exit 0 · (no output) [ran] [tree 80b5fb94b3be] [world c30dcdb9a4] (2026-11-28T03:18:43Z)
- (step 5) `sh -c 'cd plugin/tests && python3 -m unittest test_doctor.StaleSiteStats test_site.RecordFromData test_doctor test_ahead test_breakage_probe 2>&1 | tail -3'` → exit 0 · Native fast path: ok (x). / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-840128-wapd0gjv/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 80b5fb94b3be] [world c30dcdb9a4] (2026-11-28T03:19:02Z)
- (audit intent) `sampo:fm-reviewer a8583f574e166e250` → approve with nits, 1 finding [tree 80b5fb94b3be] (2026-11-28T03:21:08Z)
- (audit adversary) `sampo:fm-reviewer a8583f574e166e250` → approve with nits, 0 findings [tree 80b5fb94b3be] (2026-11-28T03:21:08Z)
- (ac 1) `! sed -n '976p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree f0aa2b20c8bd] [world c30dcdb9a4] (2026-11-28T03:21:56Z)
- (ac 2) `! sed -n '983p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree f0aa2b20c8bd] [world c30dcdb9a4] (2026-11-28T03:21:56Z)
- (ac 3) `! sed -n '977p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree f0aa2b20c8bd] [world c30dcdb9a4] (2026-11-28T03:21:56Z)
- (ac 4) `! sed -n '984p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree f0aa2b20c8bd] [world c30dcdb9a4] (2026-11-28T03:21:56Z)
- (ac 5) `! sed -n '1029p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree f0aa2b20c8bd] [world c30dcdb9a4] (2026-11-28T03:21:56Z)
- (ac 6) `! sed -n '1036p' plugin/tests/test_doctor.py | grep -q '2026-11-30'` → exit 0 · (no output) [ran] [tree f0aa2b20c8bd] [world c30dcdb9a4] (2026-11-28T03:21:56Z)
- (ac 7) `! sed -n '475p' plugin/tests/test_site.py | grep -q '2026-12-09'` → exit 0 · (no output) [ran] [tree f0aa2b20c8bd] [world c30dcdb9a4] (2026-11-28T03:21:56Z)
- (ac 8) `! sed -n '478p' plugin/tests/test_site.py | grep -q '2026-12-07'` → exit 0 · (no output) [ran] [tree f0aa2b20c8bd] [world c30dcdb9a4] (2026-11-28T03:21:56Z)
- `sh -c 'cd plugin/tests && python3 -m unittest test_doctor.StaleSiteStats test_site.RecordFromData test_doctor test_ahead test_breakage_probe 2>&1 | tail -3'` → exit 0 · Native fast path: ok (x). / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-982493-12l932rn/.runlock' mode='w' encoding='UTF-8'> [ran] [tree f0aa2b20c8bd] [world c30dcdb9a4] (2026-11-28T03:21:56Z)
- (audit intent) `fm-reviewer pass (haiku) on the revised diff: intent + adversary; findings: comment wording (fixed), criteria 1-4 vacuous at base (reported), heal() symlink and __main__ placement captured as T-7565 and a follow-up; test_site has 2 failures (test_site_sampo.Built, test_site_sections.ProvingData) that fail identically with this diff reverted` → approve with nits; criteria 1-4 check lines that never held the date at base (vacuous), 5-8 met; comment reworded [tree f0aa2b20c8bd] (2026-11-28T03:21:56Z)
- (audit adversary) `fm-reviewer pass (haiku) on the revised diff: intent + adversary; findings: comment wording (fixed), criteria 1-4 vacuous at base (reported), heal() symlink and __main__ placement captured as T-7565 and a follow-up; test_site has 2 failures (test_site_sampo.Built, test_site_sections.ProvingData) that fail identically with this diff reverted` → no new destructive sink; pre-existing heal() symlink (py.py) captured as T-7565 [tree f0aa2b20c8bd] (2026-11-28T03:21:56Z)
- (audit self) `fm-reviewer pass (haiku) on the revised diff: intent + adversary; findings: comment wording (fixed), criteria 1-4 vacuous at base (reported), heal() symlink and __main__ placement captured as T-7565 and a follow-up; test_site has 2 failures (test_site_sampo.Built, test_site_sections.ProvingData) that fail identically with this diff reverted` → no findings [tree f0aa2b20c8bd] (2026-11-28T03:21:56Z)
## Log
- 2026-11-26T01:51:23Z created
- 2026-11-27T14:10:33Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:10:45Z planning pass: scope plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py
- 2026-11-28T03:07:42Z lane: ~/.claude/foreman.lanes/T-6798 on foreman/T-6798
- 2026-11-28T03:07:45Z focused
- 2026-11-28T03:07:45Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-28T03:08:00Z focused
- 2026-11-28T03:10:03Z hypothesis: clock_day()/days() keep StaleSiteStats and RecordFromData green with the literal dates gone; test by running those classes
- 2026-11-28T03:14:00Z scope: plugin/tests/test_site.py holds the criteria 7-8 dates (RecordFromData); the task names it in its criteria
- 2026-11-28T03:14:00Z pre-existing: test_site_sampo.Built and test_site_sections.ProvingData fail identically with the two edited test files reverted (2 failures, not this batch)
- 2026-11-28T03:17:04Z hypothesis (from review): the clock-relative days add a clock dependence the explicit today= never had; use fixed past dates 2026-11-25..27 instead, clock-independent
- 2026-11-28T03:18:41Z hypothesis: fixed past dates (2026-11-25..27) keep the two classes green at any FOREMAN_NOW; ruled out: clock dependence; tests run: doctor, ahead, breakage_probe, RecordFromData/StaleSiteStats pass; site has 2 pre-existing failures
- 2026-11-28T03:25:02Z blocked: Close refused: the linked tests test_site_sampo.Built.test_no_page_names_foreman_outside_the_kept_forms and test_site_sections.ProvingData.test_the_parity_rollup_rides_with_the_runs fail at the lane base 874ba0a51 with the two test-file edits reverted (not caused by this batch; main is older than base). Captured as T-7569. The eight date batch criteria pass (test_doctor StaleSiteStats, test_site RecordFromData, test_doctor, test_ahead, test_breakage_probe green). Fix T-7569, then re-finish T-6798.
- 2026-12-03T06:10:34Z lane removed: ~/.claude/foreman.lanes/T-6798 (branch foreman/T-6798 kept: not merged)
- 2026-12-03T06:11:41Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6711 [FIX M, planned, 6 steps] Batch: Breakage ahead: plugin/lib/sampo/budget…; Breakage ahead: plugin/lib/sampo/models…; Breakage ahead: plugin/tests…
- T-6767 [FIX M, done, 8 steps] Batch: Breakage ahead: plugin/tests/test_genes…; Breakage ahead: plugin/tests/test_genes…; - The saved diff…; Breakage … — lesson: A breaka…
- T-6797 [CLEAN M, active, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the …
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ahead.py, plugin/tests/test_doctor.py, plugin/tests/test_scratch_root.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/doctor.py; re-ground the plan against them before editing
## Regression test
none: no test ever went red: each flagged date was an explicit today= or a fixture day that the code never compared with the clock, so there is no failing state to prove; the change removes the future-dated literals
## Why not caught
none: no test failed; the foresight date probe found the literals
