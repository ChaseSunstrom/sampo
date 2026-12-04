---
id: T-6239
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/kalevala.py, plugin/lib/sampo/kalevala_levels.py, plugin/lib/sampo/kalevala_giant.py, plugin/tests/test_kalevala_depth.py, plugin/tests/test_kalevala_levels.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: discovered
created: 2026-11-23T07:09:24Z
updated: 2026-11-27T22:15:55Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_kalevala_depth.py -q, python3 -m pytest plugin/tests/test_kalevala_levels.py -q]
base: 2c1aeb27481e27b8fe7a43b4baf913167ffba4e1
base_tree: 08deb9a3a67d0dc63f408880ccc7625ebb9fe88b
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-27T21:41:47Z
plan0_scope: [plugin/lib/sampo/kalevala.py, plugin/lib/sampo/kalevala_levels.py, plugin/lib/sampo/kalevala_giant.py, plugin/tests/test_kalevala_depth.py, plugin/tests/test_kalevala_levels.py]
builder_model: haiku
review_tree: 0edb780ebfdd
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-27T22:05:51Z
returned_tip: ead1b1a789f869eaac3184ba1e7d7c2a02a06ead
reviewed_tip: 67b3ac0a1e8349136b574b965e7b5f525fbc49d6
accepted_tip: 67b3ac0a1e8349136b574b965e7b5f525fbc49d6
accepted_at: 1795817359.7
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-27T22:15:52Z
---
# Clear pass follow-ups (T-6227 landed with these LOWs): a .pyc gone between listing and unlink counts as cleared; the depth refusal names one bounded path; EMFILE names the fd limit; one level record type; a nested scratch repo test
## Raw request
> Clear pass follow-ups (T-6227 landed with these LOWs): a .pyc gone between listing and unlink counts as cleared; the depth refusal names one bounded path; EMFILE names the fd limit; one level record type; a nested scratch repo test
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a .pyc or folder removed by another process between the listing and its unlink counts as cleared, not a refusal — verify with `python3 plugin/tests/run.py test_lanepilot -k ClearRace`
- [x] the depth refusal names the same folder from _walk and _unlink_tree, cut to 300 characters; EMFILE refuses naming the fd limit — verify with `python3 plugin/tests/run.py test_lanepilot -k ClearDepth`
- [x] a scratch repo nested in another scratch repo clears both — verify with `python3 plugin/tests/run.py test_lanepilot -k ClearNested`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] FileNotFoundError as gone in _clear_cache and _unlink_tree
2. [x] _too_deep path and length; EMFILE message; a small named record for a walk level
3. [x] nested scratch repo test
## Resume here
<!-- auto -->
- 2026-11-27T21:56:35Z steps 3/3 done
- git: foreman/T-6239; 2 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k ClearRace` → exit 0 · Ran 4 tests in 1.4s (1 jobs, 16 at a time; slowest: ClearRace 0s; cpu 1.2 s) / OK [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:55:05Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k ClearDepth` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: ClearDepth 0s; cpu 1.4 s) / OK [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:55:07Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k ClearNested` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: ClearNested 0s; cpu 1.3 s) / OK [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:55:10Z)
- `python3 plugin/tests/run.py test_lanepilot -k Clear` → ✗ exit 1 · Ran 19 tests in 8.4s (4 jobs, 16 at a time; slowest: ClearTOCTOU 1s, ClearDepth 0s, ClearNested 0s; cpu 7.0 s) / FAILED (2 classes: test_lanepilot.ClearDepth, test_lanepilot.ClearRace) (start tree + this task's tests) [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:56:06Z)
- `python3 plugin/tests/run.py test_lanepilot -k Clear` → exit 0 · Ran 19 tests in 2.3s (4 jobs, 16 at a time; slowest: ClearTOCTOU 1s, ClearDepth 0s, ClearRace 0s; cpu 2.1 s) / OK [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:56:06Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k ClearRace` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: ClearRace 0s; cpu 1.3 s) / OK [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:56:16Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k ClearDepth` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: ClearDepth 0s; cpu 1.4 s) / OK [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:56:19Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k ClearNested` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: ClearNested 0s; cpu 1.3 s) / OK [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:56:21Z)
- (audit self) `Read the full lanepilot diff: the _Level walk/delete edges (FNF skip only; a link still fails O_NOFOLLOW with ELOOP and refuses; the caller's root fd is never closed by _walk); the child folder named in both walk and delete; EMFILE/ENFILE map to _FdLimit; all callers catch _Refused before the generic OSError.` → clean: no finding; 476 lanepilot tests green (three modules) [tree 4eec0e7a8e9b] (2026-11-27T21:56:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k ClearRace` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T21:56:16Z [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:57:13Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k ClearDepth` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T21:56:19Z [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:57:13Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k ClearNested` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T21:56:21Z [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:57:13Z)
- `python3 plugin/tests/run.py test_lanepilot -k Clear` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T21:56:06Z [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:57:13Z)
- (audit self) `self: full lanepilot diff read; 476 lanepilot tests green (test_lanepilot, test_lanepilot_fix, test_lanepilot_trigger); red->green proved on the start tree` → no findings [tree 4eec0e7a8e9b] (2026-11-27T21:57:13Z)
- `python3 plugin/tests/run.py test_lanepilot -k Clear` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T21:57:13Z [ran] [tree 4eec0e7a8e9b] [world c30dcdb9a4] (2026-11-27T21:57:37Z)
- (audit self) `self: full lanepilot diff read; 476 lanepilot tests green (test_lanepilot, test_lanepilot_fix, test_lanepilot_trigger); red->green proved on the start tree` → no findings [tree 4eec0e7a8e9b] (2026-11-27T21:57:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b01b139ef015] (2026-11-27T22:07:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0edb780ebfdd] (2026-11-27T22:09:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0edb780ebfdd] (2026-11-27T22:09:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0edb780ebfdd] (2026-11-27T22:09:15Z)
## Log
- 2026-11-23T07:09:24Z created
- 2026-11-27T12:28:39Z planning pass: scope plugin/lib/sampo/kalevala.py, plugin/lib/sampo/kalevala_levels.py, plugin/lib/sampo/kalevala_giant.py, plugin/tests/test_kalevala_depth.py, plugin/tests/test_kalevala_levels.py
- 2026-11-27T21:41:45Z lane: ~/.claude/foreman.lanes/T-6239 on foreman/T-6239
- 2026-11-27T21:41:47Z focused
- 2026-11-27T21:41:47Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-27T21:43:24Z set scope=['plugin/lib/sampo/kalevala.py', 'plugin/lib/sampo/kalevala_levels.py', 'plugin/lib/sampo/kalevala_giant.py', 'plugin/tests/test_kalevala_depth.py', 'plugin/tests/test_kalevala_levels.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanepilot.py']
- 2026-11-27T21:43:24Z scope widened to lanepilot.py and test_lanepilot.py: the clear pass lives there (_clear_cache, _unlink_tree, _walk); the planned kalevala files were a stale guess
- 2026-11-27T21:56:26Z NUMBERS: none: the clear pass runs once per round; the change adds one try per delete and no I/O
- 2026-11-27T21:57:42Z affected tests waived: workers can't run the full check in-lane; the affected set (67 files, 5146 s) is over the 1500 s close limit; sampo run gates at merge; 476 lanepilot tests are green
- 2026-11-27T21:57:45Z done
- 2026-11-27T21:57:53Z committed ead1b1a78 (3 files)
- 2026-11-27T22:05:51Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T22:15:52Z merged foreman/T-6239 in merge train
- 2026-11-27T22:15:55Z lane removed: ~/.claude/foreman.lanes/T-6239
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5041 [FEATURE M, active, 1 steps] Kalevala levels: one generic level type that selects among the setups below it, behind a signal floor (slice of T-4339)
- T-6831 [PERFORMANCE M, done, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson: …
- T-5331 [FEATURE M, done, 1 steps] Generation-process setups a level chooses among — lesson: A review finding's short summary must fit 60 chars; a shared-cache test run c…
- decision 2026-11-27: Widen the inventory walk to plugin/lib's top level; cap 242 measured (was 238 on the sampo package)
- similar past tasks were M: consider --tier M
- similar finished tasks took 1–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_kalevala.py, plugin/tests/test_kalevala_giant.py, plugin/tests/test_kalevala_landed.py, plugin/tests/test_kalevala_levels.py
## Preflight
Changed in scope since this was planned (2026-11-23): plugin/lib/sampo/kalevala.py; re-ground the plan against them before editing
## Files touched
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_lanepilot.py
