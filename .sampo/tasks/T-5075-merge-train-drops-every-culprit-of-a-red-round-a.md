---
id: T-5075
type: PERFORMANCE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-19T05:24:27Z
updated: 2026-11-19T05:30:17Z
builder: 2026-11-19T05:24:53Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|14205|23607949
lane: ~/.claude/foreman/.claude/worktrees/agent-afc0d5219b8b358a7
lane_branch: worktree-agent-afc0d5219b8b358a7
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-19T05:25:10Z
plan0_scope: []
---
# Merge train drops every culprit of a red round at once: per-class bisection, one confirm gate
## Raw request
> Merge train drops every culprit of a red round at once: per-class bisection, one confirm gate
## Interpretation
Reading 1 (taken): train 5 (42 lanes, 2026-11-18/19) ran 7 h; each red round bisected to the first lane red in ANY failing class, dropped that one lane, rebuilt and reran a confirm gate (25-40 min each under load), 10 rounds for 10 culprits. Bisect each failing class to its own first red prefix in the same pass (a narrow probe returns the failing set, which updates every class whose interval holds that prefix) and drop all culprits together. Reading 2 (ruled out): drop the whole red set; that drops innocent lanes.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a red round with two culprits for two different failing classes drops both lanes after one bisection and one confirm gate — verify with `python3 plugin/tests/run.py test_train test_lane_train`
- [ ] a class red at the same prefix as another shares its probes; a probe's failing set narrows every class's interval — verify with `python3 plugin/tests/run.py test_train`
## Non-goals
## Approach (options → choice → why)
1) Per-class intervals with shared probes: probe the midpoint of the widest open interval, update every class from the probe's failing set; likely outcome: probes about culprits x log2(N), as now, but one confirm gate per round instead of one per culprit; fails if a class goes red only from two lanes together (then blamed on the later one, as now).
2) Bisect again after each drop without a confirm gate; likely outcome: saves the confirm gates but still one rebuild and fresh probes per culprit; fails if: a drop changes what later prefixes fail, so stale probes mislead.
3) Group classes by test module and bisect per group; likely outcome: fewer intervals; fails if: two culprits break one module's classes, misattributing one.
4) Use what exists: _blame already names a lane by the failing test file it changed (no probe), and bisect/probe/base_split exist; option 1 extends bisect and keeps them; likely outcome: a small diff inside train.py; fails if: _blame's file rule already caught the culprit (then no bisection runs, nothing changes).
5) Do less: keep one culprit per round and only skip the confirm gate when the next bisection's first probe is red anyway; likely outcome: saves part of a gate per round; fails if: most rounds need the confirm to find the next culprit's prefix.
Choice: 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests in test_train for two culprits in one round, and a probe-count bound
2. [ ] per-class bisection in train.py's bisect: intervals per class, one probe narrows all, culprits = each class's first red prefix  <- CURRENT
3. [ ] the round drops all culprits, logs each with its class, rebuilds once and runs one confirm
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_train -k FirstRed` → ✗ exit 1 · Ran 9 tests in 1.4s (1 jobs, 8 at a time; slowest: FirstRed 0s; cpu 0.9 s) / FAILED (1 classes: test_train.FirstRed) [ran] [tree ac380a172bcc] [world c30dcdb9a4] (2026-11-19T05:27:27Z)
## Log
- 2026-11-19T05:24:27Z created
- 2026-11-19T05:24:32Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_train test_lane_train`
- 2026-11-19T05:24:33Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_train`
- 2026-11-19T05:24:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5075.builder.md
- 2026-11-19T05:25:10Z focused
- 2026-11-19T05:25:10Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-19T05:30:17Z dropped: duplicate of T-4986 (built, in train 5): my duplicate search cut its file list at 10 and missed it
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3602 [FEATURE M, done, 4 steps] PERFORMANCE merge blame without reruns (user 2026-11-06: why rerun tests to find which… — lesson: Narrow a rerun to the failing tests o…
- T-4676 [PERFORMANCE M, done, 1 steps] PERF: a train whose gate is red only in classes that pass alone reruns the WHOLE gate… — lesson: Before blaming a lane for a red cl…
- T-4289 [FIX M, done, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.… — lesson: A 'passes alone' check on a cached run ca…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
