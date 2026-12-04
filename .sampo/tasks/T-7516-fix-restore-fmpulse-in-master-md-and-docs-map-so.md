---
id: T-7516
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-27T23:55:47Z
updated: 2026-11-28T08:51:52Z
asked: derived
base: da22fa33ec8a625093e5d2679744c612386d8c46
base_tree: f114e3b936f57b6139a87dba3e7b1e0174a09e35
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-27T23:55:51Z
plan0_scope: []
group: self-docs and doctor failures
pilot_for: tip:0067817474ad09330e4f69fbd87b002fc11f393f
review_tree: 4cf813dbfcd3
reviewed_tip: 0bb209513abea730a5624ea1e1a9d608553dd585
ptier: small
ptier_why: claimed S
accepted_tip: 0bb209513abea730a5624ea1e1a9d608553dd585
accepted_at: 1795827591.1
pilot_outcome: exception
pilot_reason: budget: audit would spend about $0.59; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
pilot_done_for: tip:0067817474ad09330e4f69fbd87b002fc11f393f
pilot_done_tip: 0067817474ad09330e4f69fbd87b002fc11f393f
pilot_done_at: 2026-11-28T00:59:51Z
lane_stop: merged 2026-11-28T01:09:08Z
resume_why: its builder stopped with nothing running in its lane for 3.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-28T04:45:14Z]
builder_model: haiku
verified: strong
unproven: [docs]
builder_returned: 2026-11-28T04:59:27Z
returned_tip: 8de0358a7b84a2b21ce5bed72ec8676f882d15b3
---
# FIX: restore fmpulse in MASTER.md and docs/map so the self docs check passes (T-5778 review round 2)
## Raw request
> FIX: restore fmpulse in MASTER.md and docs/map so the self docs check passes (T-5778 review round 2)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the real repo names every module in MASTER.md and docs/map (missing_modules is empty) — verify with `python3 -m unittest test_doctor -k self_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] restore the two fmpulse lines reverted in aa05305fa; add a test that every module is named; drop the CHANGELOG note
## Resume here
## Docs impact
## Verification evidence
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 899107322162] (2026-11-28T00:59:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 899107322162] (2026-11-28T00:59:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 899107322162] (2026-11-28T00:59:48Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_planning.py` → exit 0 · OK / T-0001 waits on the user (plan approval); skipped [ran] [tree 899107322162] [world c30dcdb9a4] (2026-11-28T04:51:38Z)
- `python3 -m unittest discover -s plugin/tests -p test_planning.py -k every_real_module` → exit 0 · Ran 1 test in 0.810s / OK (start tree + this task's tests) [ran] [tree 899107322162] [world c30dcdb9a4] (2026-11-28T04:51:48Z)
- `python3 -m unittest discover -s plugin/tests -p test_planning.py -k every_real_module` → exit 0 · Ran 1 test in 0.339s / OK [ran] [tree 899107322162] [world c30dcdb9a4] (2026-11-28T04:51:48Z)
- (audit self) `Read the task's own change, git diff 006781747 HEAD (MASTER.md +1 fmpulse line, docs/map/files-lib-8.md +1 fmpulse line, plugin/tests/test_planning.py +6 test). The test derives the repo root from its own path and asserts doctor.missing_modules(root) == []. Checked the line's module (plugin/lib/sampo/pulse.py) exists and is named in both files. Red: on 006781747 with this test, it fails with missing_modules -> ['pulse']. Green: HEAD passes; 35 test_planning tests pass. Not the lane-wide diff: audit prep's pre-audit hits (deleted tests, 37 assertions removed, cards) come from the branch being 8234 commits ahead of main, outside this task.` → OK: the change is three lines in docs and one test; no edge found: the test passes on the current tree and fails on the reverted one. Nothing to fix. [tree 899107322162] (2026-11-28T04:52:28Z)
- (ac 1) `python3 -m unittest test_doctor -k self_docs` → exit 0 · Ran 4 tests in 3.8s (2 jobs, 16 at a time; slowest: Checks 1s, CodeTreeDocs 1s; cpu 2.7 s) / OK [ran] [tree 899107322162] [world c30dcdb9a4] (2026-11-28T04:52:49Z)
- `python3 -m unittest discover -s plugin/tests -p test_planning.py` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T04:51:38Z [ran] [tree 899107322162] [world c30dcdb9a4] (2026-11-28T04:52:49Z)
- (audit self) `self: three-line docs restore plus one test; test red on the reverted tree (missing 'pulse'), green on HEAD; 35 test_planning tests OK` → no findings [tree 899107322162] (2026-11-28T04:52:49Z)
- `python3 -m unittest discover -s plugin/tests -p test_planning.py` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T04:52:49Z [ran] [tree 899107322162] [world c30dcdb9a4] (2026-11-28T04:54:45Z)
- (audit self) `self: three-line docs restore plus one test; test red on the reverted tree (missing 'pulse'), green on HEAD; 35 test_planning tests OK` → no findings [tree 899107322162] (2026-11-28T04:54:45Z)
- (ac 1) `python3 -m unittest test_doctor -k self_docs` → exit 0 · Ran 4 tests in 3.8s (2 jobs, 16 at a time; slowest: Checks 1s, CodeTreeDocs 1s; cpu 2.6 s) / OK [ran] [tree 4cf813dbfcd3cc397bd52182771467d24a666325] [world c30dcdb9a4] (2026-11-28T04:59:32Z)
## Log
- 2026-11-27T23:55:47Z created
- 2026-11-27T23:55:51Z focused
- 2026-11-27T23:55:51Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-27T23:55:58Z focused
- 2026-11-28T01:09:08Z merged foreman/T-5778 in merge train
- 2026-11-28T04:55:11Z affected tests waived: affected set is 680 test files, a full gate only runs at the land train. Ran the map/doc modules (test_doctor, test_docs, test_file_map_close, test_map_duplicate_path, test_map_fragments, test_mapmerg
- 2026-11-28T04:55:16Z done
- 2026-11-28T04:55:26Z committed 8de0358a7 (1 file)
- 2026-11-28T04:59:27Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T08:51:52Z lane removed: ~/.claude/foreman.lanes/T-5778
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7334 [FIX S, blocked, 1 steps] Every task close fails its self-docs gate: MASTER.md and docs/map name no skill safe-rename or train-triage (T-3857 added them), so T-57…
- T-7364 [FIX M, planned, 2 steps] Baseline red at 20c331568, self-docs: MASTER.md:669 names sampo run --service (not on trunk), doctor self-docs FAIL, file-map index line…
- T-7479 [FIX M, blocked, 1 steps] FIX: host-kill guard review round (T-6925 follow-up): POSIX classes, unknown pids, link and copy names, socket placeholders, hints, docs
- decision 2026-11-27: T-7334 close waives the affected-test set (72 files, ~4977 s over the 1500 s close limit): the change is text-only in MASTER.md and docs/map; test_d…
## Regression test
Red on the pre-restore tree 006781747 (MASTER.md and docs/map/files-lib-8.md without the fmpulse lines), with this test file: test_repo_master_names_every_real_module fails with missing_modules -> ['pulse']. Green on HEAD 7459df6a0: 1 test OK. The start tree already has the lines, so prove cannot show red there; this manual red run stands in.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- MASTER.md
- docs/map/files-lib-8.md
- plugin/tests/test_planning.py
- CHANGELOG.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/ops-5.md
- plugin/cards/git-ignore-add/card.json
- plugin/cards/git-ignore-add/check.py
- plugin/cards/git-ignore-add/gen.py
- plugin/cards/git-ignore-add/tests.json
- plugin/cards/json-remove-key/card.json
- plugin/cards/json-remove-key/check.py
- plugin/cards/json-remove-key/gen.py
- plugin/cards/json-remove-key/tests.json
- plugin/cards/json-set-key/card.json
- plugin/cards/json-set-key/check.py
- plugin/cards/json-set-key/gen.py
- plugin/cards/json-set-key/tests.json
- plugin/cards/md-append-bullet/card.json
- plugin/cards/md-append-bullet/check.py
- plugin/cards/md-append-bullet/gen.py
- plugin/cards/md-append-bullet/tests.json
- plugin/lib/fmlevelcache.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/drill.py
- plugin/lib/sampo/ideas.py
- plugin/lib/sampo/lanepilot.py
