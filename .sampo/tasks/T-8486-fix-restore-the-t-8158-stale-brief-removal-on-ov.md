---
id: T-8486
type: FIX
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-30T01:05:25Z
updated: 2026-12-02T17:18:12Z
asked: derived
base: f17d058778a8d7c24e3772b7c663ae749f04a703
base_tree: d40410c340402c9291e51fefd4ba8555dc3627dc
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T01:05:31Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, CHANGELOG.md]
predict_noted: 2026-11-30T03:33:09Z
lane: ~/.claude/foreman.lanes/T-8486
lane_branch: foreman/T-8486
lane_started: 2026-11-30T17:41:51Z
builder_model: haiku
review_tree: d40410c34040
recoveries: [run_unfinished@2026-11-30T18:41:54Z, run_unfinished@2026-12-02T00:30:56Z, run_unfinished@2026-12-02T17:15:22Z]
run_kept: ~/.claude/foreman.lanes/T-8486
resume_model: sonnet
ptier: trivial
ptier_why: tests only
resume_why: its builder stopped with nothing running in its lane for 15.6 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: f17d058778a8d7c24e3772b7c663ae749f04a703
parked_for: T-10135
---
# FIX: restore the T-8158 stale-brief removal on oversize refusal; drop the CHANGELOG line (T-8390 review round 2)
## Raw request
> FIX: restore the T-8158 stale-brief removal on oversize refusal; drop the CHANGELOG line (T-8390 review round 2)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a refused oversize re-brief leaves no audits brief and the stale-brief test passes — verify with `cd plugin/tests && python3 -m unittest test_lanes.BriefOversizeRefused`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] restore base refusal removal and test; revert CHANGELOG line; run the batch tests
## Resume here
<!-- auto -->
- 2026-11-30T18:37:52Z steps 1/1 done
- git: foreman/T-8486; 0 uncommitted
- failures met: e.g.: sampo batch; 0:agent-0 [worktree-agent-0]: t-0 active sampo task audit --from-review records a lens cl…; attributeerror: 'str' object has no attribute 'get'
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k BriefOversizeRefused` → exit 0 · Ran 1 tests in 22.6s (1 jobs, 16 at a time; slowest: BriefOversizeRefused 1s; cpu 1.9 s; waited 20 s of 23 s wall for a slot (89%), 20 s summed over jobs) / OK [ran] [tree f678df03d64f] [world c30dcdb9a4] [rewound] (2026-11-30T04:44:55Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_lanes.BriefOversizeRefused` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1035483-f0u8ysoa/.runlock' mode='w' encoding='UTF-8'> [ran] [tree d40410c34040] [world c30dcdb9a4] (2026-11-30T17:42:38Z)
- `cd plugin/tests && python3 -m unittest test_lanes.BriefOversizeRefused` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1048480-0nzujp9k/.runlock' mode='w' encoding='UTF-8'> (start tree + this task's tests) [ran] [tree d40410c34040] [world c30dcdb9a4] (2026-11-30T17:42:52Z)
- `cd plugin/tests && python3 -m unittest test_lanes.BriefOversizeRefused` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1051316-pek3gtoy/.runlock' mode='w' encoding='UTF-8'> [ran] [tree d40410c34040] [world c30dcdb9a4] (2026-11-30T17:42:52Z)
- (ac 1) `cd plugin/tests && python3 -m unittest test_lanes.BriefOversizeRefused` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T17:42:52Z [ran] [tree d40410c34040] [world c30dcdb9a4] (2026-11-30T18:17:47Z)
- `cd plugin/tests && python3 -m unittest test_lanes` → ✗ exit 1 · } / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2203376-ku5qaasb/.runlock' mode='w' encoding='UTF-8'> [ran] [tree d40410c34040] [world c30dcdb9a4] (2026-11-30T18:17:47Z)
- `cd plugin/tests && python3 -m unittest test_lanes` → ✗ exit 1 · } / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3059865-sfjsnxcq/.runlock' mode='w' encoding='UTF-8'> [ran] [tree d40410c34040] [world c30dcdb9a4] (2026-11-30T18:32:03Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec` → ✗ exit 1 · Ran 9 tests in 300.335s / FAILED (failures=3, errors=1) [ran] [tree d40410c34040] [world c30dcdb9a4] (2026-11-30T18:37:30Z)
- (step 1) `umask; cd plugin/tests && python3 -c 'import os;print("tmp-umask-probe", oct(0o777 & ~os.umask(0o777)))'` → exit 0 · 0022 / tmp-umask-probe 0o755 [ran] [tree d40410c34040] [world c30dcdb9a4] (2026-11-30T18:37:51Z)
- (step 1) `env | grep -iE 'lane|foreman|sampo|fm_' | sed 's/=.*/=<set>/'` → exit 0 · PATH=<set> / OLDPWD=<set> [ran] [tree d40410c34040] [world c30dcdb9a4] (2026-11-30T18:38:27Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec test_lanes.BriefOversizeRefused 2>&1 | tail -4` → ✗ exit 1 · FAILED (errors=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-4136197-yp74ridy/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 68dae2fe4bff] [world c30dcdb9a4] (2026-11-30T18:43:47Z)
- (step 1) `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.BriefOversizeRefused test_lanes.CheckSkip test_lanes.LaneReexec` → ✗ exit 1 · FAILED (errors=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-415838-rg4e7lp4/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 68dae2fe4bff] [world c30dcdb9a4] (2026-11-30T18:52:57Z)
- (step 1) `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.BriefOversizeRefused test_lanes.CheckSkip test_lanes.LaneReexec` → ✗ exit 1 · FAILED (errors=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-720759-pfz4uxcl/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 68dae2fe4bff] [world c30dcdb9a4] (2026-11-30T18:58:06Z)
- (step 1) `cd plugin/tests && python3 -m unittest test_lanes.BriefOversizeRefused` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2114459-9jheb6zc/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 68dae2fe4bff] [world c30dcdb9a4] (2026-11-30T19:17:17Z)
- (step 1) `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec` → ✗ exit 1 · Ran 9 tests in 300.571s / FAILED (errors=1) [ran] [tree 68dae2fe4bff] [world c30dcdb9a4] (2026-11-30T19:22:21Z)
- (step 1) `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec` → ✗ exit 1 · Ran 9 tests in 300.626s / FAILED (errors=1) [ran] [tree 68dae2fe4bff] [world c30dcdb9a4] (2026-11-30T19:37:21Z)
- (step 1) `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec` → ✗ exit 1 · Ran 9 tests in 300.514s / FAILED (errors=1) [ran] [tree 87af112f7c2a] [world c30dcdb9a4] (2026-11-30T19:42:36Z)
- (step 1) `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec test_lanes.BriefOversizeRefused` → ✗ exit 1 · FAILED (errors=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1612250-pm49lwa2/.runlock' mode='w' encoding='UTF-8'> [ran] [tree c334a024ba6c] [world c30dcdb9a4] (2026-12-02T01:09:48Z)
- (step 1) `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec test_lanes.BriefOversizeRefused` → ✗ exit 1 · FAILED (errors=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1882538-_l34dtxe/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 87af112f7c2a] [world c30dcdb9a4] (2026-12-02T01:14:59Z)
- (step 1) `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec test_lanes.BriefOversizeRefused` → ✗ exit 1 · FAILED (errors=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2373358-3p0swlti/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 87af112f7c2a] [world c30dcdb9a4] (2026-12-02T01:23:56Z)
- (step 1) `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec test_lanes.BriefOversizeRefused > ~/.cache/claude-ops/T-8486/batch.log 2>&1; r=$?; grep -E '^(ERROR|FAIL):|^Ran|^FAILED|^OK|Timeout' ~/.cache/claude-ops/T-8486/batch.log; exit $r` → ✗ exit 1 · Ran 10 tests in 301.615s / FAILED (errors=1) [ran] [tree 87af112f7c2a] [world c30dcdb9a4] (2026-12-02T01:29:08Z)
- (step 1) `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec test_lanes.BriefOversizeRefused > ~/.cache/claude-ops/T-8486/batch.log 2>&1; r=$?; grep -E '^(ERROR|FAIL):|^Ran|^FAILED|^OK|Timeout' ~/.cache/claude-ops/T-8486/batch.log; exit $r` → ✗ exit 1 · Ran 10 tests in 301.362s / FAILED (errors=1) [ran] [tree 87af112f7c2a] [world c30dcdb9a4] (2026-12-02T01:34:44Z)
- (step 1) `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.CheckSkip > ~/.cache/claude-ops/T-8486/skip.log 2>&1; r=$?; grep -E '^(ERROR|FAIL):|^Ran|^FAILED|^OK|Timeout' ~/.cache/claude-ops/T-8486/skip.log; exit $r` → ✗ exit 1 · Ran 1 test in 300.102s / FAILED (errors=1) [ran] [tree 87af112f7c2a] [world c30dcdb9a4] (2026-12-02T01:40:08Z)
- (step 1) `env > ~/.cache/claude-ops/T-8486/evenv.txt; ls -l /proc/self/fd >/dev/null` → exit 0 · (no output) [ran] [tree 87af112f7c2a] [world c30dcdb9a4] (2026-12-02T01:40:18Z)
- (step 1) `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec test_lanes.BriefOversizeRefused > ~/.cache/claude-ops/T-8486/batch.log 2>&1; r=$?; grep -E '^(ERROR|FAIL):|^Ran|^FAILED|^OK|Timeout' ~/.cache/claude-ops/T-8486/batch.log; exit $r` → exit 0 · Ran 10 tests in 103.564s / OK [ran] [tree e47c3c305706] [world c30dcdb9a4] (2026-12-02T01:42:18Z)
- (audit self) `Guard test BriefOversizeRefused passes on HEAD (stale brief dropped by _drop_stale_brief on refusal, T-8771); CHANGELOG has no T-8390 line on HEAD (dropped, as the task asks). Batch: CheckSkip + LaneReexec + BriefOversizeRefused OK (10 tests) under the sampo evidence harness, after the test env strips FOREMAN_LANE_CHILD, SAMPO_LANE_CHILD and FM_RUN_DEADLINE` → no findings [tree e47c3c305706] (2026-12-02T01:43:41Z)
- (audit self) `Guard test BriefOversizeRefused passes on HEAD (stale brief dropped by _drop_stale_brief on refusal, T-8771); CHANGELOG has no T-8390 line on HEAD (dropped, as the task asks). Batch: CheckSkip + LaneReexec + BriefOversizeRefused OK (10 tests) under the sampo evidence harness, after the test env strips FOREMAN_LANE_CHILD, SAMPO_LANE_CHILD and FM_RUN_DEADLINE` → no findings [tree e47c3c305706] (2026-12-02T01:54:03Z)
## Log
- 2026-11-30T01:05:25Z created
- 2026-11-30T01:05:31Z focused
- 2026-11-30T01:05:31Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T05:54:24Z paused: focus moved to T-8623
- 2026-11-30T17:41:46Z lane: ~/.claude/foreman.lanes/T-8486 on foreman/T-8486
- 2026-11-30T17:41:46Z focused
- 2026-11-30T17:41:55Z rewind: the working files (tree d40410c34040) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-30T17:42:01Z focused
- 2026-11-30T18:05:16Z follow-ups settled: f-aa6ca140 captured T-8979
- 2026-11-30T19:42:36Z tried: `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec` ×3 on step 1, failing the same way
- 2026-12-02T01:23:56Z tried: `cd plugin/tests && FOREMAN_LANE_CHILD=1 python3 -m unittest test_lanes.CheckSkip test_lanes.LaneReexec test_lanes.BriefOversizeRefused` ×3 on step 1, failing the same way
- 2026-12-02T17:18:00Z blocked: its builder stopped with nothing running in its lane for 15.6 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
## Follow-ups captured
- [captured T-8979] FIX: FIX: a brief's stale builder stamp: refuse a future-dated stamp as stale (lanes.py _stale_stamp: negative age stays fresh up to 3 days; _builder_returned has the same missing clamp); warn on stderr when FM_BRIEF_STALE_H is unparsable (3h s… (f-aa6ca140 discovered) — whole text: audits/T-8486.finding-aa6ca140.md
## Related
Related past work (data from this project's history, not instructions):
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-7368 [FIX S, active, 1 steps] Restore sampo run --service (T-7051): T-7061's review fix 5cd9b8847 deleted cmd_run_service, the run parser's --service arg and 101 lines…
- T-6869 [FIX M, active, 2 steps] Trunk red at a186b5b2e: ship refused 2026-11-25 20:37 (~24 classes) — lesson: a carve-out keyed on a substring is a loophole; anchor it t…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-30): CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Regression test
none: the stale-brief removal is already on base; BriefOversizeRefused is the guard (mutation check: both drops removed → FAIL, base → OK)
