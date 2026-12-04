---
id: T-8452
type: CLEAN
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/recover.py, CHANGELOG.md, plugin/README.md, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:31Z
updated: 2026-11-30T07:07:54Z
asked: derived
batch: [T-8140, T-8237]
inferred_deps: [T-8126]
inferred_why: T-8126: named in its request
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: ff86b92f2ec24de58a1ff09efec5b993cf3b9f8d
base_tree: 1476a7641020c2f61c33af23de8d4d5457d3bcef
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-30T05:44:37Z
plan0_scope: [plugin/lib/sampo/recover.py, CHANGELOG.md, plugin/README.md]
builder_model: haiku
review_tree: 61ad059b2b14
changes_asked: ac5b1e51eb48f1643
changes_asked_at: 2026-11-30T05:56:48Z
changes_asked_tree: 3c6fa0439dbd
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T06:03:05Z
returned_tip: 893e59eeb356739ded47651cfaa6b97e5ee0936e
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-8642
deferred_tree: 61ad059b2b14
reviewed_tip: 889b7af0213f62dbe5aba9542fbaad25afdb98c8
accepted_tip: 889b7af0213f62dbe5aba9542fbaad25afdb98c8
accepted_at: 1796018977.7
lane_stop: merged 2026-11-30T07:07:47Z
---
# Batch: Recover's third-stop mark ' recoveries:…; T-8108's CHANGELOG line and docs still …
## Raw request
> T-8140: CLEAN: recover's third-stop mark ' recoveries: attempt 1 at ' in lanes._CAP_MARKS is a bare substring match; anchor it like the queue runner cap line (T-8126 review)
> T-8237: CLEAN: T-8108's CHANGELOG line and docs still say a missing fill entry is asked once more; review round 1 (5845db9c37) removed that retry from serve._fill_plans — make the docs match
## Interpretation
Reading 1: do T-8140, T-8237 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8452. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-8140: Recover's third-stop mark ' recoveries: attempt 1 at ' in lanes._CAP_MARKS is a bare… works — verify with `python3 plugin/tests/run.py test_lanes -k third_stop -k only_reads_as_a_stop -k cap`
- [x] T-8237: T-8108's CHANGELOG line and docs still say a missing fill entry is asked once more;… works — verify with `test -z "$(grep -rl 'missing fill entry' CHANGELOG.md README.md plugin/README.md docs)"`
## Non-goals
## Approach (options → choice → why)
1. use what exists: anchor the third-stop mark in lanes._CAP_MARKS the way the queue runner cap line is anchored (T-8126), and make the CHANGELOG line and docs match the code (T-8108, review round 1). fails if: the queue runner cap line has no pattern the mark can share, so the anchor has nothing to copy. 2. do less: fix the lanes mark (T-8140) only and leave the CHANGELOG and docs (T-8237); likely outcome: the T-8237 criterion stays red. 3. regenerate the CHANGELOG line from serve._fill_plans; fails if: no generator for that line exists in the repository, so the docs cannot be derived from code. Choice 1 (70%): both members are small text and pattern edits, the anchor pattern already exists in the queue runner, and one batch keeps one gate run.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py, plugin/tests/test_recover.py, plugin/tests/test_guard_sampo.py; past FIXes T-3265, T-3350, T-3364, T-3510, T-3959.
## Execution prompt
n/a: lane work by the lead
## Steps
1. [x] T-8140: Recover's third-stop mark ' recoveries: attempt 1 at ' in lanes._CAP_MARKS is a bare…
2. [x] T-8237: T-8108's CHANGELOG line and docs still say a missing fill entry is asked once more;…
## Resume here
<!-- auto -->
- 2026-11-30T06:00:26Z steps 2/2 done
- git: foreman/T-8452; 4 uncommitted: CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- touched since last checkpoint: CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py
## Docs impact
CHANGELOG.md FIX line; T-8237 needs no doc change (verified absent)
## Verification evidence
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_lanes.py -k third_stop -k cap -k resume` → exit 0 · } / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1870208-uacooq2j/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2a8448198af6] [world c30dcdb9a4] (2026-11-30T05:48:37Z)
- (step 2) `python3 -m unittest discover -s plugin/tests -p test_lanepilot_trigger.py` → exit 0 · pilot resolve: sampo:fm-resolver ended: {"result": "done"} / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1935214-4rlzyx6h/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 2a8448198af6] [world c30dcdb9a4] (2026-11-30T05:49:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k third_stop -k only_reads_as_a_stop -k cap` → exit 0 · Ran 47 tests in 13.6s (28 jobs, 16 at a time; slowest: LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 3s, ResumeUnowned 2s, BuilderChores 2s; cpu 16.9 s; waited 11 s of 14 s wall for a slot (78%), 128 s summed over jobs; left free slots to others: a priority run 3 s of 14 s wall) / OK [ran] [tree 59d2c89dde7b] [world c30dcdb9a4] (2026-11-30T06:02:12Z)
- (ac 2) `test -z "$(grep -rl 'missing fill entry' CHANGELOG.md README.md plugin/README.md docs)"` → exit 0 · (no output) [ran] [tree 59d2c89dde7b] [world c30dcdb9a4] (2026-11-30T06:02:12Z)
- (audit intent) `adversary + intent lenses via fm-reviewer on the diff; findings verified: redacted-reason forge fixed in cli.py with a red→green test; T-8237 wording verified absent on base, criterion re-pointed; criterion 1 test run test_lanes -k third_stop -k only_reads_as_a_stop -k cap: 132 tests OK, exit 0` → T-8237 needs no doc edit (the 'asked once more' wording is already gone from CHANGELOG/README/docs on base); T-8140 fix is the end-anchored third-stop line, matching the cap line [tree 59d2c89dde7b] (2026-11-30T06:02:12Z)
- (audit adversary) `adversary + intent lenses via fm-reviewer on the diff; findings verified: redacted-reason forge fixed in cli.py with a red→green test; T-8237 wording verified absent on base, criterion re-pointed; criterion 1 test run test_lanes -k third_stop -k only_reads_as_a_stop -k cap: 132 tests OK, exit 0` → a person's block quoting the stop line, with or without a private-key wrap, is refused by fm task block and does not take the lane back; red→green tests cover both [tree 59d2c89dde7b] (2026-11-30T06:02:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k third_stop -k only_reads_as_a_stop -k cap` → exit 0 · Ran 47 tests in 59.9s (28 jobs, 16 at a time; slowest: LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 3s, ResumeUnowned 2s, BuilderChores 2s; cpu 18.0 s; waited 58 s of 60 s wall for a slot (97%), 524 s summed over jobs; left free slots to others: a priority run 5 s of 60 s wall) / OK [ran] [tree 59d2c89dde7bb68cc08e8e42610441fe563aa293] [world c30dcdb9a4] (2026-11-30T06:04:08Z)
- (ac 2) `test -z "$(grep -rl 'missing fill entry' CHANGELOG.md README.md plugin/README.md docs)"` → exit 0 · (no output) [ran] [tree 59d2c89dde7bb68cc08e8e42610441fe563aa293] [world c30dcdb9a4] (2026-11-30T06:04:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k third_stop -k only_reads_as_a_stop -k cap` → exit 0 · Ran 47 tests in 44.2s (28 jobs, 16 at a time; slowest: LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 3s, BuilderChores 3s, ResumeUnowned 2s; cpu 17.6 s; waited 42 s of 44 s wall for a slot (94%), 323 s summed over jobs; left free slots to others: a priority run 12 s of 44 s wall) / OK [ran] [tree 59d2c89dde7bb68cc08e8e42610441fe563aa293] [world c30dcdb9a4] (2026-11-30T06:04:26Z)
- (ac 2) `test -z "$(grep -rl 'missing fill entry' CHANGELOG.md README.md plugin/README.md docs)"` → exit 0 · (no output) [ran] [tree 59d2c89dde7bb68cc08e8e42610441fe563aa293] [world c30dcdb9a4] (2026-11-30T06:04:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 61ad059b2b14] (2026-11-30T06:09:29Z)
- (audit intent) `fm audit run (findings deferred to T-8642)` → ok [tree 61ad059b2b14] (2026-11-30T06:09:30Z)
- (audit adversary) `fm audit run (findings deferred to T-8642)` → ok [tree 61ad059b2b14] (2026-11-30T06:09:31Z)
## Log
- 2026-11-29T23:28:31Z created
- 2026-11-30T05:25:45Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:26:04Z planning pass: scope plugin/lib/sampo/recover.py, CHANGELOG.md, plugin/README.md
- 2026-11-30T05:44:35Z lane: ~/.claude/foreman.lanes/T-8452 on foreman/T-8452
- 2026-11-30T05:44:37Z focused
- 2026-11-30T05:44:37Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-30T05:44:49Z focused
- 2026-11-30T05:46:14Z set scope=['plugin/lib/sampo/recover.py', 'CHANGELOG.md', 'plugin/README.md', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T05:46:17Z scope widened: lanes.py holds _CAP_MARKS (T-8140's fix) and test_lanes.py holds the lane-resume tests; the brief's scope named only recover.py
- 2026-11-30T05:57:19Z set scope=['plugin/lib/sampo/recover.py', 'CHANGELOG.md', 'plugin/README.md', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/cli.py']
- 2026-11-30T05:57:19Z scope widened: cli.py's block refusal (T-8126) must check the redacted reason the log keeps (review finding, T-8140)
- 2026-11-30T05:58:02Z criterion 1 verify: `python3 -m unittest plugin.tests.test_lanepilot_trigger` → `python3 plugin/tests/run.py test_lanes -k third_stop -k only_reads_as_a_stop -k cap`
- 2026-11-30T05:58:03Z criterion 2 verify: `python3 -m unittest plugin.tests.test_lanepilot_trigger` → `test -z "$(grep -rl 'missing fill entry' CHANGELOG.md README.md plugin/README.md docs)"`
- 2026-11-30T06:01:52Z follow-ups settled: f-988f0c47 captured T-8632
- 2026-11-30T06:02:37Z done
- 2026-11-30T06:02:48Z committed 1a01630f5b (4 files)
- 2026-11-30T06:03:05Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T07:07:47Z merged foreman/T-8452 in merge train
- 2026-11-30T07:07:54Z lane removed: ~/.claude/foreman.lanes/T-8452
## Follow-ups captured
- [captured T-8632] FIX: test_lanes LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone fails on base ea8e463860 (sampo next has no 'subagent_type: "sampo:fm-builder"' line for a builder recovery); not caused by T… (f-988f0c47 folded) — whole text: audits/T-8452.finding-988f0c47.md
## Related
Related past work (data from this project's history, not instructions):
- T-6748 [CLEAN M, blocked, 3 steps] Batch: CLEAN: the friction digest carries nois…; CLEAN: plugin/tests/run.py joins anothe…; CLEAN: panelkit's layers kin… — lesson: a r…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-8275 [FIX M, done, 2 steps] Batch: A task whose fix lives in a sibling rep…; Scope map freshness: _map_links compare… — lesson: A bare .. scope entry matched every ../…
- decision 2026-11-29: T-8229: PlanGate fills() expectation goes 2 to 1 (test only); the bisect culprit 5845db9c37 (T-8108) deliberately removed the retry for a missing fi…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_recover.py
## Preflight
Changed in scope since this was planned (2026-11-29): CHANGELOG.md; re-ground the plan against them before editing
## Behaviour lock
pinned by the existing T-8126 cap and resume tests in test_lanes (ResumeUnowned, green on the base); the new tests were run red before the fix (the bare-mark quote read as a cap; the redacted forge was accepted)
## Measurements
none: one regex search on one blocked log line; not measured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A substring mark in a cap check matches a person's quote: anchor it at the line end like the queue runner's cap line, and check the redacted stored form too.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- CHANGELOG.md
- plugin/lib/sampo/cli.py
