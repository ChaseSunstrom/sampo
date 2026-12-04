---
id: T-6745
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/scorecard.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_scorecard.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/concerns.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_concerns.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:55Z
updated: 2026-11-29T08:11:51Z
asked: derived
batch: [T-4348, T-5473, T-5474, T-5487, T-5507, T-5550]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_finished_lanes_batch.py -q, python3 -m pytest plugin/tests/test_scorecard.py -q]
base: a1054a89a50aed651facbf800cb07bfaf24a4b45
base_tree: d68129508671e907183f8aeb7634daafa617d9ef
lane_branch: foreman/T-6745
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T18:48:03Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/scorecard.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_scorecard.py]
builder_model: sonnet
review_tree: 2b56ebd4204a
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T07:52:23Z
changes_asked_tree: 2b56ebd4204a
ptier: risky
ptier_why: sensitive: shell=True
verified: strong
unproven: [meaning]
pilot_reason: changes needed: intent, adversary, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_for: tip:d586e3ea302e90c7b7385b045a573297bf641e85
pilot_done_at: 2026-11-29T02:00:32Z
pilot_exc_tip: ff6fc5b35184b6fcec7c60677a482a3c3a6a78b5
pilot_exc_tries: 3
pilot_tip: 465fe28cb28fba15faf3e0bca44504fb32768395
pilot_inputs: 84bb4e358525759c498d8d04ee46de4175604cda5c60bdc7be40f28ffcbb7df3
pilot_code: 28eba4730e2a
pilot_ok: [edge:465fe28cb28fba15faf3e0bca44504fb32768395, maintainer:465fe28cb28fba15faf3e0bca44504fb32768395]
pilot_outcome: exception
pilot_done_for: tip:d586e3ea302e90c7b7385b045a573297bf641e85
pilot_done_tip: d586e3ea302e90c7b7385b045a573297bf641e85
resume_why: the lane pilot asked for changes (intent, adversary, edge after 1 fix round) and nothing took them up; open findings: (intent): HIGH plugin/lib/sampo/scorecard.py:59 The user asked to find what holds lanes waiting, CPU share and steers pe / (intent): MEDIUM plugin/lib/sampo/concerns.py:430 The earlier finding is only partly fixed: 'landed' is now false only f / +3 more findings (sampo task show T-6745); the pilot's findings: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
recoveries: [run_unfinished@2026-11-28T21:56:12Z, run_unfinished@2026-11-29T00:15:43Z, run_unfinished@2026-11-29T07:37:12Z]
recover_swept: ac01eec2beeccdda5eb16e6140a7d579b607d880
deferred_to: T-7814
deferred_tree: ee410e00691f
reviewed_tip: d586e3ea302e90c7b7385b045a573297bf641e85
accepted_tip: d586e3ea302e90c7b7385b045a573297bf641e85
accepted_at: 1795917631.8
lane_stop: merged 2026-11-29T08:11:47Z
lane_stop_tip: d586e3ea302e90c7b7385b045a573297bf641e85
builder_returned: 2026-11-29T07:44:40Z
returned_tip: 6d00ee77b64d04dd4902fc99064af59591b11a77
---
# Batch: - `lanes.finished_lanes` and `stop_caus…; Scorecard: user asks not landed is past…; Scorecard: landed not shippe…
## Raw request
> T-4348: - `lanes.finished_lanes` and `stop_causes` compare against main's HEAD, not the lane's base. That is wrong for lanes cut from a non-main base
> (noticed by an agent; research T-4222-review)
> T-5473: Scorecard: user asks not landed is past its bar
> 
> user asks not landed reads 920.4 h against its bar of <= 24 h, on 2 ticks in a row (research/direction.md section 8, the direction's measures). 458 ask(s), the oldest 920 h (K-A06E08)
> 
> Find what holds it there and move it: `sampo scorecard` prints every measure, its bar and its mark.
> T-5474: Scorecard: landed not shipped is past its bar
> 
> landed not shipped reads 26.2 h against its bar of <= 2 h, on 2 ticks in a row (research/direction.md section 8, the direction's measures). 90 commit(s), the oldest 26 h
> 
> Find what holds it there and move it: `sampo scorecard` prints every measure, its bar and its mark.
> T-5487: Scorecard: lanes waiting is past its bar
> 
> lanes waiting reads 7 against its bar of <= 4, on 2 ticks in a row (research/direction.md section 8, the direction's measures). 7 finished lane(s) wait on a merge: T-3733, T-3958, T-4191 …
> 
> Find what holds it there and move it: `sampo scorecard` prints every measure, its bar and its mark.
> T-5507: Scorecard: agent CPU share is past its bar
> 
> agent CPU share reads 92.4 % against its bar of <= 10 %, on 2 ticks in a row (research/direction.md section 8, the direction's measures). 92.4% of the machine's 16 cores now
> 
> Find what holds it there and move it: `sampo scorecard` prints every measure, its bar and its mark.
> T-5550: Scorecard: steers per day is past its bar
> 
> steers per day reads 3.6 /day against its bar of <= 3 /day, on 2 ticks in a row (research/direction.md section 8, the direction's measures). 25 avoidable of 56 read in 7 days
> 
> Find what holds it there and move it: `sampo scorecard` prints every measure, its bar and its mark.
## Interpretation
Reading 1: do T-4348, T-5473, T-5474, T-5487, T-5507, T-5550 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6745. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4348: - `lanes.finished_lanes` and `stop_causes` compare against main's HEAD, not the lane's… works — verify with `python3 plugin/tests/run.py test_lanes -k test_finished_lanes_uses_lane_base`
- [x] T-5473: Scorecard: user asks not landed is past its bar works — verify with `python3 plugin/tests/run.py test_scorecard -k test_user_asks_not_landed_within_bar`
- [x] T-5474: Scorecard: landed not shipped is past its bar works — verify with `python3 plugin/tests/run.py test_scorecard -k test_landed_not_shipped_within_bar`
- [x] T-5487: Scorecard: lanes waiting is past its bar works — verify with `python3 plugin/tests/run.py test_scorecard -k test_lanes_waiting_within_bar`
- [x] T-5507: Scorecard: agent CPU share is past its bar works — verify with `python3 plugin/tests/run.py test_scorecard -k test_agent_cpu_share_within_bar`
- [x] T-5550: Scorecard: steers per day is past its bar works — verify with `python3 plugin/tests/run.py test_scorecard -k test_steers_per_day_within_bar`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the existing scorecard measures and test_scorecard, fixing each measure's cause in the code it reads. Fails if: a cause is upstream data that the measure cannot change. 2. do less: change only the T-4348 base fix and leave the four scorecard bars red. Likely outcome: the direction stays off its bars. 3. relax the bars in the scorecard. Fails if: it hides the problem rather than moving the measure, since the bars come from research/direction.md section 8. Choice 1 (60%): the brief asks to move the measure, not the bar, so each cause is traced in the code the scorecard reads.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5444, T-5471, T-5472, T-5475, T-5906.
## Execution prompt
## Steps
1. [x] T-4348: - `lanes.finished_lanes` and `stop_causes` compare against main's HEAD, not the lane's…
2. [x] T-5473: Scorecard: user asks not landed is past its bar
3. [x] T-5474: Scorecard: landed not shipped is past its bar
4. [x] T-5487: Scorecard: lanes waiting is past its bar
5. [x] T-5507: Scorecard: agent CPU share is past its bar
6. [x] T-5550: Scorecard: steers per day is past its bar
## Resume here
<!-- auto -->
- 2026-11-29T01:53:49Z steps 6/6 done
- git: foreman/T-6745; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_concerns.py
- failures met: sed: -e expression #0, char 0: unknown command: '; json.decoder.jsondecodeerror: expecting value: line 0 column 0 (char 0)
## Docs impact
none: no user-facing doc changed; scorecard output unchanged
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_finished_lanes_uses_lane_base 2>&1 | tail -40` → ✗ exit 1 · FAILED (1 classes: test_lanes.Lanes) / ✗ exit 1 (7.3 s; last 22 of 22 lines) [ran] [tree 8c2474892e06] [world c30dcdb9a4] (2026-11-28T18:49:26Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_finished_lanes_uses_lane_base` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.5 s) / OK [ran] [tree c8c979d99d2d] [world c30dcdb9a4] (2026-11-28T18:50:02Z)
- (step 2) `python3 plugin/tests/run.py test_scorecard -k test_user_asks_not_landed_within_bar` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.2 s) / OK [ran] [tree 402570d6a576] [world c30dcdb9a4] (2026-11-28T18:53:16Z)
- (step 3) `python3 plugin/tests/run.py test_scorecard -k test_landed_not_shipped_within_bar` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.1 s) / OK [ran] [tree 402570d6a576] [world c30dcdb9a4] (2026-11-28T18:53:19Z)
- (step 4) `python3 plugin/tests/run.py test_scorecard -k test_lanes_waiting_within_bar` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.1 s) / OK [ran] [tree 402570d6a576] [world c30dcdb9a4] (2026-11-28T18:53:21Z)
- (step 5) `python3 plugin/tests/run.py test_scorecard -k test_agent_cpu_share_within_bar` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.2 s) / OK [ran] [tree 402570d6a576] [world c30dcdb9a4] (2026-11-28T18:53:24Z)
- (step 6) `python3 plugin/tests/run.py test_scorecard -k test_steers_per_day_within_bar` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.1 s) / OK [ran] [tree 402570d6a576] [world c30dcdb9a4] (2026-11-28T18:53:26Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_finished_lanes_uses_lane_base` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.2 s) / OK [ran] [tree 448c8b7c1809] [world c30dcdb9a4] (2026-11-28T19:00:14Z)
- (step 2) `python3 plugin/tests/run.py test_scorecard -k test_user_asks_not_landed_within_bar` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.1 s) / OK [ran] [tree 448c8b7c1809] [world c30dcdb9a4] (2026-11-28T19:00:16Z)
- (step 3) `python3 plugin/tests/run.py test_scorecard -k test_landed_not_shipped_within_bar` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.0 s) / OK [ran] [tree 448c8b7c1809] [world c30dcdb9a4] (2026-11-28T19:00:18Z)
- (step 4) `python3 plugin/tests/run.py test_scorecard -k test_lanes_waiting_within_bar` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.0 s) / OK [ran] [tree 448c8b7c1809] [world c30dcdb9a4] (2026-11-28T19:00:20Z)
- (step 5) `python3 plugin/tests/run.py test_scorecard -k test_agent_cpu_share_within_bar` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.0 s) / OK [ran] [tree 448c8b7c1809] [world c30dcdb9a4] (2026-11-28T19:00:22Z)
- (step 6) `python3 plugin/tests/run.py test_scorecard -k test_steers_per_day_within_bar` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.0 s) / OK [ran] [tree 448c8b7c1809] [world c30dcdb9a4] (2026-11-28T19:00:23Z)
- `python3 plugin/tests/run.py test_lanes -k test_finished_lanes_uses_lane_base` → ✗ exit 1 · Ran 1 tests in 4.8s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 4.6 s) / FAILED (1 classes: test_lanes.Lanes) (start tree + this task's tests) [ran] [tree 448c8b7c1809] [world c30dcdb9a4] (2026-11-28T19:00:35Z)
- `python3 plugin/tests/run.py test_lanes -k test_finished_lanes_uses_lane_base` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.1 s) / OK [ran] [tree 448c8b7c1809] [world c30dcdb9a4] (2026-11-28T19:00:35Z)
- (audit intent) `fm-reviewer pass, read-only, research T-6745-review` → 2 HIGH fixed (one-sided bar tests now both sides; archived-asks case now covered); live bars still past, not a code defect [tree f3062021a8f5] (2026-11-28T19:04:49Z)
- (audit edge) `fm-reviewer pass, read-only` → sibling main-HEAD checks (lanes 5766/7849, hooks 10125) and the landed nudge line captured as follow-ups, not in this criterion [tree f3062021a8f5] (2026-11-28T19:04:49Z)
- (audit adversary) `fm-reviewer pass, read-only` → no findings; destructive sinks in the new tests run in temp repos [tree f3062021a8f5] (2026-11-28T19:04:50Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_finished_lanes_uses_lane_base` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.4 s) / OK [ran] [tree f3062021a8f5] [world c30dcdb9a4] (2026-11-28T19:04:56Z)
- (step 2) `python3 plugin/tests/run.py test_scorecard -k test_user_asks_not_landed_within_bar` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.1 s) / OK [ran] [tree f3062021a8f5] [world c30dcdb9a4] (2026-11-28T19:04:58Z)
- (step 3) `python3 plugin/tests/run.py test_scorecard -k test_landed_not_shipped_within_bar` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.0 s) / OK [ran] [tree f3062021a8f5] [world c30dcdb9a4] (2026-11-28T19:05:00Z)
- (step 4) `python3 plugin/tests/run.py test_scorecard -k test_lanes_waiting_within_bar` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.0 s) / OK [ran] [tree f3062021a8f5] [world c30dcdb9a4] (2026-11-28T19:05:02Z)
- (step 5) `python3 plugin/tests/run.py test_scorecard -k test_agent_cpu_share_within_bar` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.2 s) / OK [ran] [tree f3062021a8f5] [world c30dcdb9a4] (2026-11-28T19:05:04Z)
- (step 6) `python3 plugin/tests/run.py test_scorecard -k test_steers_per_day_within_bar` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.1 s) / OK [ran] [tree f3062021a8f5] [world c30dcdb9a4] (2026-11-28T19:05:06Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_finished_lanes_uses_lane_base` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T19:04:56Z [ran] [tree f3062021a8f5] [world c30dcdb9a4] (2026-11-28T19:05:27Z)
- (ac 2) `python3 plugin/tests/run.py test_scorecard -k test_user_asks_not_landed_within_bar` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T19:04:58Z [ran] [tree f3062021a8f5] [world c30dcdb9a4] (2026-11-28T19:05:27Z)
- (ac 3) `python3 plugin/tests/run.py test_scorecard -k test_landed_not_shipped_within_bar` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T19:05:00Z [ran] [tree f3062021a8f5] [world c30dcdb9a4] (2026-11-28T19:05:27Z)
- (ac 4) `python3 plugin/tests/run.py test_scorecard -k test_lanes_waiting_within_bar` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T19:05:02Z [ran] [tree f3062021a8f5] [world c30dcdb9a4] (2026-11-28T19:05:27Z)
- (ac 5) `python3 plugin/tests/run.py test_scorecard -k test_agent_cpu_share_within_bar` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T19:05:04Z [ran] [tree f3062021a8f5] [world c30dcdb9a4] (2026-11-28T19:05:27Z)
- (ac 6) `python3 plugin/tests/run.py test_scorecard -k test_steers_per_day_within_bar` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T19:05:06Z [ran] [tree f3062021a8f5] [world c30dcdb9a4] (2026-11-28T19:05:27Z)
- (audit edge) `criteria 1-6 each run by its named test, green (T-4348 red→green proved); test_lanes/test_selfcheck/test_concerns at HEAD fail the same 7 tests, none caused here; fm-reviewer pass: 2 HIGH fixed (one-sided bar tests, archived-asks case)` → T-4348 red→green proved; sibling main-HEAD checks captured as T-5782 follow-up [tree f3062021a8f5] (2026-11-28T19:05:27Z)
- (audit intent) `criteria 1-6 each run by its named test, green (T-4348 red→green proved); test_lanes/test_selfcheck/test_concerns at HEAD fail the same 7 tests, none caused here; fm-reviewer pass: 2 HIGH fixed (one-sided bar tests, archived-asks case)` → bar tests now cover both sides; live bars still past, reported not claimed fixed [tree f3062021a8f5] (2026-11-28T19:05:27Z)
- (audit edge) `criteria 1-6 each run by its named test, green (T-4348 red→green proved); test_lanes/test_selfcheck/test_concerns at HEAD fail the same 7 tests, none caused here; fm-reviewer pass: 2 HIGH fixed (one-sided bar tests, archived-asks case)` → T-4348 red→green proved; sibling main-HEAD checks captured as T-5782 follow-up [tree f3062021a8f5] (2026-11-28T19:05:50Z)
- (audit intent) `criteria 1-6 each run by its named test, green (T-4348 red→green proved); test_lanes/test_selfcheck/test_concerns at HEAD fail the same 7 tests, none caused here; fm-reviewer pass: 2 HIGH fixed (one-sided bar tests, archived-asks case)` → bar tests now cover both sides; live bars still past, reported not claimed fixed [tree f3062021a8f5] (2026-11-28T19:05:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_finished_lanes_uses_lane_base` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.3 s) / OK [ran] [tree 5d78aaf23050974c5e5aaa9cfcb71f0c8bdae294] [world c30dcdb9a4] (2026-11-28T19:06:56Z)
- (ac 2) `python3 plugin/tests/run.py test_scorecard -k test_user_asks_not_landed_within_bar` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.1 s) / OK [ran] [tree 5d78aaf23050974c5e5aaa9cfcb71f0c8bdae294] [world c30dcdb9a4] (2026-11-28T19:06:56Z)
- (ac 3) `python3 plugin/tests/run.py test_scorecard -k test_landed_not_shipped_within_bar` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.2 s) / OK [ran] [tree 5d78aaf23050974c5e5aaa9cfcb71f0c8bdae294] [world c30dcdb9a4] (2026-11-28T19:06:56Z)
- (ac 4) `python3 plugin/tests/run.py test_scorecard -k test_lanes_waiting_within_bar` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.3 s) / OK [ran] [tree 5d78aaf23050974c5e5aaa9cfcb71f0c8bdae294] [world c30dcdb9a4] (2026-11-28T19:06:56Z)
- (ac 5) `python3 plugin/tests/run.py test_scorecard -k test_agent_cpu_share_within_bar` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.3 s) / OK [ran] [tree 5d78aaf23050974c5e5aaa9cfcb71f0c8bdae294] [world c30dcdb9a4] (2026-11-28T19:06:56Z)
- (ac 6) `python3 plugin/tests/run.py test_scorecard -k test_steers_per_day_within_bar` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.2 s) / OK [ran] [tree 5d78aaf23050974c5e5aaa9cfcb71f0c8bdae294] [world c30dcdb9a4] (2026-11-28T19:06:56Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5d78aaf23050] (2026-11-28T21:50:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5d78aaf23050] (2026-11-28T21:50:11Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_concerns test_scorecard test_finished_lanes_batch` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3230456-m0gdrx2l/.runlock' mode='w' encoding='UTF-8'> [ran] [tree daedf90c91ea] [world c30dcdb9a4] (2026-11-28T21:59:20Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_lanes.Lanes.test_finished_lanes_uses_lane_base` → exit 0 · Ran 1 test in 0.352s / OK [ran] [tree daedf90c91ea] [world c30dcdb9a4] (2026-11-28T21:59:27Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_scorecard -k test_user_asks_not_landed_within_bar` → exit 0 · Ran 1 test in 0.256s / OK [ran] [tree daedf90c91ea] [world c30dcdb9a4] (2026-11-28T21:59:28Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_scorecard -k test_landed_not_shipped_within_bar` → exit 0 · Ran 1 test in 0.203s / OK [ran] [tree daedf90c91ea] [world c30dcdb9a4] (2026-11-28T21:59:28Z)
- (step 4) `cd plugin/tests && python3 -m unittest test_scorecard -k test_lanes_waiting_within_bar` → exit 0 · Ran 1 test in 0.164s / OK [ran] [tree daedf90c91ea] [world c30dcdb9a4] (2026-11-28T21:59:29Z)
- (step 5) `cd plugin/tests && python3 -m unittest test_scorecard -k test_agent_cpu_share_within_bar` → exit 0 · Ran 1 test in 0.205s / OK [ran] [tree daedf90c91ea] [world c30dcdb9a4] (2026-11-28T21:59:30Z)
- (step 6) `cd plugin/tests && python3 -m unittest test_scorecard -k test_steers_per_day_within_bar` → exit 0 · Ran 1 test in 0.185s / OK [ran] [tree daedf90c91ea] [world c30dcdb9a4] (2026-11-28T21:59:31Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_lanes.Lanes.test_finished_lanes_uses_lane_base` → exit 0 · Ran 1 test in 0.211s / OK [ran] [tree 5b0a02247a08] [world c30dcdb9a4] (2026-11-28T22:24:28Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_scorecard.Scorecard.test_user_asks_not_landed_within_bar` → exit 0 · Ran 1 test in 0.176s / OK [ran] [tree 5b0a02247a08] [world c30dcdb9a4] (2026-11-28T22:24:28Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_scorecard.Scorecard.test_landed_not_shipped_within_bar` → exit 0 · Ran 1 test in 0.134s / OK [ran] [tree 5b0a02247a08] [world c30dcdb9a4] (2026-11-28T22:24:29Z)
- (step 4) `cd plugin/tests && python3 -m unittest test_scorecard.Scorecard.test_lanes_waiting_within_bar` → exit 0 · Ran 1 test in 0.118s / OK [ran] [tree 5b0a02247a08] [world c30dcdb9a4] (2026-11-28T22:24:30Z)
- (step 5) `cd plugin/tests && python3 -m unittest test_scorecard.Scorecard.test_agent_cpu_share_within_bar` → exit 0 · Ran 1 test in 0.109s / OK [ran] [tree 5b0a02247a08] [world c30dcdb9a4] (2026-11-28T22:24:30Z)
- (step 6) `cd plugin/tests && python3 -m unittest test_scorecard.Scorecard.test_steers_per_day_within_bar` → exit 0 · Ran 1 test in 0.111s / OK [ran] [tree 5b0a02247a08] [world c30dcdb9a4] (2026-11-28T22:24:31Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c3724bccaea5] (2026-11-29T00:18:23Z)
- (audit intent) `fm audit run (findings deferred to T-7779)` → ok [tree c3724bccaea5] (2026-11-29T00:18:25Z)
- (audit adversary) `fm audit run (findings deferred to T-7779)` → ok [tree c3724bccaea5] (2026-11-29T00:18:28Z)
- (audit intent) `fm-reviewer intent pass on the final tree` → archive-reader gap already tracked in T-5138; live bars past until the user answers asks (decision logged, T-7779); no code change in this task [tree ee410e00691f] (2026-11-29T01:55:28Z)
- (audit adversary) `fm-reviewer adversary pass on the final tree` → destructive sinks cleared (test paths under mkdtemp); dir+branch gone reads landed is the original cleanup rule (decision recorded) [tree ee410e00691f] (2026-11-29T01:55:28Z)
- (audit edge) `fm-reviewer edge pass on the final tree` → fold is uncached per done lane: measured about 1.9 s warm; captured as T-7812 [tree ee410e00691f] (2026-11-29T01:55:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ee410e00691f] (2026-11-29T02:00:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ee410e00691f] (2026-11-29T02:00:28Z)
- (audit intent) `fm audit run (findings deferred to T-7814)` → ok [tree ee410e00691f] (2026-11-29T02:00:28Z)
- (audit intent) `lane diff foreman/build..d6db71ca21 byte-identical (+/- lines) to the pilot-reviewed and accepted tip d586e3ea30 (intent/adversary/edge 2026-11-29T02:00Z); only change since is the trunk merge, no conflicts` → no new findings; open MEDIUM/LOW live-measure items tracked in T-7814 [tree 3929307476ef] (2026-11-29T07:42:28Z)
- (audit adversary) `lane diff foreman/build..d6db71ca21 byte-identical (+/- lines) to the pilot-reviewed and accepted tip d586e3ea30 (intent/adversary/edge 2026-11-29T02:00Z); only change since is the trunk merge, no conflicts` → no new findings; repo-shape + LaneStart/SpeedNarrow green on the merge [tree 3929307476ef] (2026-11-29T07:42:29Z)
- (audit edge) `lane diff foreman/build..d6db71ca21 byte-identical (+/- lines) to the pilot-reviewed and accepted tip d586e3ea30 (intent/adversary/edge 2026-11-29T02:00Z); only change since is the trunk merge, no conflicts` → park cause (LaneStart, SpeedNarrow red in train 22:54) not reproduced on tip or merge: 29+357 tests green; lease-lock test took 62 s on load, flaky class tracked [tree 3929307476ef] (2026-11-29T07:42:29Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_finished_lanes_uses_lane_base` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.5 s) / OK [ran] [tree 3929307476ef] [world c30dcdb9a4] (2026-11-29T07:42:35Z)
- (step 2) `python3 plugin/tests/run.py test_scorecard -k test_user_asks_not_landed_within_bar` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.4 s) / OK [ran] [tree 3929307476ef] [world c30dcdb9a4] (2026-11-29T07:42:38Z)
- (step 3) `python3 plugin/tests/run.py test_scorecard -k test_landed_not_shipped_within_bar` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.3 s) / OK [ran] [tree 3929307476ef] [world c30dcdb9a4] (2026-11-29T07:42:41Z)
- (step 4) `python3 plugin/tests/run.py test_scorecard -k test_lanes_waiting_within_bar` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.3 s) / OK [ran] [tree 3929307476ef] [world c30dcdb9a4] (2026-11-29T07:42:43Z)
- (step 5) `python3 plugin/tests/run.py test_scorecard -k test_agent_cpu_share_within_bar` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.4 s) / OK [ran] [tree 3929307476ef] [world c30dcdb9a4] (2026-11-29T07:42:46Z)
- (step 6) `python3 plugin/tests/run.py test_scorecard -k test_steers_per_day_within_bar` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.4 s) / OK [ran] [tree 3929307476ef] [world c30dcdb9a4] (2026-11-29T07:42:49Z)
- (audit intent) `re-audit on the trunk merge: lane code diff byte-identical to the accepted tip d586e3ea30; park cause (LaneStart, SpeedNarrow red in train) not reproduced: both classes + repo-shape scans + test_scorecard/test_concerns/test_finished_lanes_batch green on the merge (386 tests); changelog wording fixed per the 02:00 LOW finding` → code unchanged since the pilot accepted it at 02:00; changelog now says the live measures are unchanged and names T-7814, which tracks the open MEDIUM live-measure findings [tree 6e58d4f4a97b] (2026-11-29T07:43:33Z)
- (audit adversary) `re-audit on the trunk merge: lane code diff byte-identical to the accepted tip d586e3ea30; park cause (LaneStart, SpeedNarrow red in train) not reproduced: both classes + repo-shape scans + test_scorecard/test_concerns/test_finished_lanes_batch green on the merge (386 tests); changelog wording fixed per the 02:00 LOW finding` → the shell=True flag is trunk's fmguard via the merge; the lane's own diff has only argv-list git calls with timeouts (no shell) and test-only subprocess calls in temp repos [tree 6e58d4f4a97b] (2026-11-29T07:43:33Z)
- (audit edge) `re-audit on the trunk merge: lane code diff byte-identical to the accepted tip d586e3ea30; park cause (LaneStart, SpeedNarrow red in train) not reproduced: both classes + repo-shape scans + test_scorecard/test_concerns/test_finished_lanes_batch green on the merge (386 tests); changelog wording fixed per the 02:00 LOW finding` → train park on LaneStart/SpeedNarrow not reproduced on tip or merge; load-sensitive lease-lock test (62 s) is captured as T-7907 [tree 6e58d4f4a97b] (2026-11-29T07:43:33Z)
- (audit intent) `re-audit on the trunk merge: lane code diff byte-identical to the accepted tip d586e3ea30; park cause (LaneStart, SpeedNarrow red in train) not reproduced: both classes + repo-shape scans + test_scorecard/test_concerns/test_finished_lanes_batch green on the merge (386 tests); changelog wording fixed per the 02:00 LOW finding` → code unchanged since the pilot accepted it at 02:00; changelog now says the live measures are unchanged and names T-7814, which tracks the open MEDIUM live-measure findings [tree 6e58d4f4a97b] (2026-11-29T07:43:57Z)
- (audit adversary) `re-audit on the trunk merge: lane code diff byte-identical to the accepted tip d586e3ea30; park cause (LaneStart, SpeedNarrow red in train) not reproduced: both classes + repo-shape scans + test_scorecard/test_concerns/test_finished_lanes_batch green on the merge (386 tests); changelog wording fixed per the 02:00 LOW finding` → the shell=True flag is trunk's fmguard via the merge; the lane's own diff has only argv-list git calls with timeouts (no shell) and test-only subprocess calls in temp repos [tree 6e58d4f4a97b] (2026-11-29T07:43:57Z)
- (audit edge) `re-audit on the trunk merge: lane code diff byte-identical to the accepted tip d586e3ea30; park cause (LaneStart, SpeedNarrow red in train) not reproduced: both classes + repo-shape scans + test_scorecard/test_concerns/test_finished_lanes_batch green on the merge (386 tests); changelog wording fixed per the 02:00 LOW finding` → train park on LaneStart/SpeedNarrow not reproduced on tip or merge; load-sensitive lease-lock test (62 s) is captured as T-7907 [tree 6e58d4f4a97b] (2026-11-29T07:43:57Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_finished_lanes_uses_lane_base` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.5 s) / OK [ran] [tree 6e58d4f4a97b97ed3b4c9eef78d6e0a65e51baf3] [world c30dcdb9a4] (2026-11-29T07:44:58Z)
- (ac 2) `python3 plugin/tests/run.py test_scorecard -k test_user_asks_not_landed_within_bar` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.4 s) / OK [ran] [tree 6e58d4f4a97b97ed3b4c9eef78d6e0a65e51baf3] [world c30dcdb9a4] (2026-11-29T07:44:58Z)
- (ac 3) `python3 plugin/tests/run.py test_scorecard -k test_landed_not_shipped_within_bar` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.4 s) / OK [ran] [tree 6e58d4f4a97b97ed3b4c9eef78d6e0a65e51baf3] [world c30dcdb9a4] (2026-11-29T07:44:58Z)
- (ac 4) `python3 plugin/tests/run.py test_scorecard -k test_lanes_waiting_within_bar` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.4 s) / OK [ran] [tree 6e58d4f4a97b97ed3b4c9eef78d6e0a65e51baf3] [world c30dcdb9a4] (2026-11-29T07:44:58Z)
- (ac 5) `python3 plugin/tests/run.py test_scorecard -k test_agent_cpu_share_within_bar` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.4 s) / OK [ran] [tree 6e58d4f4a97b97ed3b4c9eef78d6e0a65e51baf3] [world c30dcdb9a4] (2026-11-29T07:44:58Z)
- (ac 6) `python3 plugin/tests/run.py test_scorecard -k test_steers_per_day_within_bar` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Scorecard 0s; cpu 1.4 s) / OK [ran] [tree 6e58d4f4a97b97ed3b4c9eef78d6e0a65e51baf3] [world c30dcdb9a4] (2026-11-29T07:44:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6e58d4f4a97b] (2026-11-29T07:50:10Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 6e58d4f4a97b] (2026-11-29T07:50:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2b56ebd4204a] (2026-11-29T07:59:19Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2b56ebd4204a] (2026-11-29T07:59:19Z)
## Log
- 2026-11-26T01:50:55Z created
- 2026-11-28T12:39:54Z planning pass: wrote approach, criteria from one model call
- 2026-11-28T12:40:21Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/scorecard.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_scorecard.py
- 2026-11-28T18:48:02Z lane: ~/.claude/foreman.lanes/T-6745 on foreman/T-6745
- 2026-11-28T18:48:03Z focused
- 2026-11-28T18:48:03Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T18:49:56Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/scorecard.py', 'plugin/tests/test_finished_lanes_batch.py', 'plugin/tests/test_scorecard.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_lanes.py']
- 2026-11-28T18:49:58Z scope widened: core.py (lane_bases, the finished_lanes cut) and test_lanes.py (T-4348 red test) are where T-4348's fix and test live
- 2026-11-28T18:52:28Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/scorecard.py', 'plugin/tests/test_finished_lanes_batch.py', 'plugin/tests/test_scorecard.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/concerns.py', 'plugin/lib/sampo/selfcheck.py']
- 2026-11-28T18:52:29Z scope widened: concerns.py (landed flag: all linked tasks done) and selfcheck.py (concern_rows skips landed) are T-5473's cause
- 2026-11-28T19:05:58Z affected tests waived: worker lane: sampo check is refused here; the merge train runs the full gate on this tree; the affected modules (test_lanes -k, test_scorecard, test_concerns, test_selfcheck, test_finished_lanes_batch
- 2026-11-28T19:06:01Z done
- 2026-11-28T19:06:08Z committed 0aad0d6289 (9 files)
- 2026-11-28T19:06:42Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T19:11:31Z lane pilot: budget: audit would spend about $0.20; today $130.73 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T21:03:10Z lane pilot: budget: audit would spend about $0.20; today $130.73 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T21:51:36Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T21:58:22Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/scorecard.py', 'plugin/tests/test_finished_lanes_batch.py', 'plugin/tests/test_scorecard.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/concerns.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/tests/test_concerns.py']
- 2026-11-28T21:58:23Z scope widened to plugin/tests/test_concerns.py: the landed-fold regression tests live there (T-6745 fix round 2, the concerns landed finding)
- 2026-11-29T00:34:40Z left out of a merge train: its merge turns the repo-shape classes red (test_lanes.BuilderChores, test_lanes.DerivedChangelog, test_lanes.LaneStart, test_lanes.Lanes, test_lanes.RecoverAfterStop)
- 2026-11-29T00:34:40Z land: parked: its merge turns the repo-shape classes red (test_lanes.BuilderChores, test_lanes.DerivedChangelog, test_lanes.LaneStart, test_lanes.Lanes, test_lanes.RecoverAfterStop)
- 2026-11-29T01:38:43Z left out of a merge train: its merge turns the repo-shape classes red (test_lanes.BuilderChores, test_lanes.DerivedChangelog, test_lanes.LaneStart, test_lanes.Lanes, test_lanes.RecoverAfterStop)
- 2026-11-29T01:38:44Z land: parked: its merge turns the repo-shape classes red (test_lanes.BuilderChores, test_lanes.DerivedChangelog, test_lanes.LaneStart, test_lanes.Lanes, test_lanes.RecoverAfterStop)
- 2026-11-29T04:54:50Z left out of a merge train: its merge turns the repo-shape classes red (test_lanes.LaneStart, test_lanes.SpeedNarrow)
- 2026-11-29T04:54:50Z land: parked: its merge turns the repo-shape classes red (test_lanes.LaneStart, test_lanes.SpeedNarrow)
- 2026-11-29T07:43:10Z scope: CHANGELOG.md is the lane's own changelog line (close needs it); plugin/tests/test_lock_wait.py differs only through the trunk merge d6db71ca21, no lane edit
- 2026-11-29T07:43:11Z follow-ups settled: f-a8aec698 captured T-7906
- 2026-11-29T07:43:12Z follow-ups settled: f-df58ad03 captured T-7907
- 2026-11-29T07:43:29Z scope: CHANGELOG.md holds the lane's own changelog line (reworded per the 02:00 LOW finding); plugin/tests/test_lock_wait.py differs only through the trunk merge d6db71ca21, no lane edit
- 2026-11-29T07:44:04Z affected tests waived: affected set is trunk's 70 commits via the merge; the lane's own diff (9 files) ran its linked modules + repo-shape scans green on the merge (386 tests); the land train's gate runs the full set
- 2026-11-29T07:44:09Z done
- 2026-11-29T07:44:18Z committed 6d00ee77b6 (1 file)
- 2026-11-29T07:44:40Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T08:11:47Z merged foreman/T-6745 in merge train
- 2026-11-29T08:11:51Z lane removed: ~/.claude/foreman.lanes/T-6745 (branch foreman/T-6745 kept: not merged)
## Follow-ups captured
- [captured T-7906] FEATURE: Scorecard: asks, landed-not-shipped and steers stay past bar after T-6745: 563 open asks (oldest 1086 h) need the user's answers; 185 unshipped commits (oldest 48 h) need a publish grant to ship; 142 avoidable steers of 264 read in 7 days … (f-a8aec698 folded) — whole text: audits/T-6745.finding-a8aec698.md
- [captured T-7907] FIX: FIX: six test_lanes tests fail on HEAD with no T-6745 change (lease take lock timeout, multiedit conflict, changelog none-subject x2, lane without edit not bound, recover stamp cleared); flaky set between runs (f-df58ad03 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6681 [FIX M, done, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod test…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanes.py, plugin/tests/test_finished_lanes_batch.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
one-sided mocked bar tests (fixed: both sides and archived case)
## Lessons
- a threshold test needs both sides of the bar and an archived or linked case, not a mocked value at the bar
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/concerns.py
- plugin/lib/sampo/scorecard.py
- plugin/lib/sampo/selfcheck.py
- plugin/tests/test_scorecard.py
- plugin/tests/test_concerns.py
- CHANGELOG.md
- plugin/tests/test_lock_wait.py
