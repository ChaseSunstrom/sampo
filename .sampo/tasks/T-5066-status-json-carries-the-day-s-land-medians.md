---
id: T-5066
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_status_land_json.py, plugin/lib/sampo/measure.py]
depends_on: [T-5005]
source: user
created: 2026-11-19T05:01:26Z
updated: 2026-11-26T08:45:01Z
parent: T-4307
big_key: c1
big_sig: 9371dc16
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5066
base: 3806ec0d065f27158133cc59887703601e9ef820
base_tree: f663e86eef5bf7bf1ab778a8dfd0262f347ea60e
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T18:26:50Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_status_land_json.py]
ptier: small
ptier_why: claimed S
verified: strong
---
# Status JSON carries the day's land medians
## Raw request
> Child c1 of T-4307 (The land never waits for a ship): Status JSON carries the day's land medians
## Interpretation
T-4307's Design, the interfaces this child touches:
- none names its files: read T-4307's Design
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo status --json has a land key with accept_to_live_median_s and accept_to_pushed_median_s over 24 h, null when empty — verify with `python3 plugin/tests/run.py test_status_land_json`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test over a seeded ledger of lane_live and ship_done events, then add the key beside unproven_kinds in cmd_status using measure.windowed
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_status_land_json 2>&1 | tail -30` → ✗ exit 1 · Ran 5 tests in 18.7s (1 jobs, 16 at a time; slowest: StatusLandJson 1s; cpu 6.4 s) / FAILED (1 classes: test_status_land_json.StatusLandJson) [ran] [tree 4c5c83e949f7] [world c30dcdb9a4] (2026-11-25T18:28:00Z)
- (step 1) `python3 plugin/tests/run.py test_status_land_json` → exit 0 · Ran 0 tests in 12.8s (0 jobs, 16 at a time; slowest: ; cpu 10.9 s); 5 more green in the cache / OK [ran] [tree 11831fe0491c] [world c30dcdb9a4] (2026-11-25T18:29:23Z)
- (ac 1) `python3 plugin/tests/run.py test_status_land_json` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T18:29:23Z [ran] [tree 11831fe0491c] [world c30dcdb9a4] (2026-11-25T18:31:59Z)
- (audit edge) `new test_status_land_json (5 cases: empty ledger null, 24 h median 1200 s from three accepts, pushed median matches sampo measure, 2-day-old events excluded, status --line untouched) red before, green after; test_robustness, test_land_ship, test_measure green (57 run, 63 cached)` → a ledger with no events gives nulls, and a read that stops short carries its note in land.note [tree 11831fe0491c] (2026-11-25T18:31:59Z)
- (audit self) `new test_status_land_json (5 cases: empty ledger null, 24 h median 1200 s from three accepts, pushed median matches sampo measure, 2-day-old events excluded, status --line untouched) red before, green after; test_robustness, test_land_ship, test_measure green (57 run, 63 cached)` → no findings [tree 11831fe0491c] (2026-11-25T18:31:59Z)
- (audit edge) `new test_status_land_json (5 cases: empty ledger null, 24 h median 1200 s from three accepts, pushed median matches sampo measure, 2-day-old events excluded, status --line untouched) red before, green after; test_robustness, test_land_ship, test_measure green (57 run, 63 cached)` → a ledger with no events gives nulls, and a read that stops short carries its note in land.note [tree 11831fe0491c] (2026-11-25T18:32:38Z)
- (audit self) `new test_status_land_json (5 cases: empty ledger null, 24 h median 1200 s from three accepts, pushed median matches sampo measure, 2-day-old events excluded, status --line untouched) red before, green after; test_robustness, test_land_ship, test_measure green (57 run, 63 cached)` → no findings [tree 11831fe0491c] (2026-11-25T18:32:38Z)
## Log
- 2026-11-19T05:01:26Z created
- 2026-11-19T05:01:34Z set depends_on=['T-5005']
- 2026-11-25T18:26:40Z lane: ~/.claude/foreman.lanes/T-5066 on foreman/T-5066
- 2026-11-25T18:26:50Z focused
- 2026-11-25T18:26:50Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T18:26:56Z focused
- 2026-11-25T18:28:10Z set scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_status_land_json.py', 'plugin/lib/sampo/measure.py']
- 2026-11-25T18:28:10Z scope widened to measure.py: the land medians are measure.py's two measures; read() split into _events() so one ledger read serves both (land_medians)
- 2026-11-25T18:31:45Z follow-ups settled: f-ede987e6 captured T-6491
- 2026-11-25T18:32:46Z affected tests waived: run worker in a lane: the affected set (129 of 715 files, 39%) is over the close budget; the merge's full sampo check covers this tree (same as T-6441)
- 2026-11-25T18:32:49Z done
- 2026-11-25T18:32:57Z committed 691ebc62e (4 files)
- 2026-11-26T08:45:01Z lane removed: ~/.claude/foreman.lanes/T-5066 (branch foreman/T-5066 kept: not merged)
## Follow-ups captured
- [captured T-6491] FEATURE: Gate ledger: cli.py:2556 counts a covered close with exit 0 as a run when res[by] is falsy; verify and fix (T-5716 review lead, unverified) (f-ede987e6 discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-5094 [PERFORMANCE S, done, 2 steps] Focus playbook and card notes are no input of a class that does not test them
- T-5288 [FEATURE M, active, 2 steps] Outside-request sink inventory
- T-5070 [FEATURE S, blocked, 1 steps] Each loop-fault stop reason names a fix that has a test
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- the similar finished task took 2 steps
- start here (files T-5094 touched): plugin/tests/test_focus_reads.py, plugin/tests/test_zz_probe_t5094.py, plugin/lib/sampo/recall.py, plugin/tests/helpers.py, plugin/tests/test_recall.py, plugin/tests/test_playbook_machinery.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_check_progress.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_status_land_json.py
- plugin/lib/sampo/measure.py
- plugin/lib/sampo/cli.py
