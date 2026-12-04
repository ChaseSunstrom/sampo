---
id: T-5973
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-5709]
source: user
created: 2026-11-22T20:24:04Z
updated: 2026-11-22T21:11:20Z
asked: derived
builder_model: sonnet
base: 83bd4c986900e2aed24ded599b8a6837064a2200
base_tree: a25281a829c61740c4a85bac8e10f32308d2c1de
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T20:24:41Z
plan0_scope: []
pilot_for: 2026-11-22T20:55:15Z
review_tree: ae7c33d8eaad
changes_asked: aa69379ae391a0bd6
changes_asked_at: 2026-11-22T20:39:02Z
changes_asked_tree: ae7c33d8eaad
builder_returned: 2026-11-22T20:55:15Z
reviewed_tip: 34e15bea407b534c1cfd44496f38cfb34424d944
ptier: normal
ptier_why: claimed M; 9 files; 1245 changed lines; no linked test for plugin/data/targets.json, plugin/lib/sampo/cli.py, plugin/lib/sampo/cost.py, 2 left out
accepted_at: 1795380924.6
lane_stop: merged 2026-11-22T21:01:52Z
verified: strong
unproven: [docs]
---
# Targets for what the user had to steer on: push lag, lead context per turn, compactions per day, Sampo's disk footprint, steers per day, and tokens per change from the per-lane cost reader
## Raw request
> Targets for what the user had to steer on: push lag, lead context per turn, compactions per day, Sampo's disk footprint, steers per day, and tokens per change from the per-lane cost reader
## Interpretation
user 2026-11-22: 'every single message I have sent, I shouldn't have needed to, sampo should have figured it out and fixed it and improved itself on its own, without my steers ... including making you cheaper and more efficient'. Grounded: the outcome targets (T-5709, plugin/data/targets.json) file a task and lead Next on a regression, but only 6 exist and none saw what the user saw: origin main had no code push from 2026-11-20 13:13 to 2026-11-22 (a ship died silently at 13:08), tokens_per_change reads 'no cost cache yet' although sampo cost --per-lane (T-5950) measures it, and nothing watches lead context per turn (180,568 median cache read), compactions, disk growth or steers. Reading 1 (chosen): add a target for each thing a steer named, with readers over data Sampo already has. Reading 2: a dashboard only; ruled out, a page nobody reads files no task.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo targets lists push_lag, lead_context, compactions, disk_growth and steers with values from fixtures, tokens_per_change is measured from the per-lane cost reader, and a push_lag breach in a fixture repo files one task — verify with `python3 plugin/tests/run.py test_targets`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: targets.json rows with readers over data Sampo has: push_lag (hours since the oldest trunk commit whose patch origin main lacks, git cherry; target 2), lead_context (median cache read per lead turn from the transcripts the cost reader parses; target 100k), compactions (compaction summaries per session-day; target 1), disk_growth (sampo tidy --report's Sampo-owned bytes, change per day; target 0), steers (T-5222's steer meter, user-only prompts per T-2247, per day; target 1); tokens_per_change reads the per-lane cost reader (T-5950). fails if: a source is missing on a fresh machine (shown unmeasured, never ok). 2) One composite score. fails if: a breach can't name its fix. 3) Do less: only push_lag and tokens_per_change. fails if: context and compactions, the user's latest asks, stay unwatched. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first per reader over fixtures; then the rows in targets.json
## Resume here
<!-- auto -->
- 2026-11-22T20:52:47Z steps 1/1 done
- git: worktree-agent-a39503355b9fbe9e4; 6 uncommitted: plugin/data/targets.json, plugin/lib/sampo/cost.py, plugin/lib/sampo/steermeter.py, plugin/lib/sampo/targets.py, plugin/tests/test_cost.py, plugin/tests/test_targets.py
- touched since last checkpoint: plugin/lib/sampo/cost.py, plugin/data/targets.json, plugin/lib/sampo/targets.py, plugin/tests/test_targets.py, plugin/tests/test_cost.py
## Docs impact
docs/map/files-lib-5.md, docs/map/files-lib-8.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_targets 2>&1 | tail -80` → ✗ exit 1 · Ran 45 tests in 5.9s (3 jobs, 16 at a time; slowest: Steered 1s, Targets 1s, Capture 0s; cpu 6.3 s) / FAILED (2 classes: test_targets.Steered, test_targets.Targets) [ran] [tree d8042c37f17b] [world c30dcdb9a4] (2026-11-22T20:33:56Z)
- (ac 1) `python3 plugin/tests/run.py test_targets 2>&1 | tail -40` → exit 0 · Ran 45 tests in 5.0s (3 jobs, 16 at a time; slowest: Steered 1s, Targets 1s, Capture 0s; cpu 5.4 s) / OK [ran] [tree 6aefc2dbea46] [world c30dcdb9a4] (2026-11-22T20:35:07Z)
- (step 1) `python3 plugin/tests/run.py test_targets 2>&1 | tail -40` → exit 0 · Ran 45 tests in 5.0s (3 jobs, 16 at a time; slowest: Steered 1s, Targets 1s, Capture 0s; cpu 5.4 s) / OK [ran] [tree 6aefc2dbea46] [world c30dcdb9a4] (2026-11-22T20:35:07Z)
- (step 1) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: Capture 0s; cpu 2.5 s); 44 more green in the cache / OK [ran] [tree 6aefc2dbea46] [world c30dcdb9a4] (2026-11-22T20:35:11Z)
- (ac 1) `python3 plugin/tests/run.py test_targets 2>&1 | tail -60` → ✗ exit 1 · Ran 45 tests in 8.9s (3 jobs, 16 at a time; slowest: Targets 2s, Steered 1s, Capture 0s; cpu 8.4 s) / FAILED (1 classes: test_targets.Steered) [ran] [tree 210d49e3e233] [world c30dcdb9a4] (2026-11-22T20:49:57Z)
- (ac 1) `python3 plugin/tests/run.py test_targets 2>&1 | tail -80` → ✗ exit 1 · Ran 63 tests in 7.2s (3 jobs, 16 at a time; slowest: Steered 3s, Targets 2s, Capture 0s; cpu 7.8 s) / FAILED (1 classes: test_targets.Steered) [ran] [tree dd3108cc20fb] [world c30dcdb9a4] (2026-11-22T20:52:25Z)
- (step 1) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: Capture 0s; cpu 2.9 s); 62 more green in the cache / OK [ran] [tree ccf08a6fcf7d] [world c30dcdb9a4] (2026-11-22T20:54:54Z)
- (step 2) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 6 tests in 7.5s (5 jobs, 16 at a time; slowest: Speed 0s, BoardIdeas 0s, RoundF 0s; cpu 7.4 s); 70 more green in the cache / OK [ran] [tree ccf08a6fcf7d] [world c30dcdb9a4] (2026-11-22T20:55:02Z)
- (audit intent) `fm-reviewer round 1 (sonnet) + builder fix round 34e15bea4` → met: five targets listed with fixture values, tokens_per_change from cost.per_lane, a push_lag breach files one task; test_targets 46 OK, test_cost 76 OK [tree ccf08a6fcf7d] (2026-11-22T20:55:22Z)
- (audit edge) `fm-reviewer: inline heavy run, stale cache, steers span, unbounded push_lag log, transcript races` → fixed: hand run prints last values and spawns; per-reader 90 s deadline; 6 h staleness reads unmeasured with source named; steers over the span covered; push_lag from oldest git cherry +, capped 5000; open() guarded, uuid dedupe. Residual: SIGALRM deadline only on the main thread [tree ccf08a6fcf7d] (2026-11-22T20:55:22Z)
- (audit adversary) `fm-reviewer: private paths, hosts or secrets in notes, logs or output` → held: notes carry counts, sizes or exception type names; the heavy log holds an exit line only [tree ccf08a6fcf7d] (2026-11-22T20:55:23Z)
- (audit operator) `fm-reviewer: per-project scan cost` → fixed: one shared transcript pass for three readers, niced, at most one spawn per 600 s [tree ccf08a6fcf7d] (2026-11-22T20:55:23Z)
- (audit maintainer) `fm-reviewer: private cross-module names, labels` → fixed: cost/steermeter names made public with aliases; per-session-day vs per-day labels consistent [tree ccf08a6fcf7d] (2026-11-22T20:55:23Z)
- (ac 1) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 63 tests in 18.9s (3 jobs, 16 at a time; slowest: Steered 6s, Targets 4s, Capture 0s; cpu 12.8 s; waited 9 s of 19 s wall for a slot (46%), 14 s summed over jobs) / OK [ran] [tree cd25e43483b8] [world c30dcdb9a4] (2026-11-22T21:06:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 34e15bea4)` → as recorded before the merge, after lane tip 34e15bea4 [tree cd25e43483b8] (2026-11-22T21:06:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 34e15bea4)` → as recorded before the merge, after lane tip 34e15bea4 [tree cd25e43483b8] (2026-11-22T21:06:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 34e15bea4)` → as recorded before the merge, after lane tip 34e15bea4 [tree cd25e43483b8] (2026-11-22T21:06:04Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 34e15bea4)` → as recorded before the merge, after lane tip 34e15bea4 [tree cd25e43483b8] (2026-11-22T21:06:04Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 34e15bea4)` → as recorded before the merge, after lane tip 34e15bea4 [tree cd25e43483b8] (2026-11-22T21:06:04Z)
## Log
- 2026-11-22T20:24:04Z created
- 2026-11-22T20:24:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5973.builder.md
- 2026-11-22T20:24:41Z focused
- 2026-11-22T20:24:41Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T20:35:54Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T20:55:15Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T21:01:52Z merged worktree-agent-a39503355b9fbe9e4 in merge train
- 2026-11-22T21:06:13Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:06:24Z done
- 2026-11-22T21:06:24Z land: close commit pending
- 2026-11-22T21:11:18Z committed 942f024e0 (1 file)
- 2026-11-22T21:11:19Z land: close committed
- 2026-11-22T21:11:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a39503355b9fbe9e4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-5771 [FEATURE M, planned, 3 steps] The no-lead drill. Each night, one real queued S task runs end to end with the lead's…
- T-5709 [FEATURE M, done, 5 steps] Outcome targets: a regression files a task and leads Next — lesson: Numbers that steer should live in data, read by one bounded reader …
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- the similar finished task took 5 steps
## Close fields
CHANGELOG: sampo targets now lists push lag, lead context per turn, compactions per session-day, Sampo's disk growth and steers per day, and reads tokens per change from the per-lane cost reader; the scans run detached from the self-check, and a push-lag breach files one task (T-5973).
TITLE: Targets for what the user had to steer on (T-5973)
LESSON: A reader too slow for a 5 s hook belongs in a detached tier with its own period, a lock and a staleness rule, so a missing or old value reads unmeasured, never ok.
NUMBERS: none: new targets, no measured before/after
DOCS: docs/map/files-lib-5.md, docs/map/files-lib-8.md
LENSES: cost: one detached run per 10 min at most, each reader on its own 1 h to 24 h period, ~100 agents share one machine's cost; error: a failing reader leaves its key unmeasured, fails closed; races: lock file gives single-flight, atomic writes after each reader; test: `Steered` push_lag breach test (files one task), fails without the change; input: notes hold no paths, hashes or exception words, and transcripts are read line-wise by regex.
## Measurements
none: new targets, no measured before/after
## Lessons
- A reader too slow for a 5 s hook belongs in a detached tier with its own period, a lock and a staleness rule, so a missing or old value reads unmeasured, never ok.
## Files touched
- plugin/tests/test_targets.py
- plugin/lib/sampo/targets.py
- plugin/data/targets.json
- plugin/lib/sampo/cli.py
- docs/map/files-lib-8.md
- docs/map/files-lib-5.md
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/steermeter.py
- plugin/tests/test_cost.py
