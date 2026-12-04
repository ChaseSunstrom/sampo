---
id: T-5950
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-5947]
source: discovered
created: 2026-11-22T19:36:19Z
updated: 2026-11-22T20:19:37Z
asked: derived
builder_model: sonnet
base: 496cb051d09fce71ba45e6ad6a65675f8adb9ff4
base_tree: 5c09be40e4216a6a3472c4c3bfcf108a90e7247e
predict_minutes: 31
predict_attempts: 1
plan0_at: 2026-11-22T19:41:41Z
plan0_scope: []
pilot_for: 2026-11-22T20:02:24Z
review_tree: 54e218f7abc4
changes_asked: a2fa03d043e6bdd7c
changes_asked_at: 2026-11-22T19:57:01Z
changes_asked_tree: 54e218f7abc4
builder_returned: 2026-11-22T20:02:24Z
reviewed_tip: 181eb6dbe4d10c8fbe8644ae7141f492d97a671e
ptier: normal
ptier_why: claimed M; 5 files; 671 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/repeats.py
accepted_at: 1795377762.8
lane_stop: merged 2026-11-22T20:14:04Z
verified: strong
unproven: [docs, perf-typed]
---
# sampo cost --per-lane: tokens per landed lane split lead, builder, reviewer, fixer, with a saved baseline
## Raw request
> sampo cost --per-lane: tokens per landed lane split lead, builder, reviewer, fixer, with a saved baseline
## Interpretation
Part A of T-5947 (the user: 'super improve the cost effeciency and token spend of subagents and yourself, so more can get done and less waste'). Measured 2026-11-22: lead median cache read 180,568 tokens per turn over 4,502 turns in 24 h; builder rounds 25k-89k tokens; a delta re-review 18k. Without a per-lane split no cut can be ranked or proven. Reading 1 (chosen): per landed lane, the tokens of its builder, reviewer and fixer runs plus the lead's turns between brief and land, by role and model, with a baseline file to compare against. Reading 2: per-session totals only; ruled out because they can't say which role to cut.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo cost --per-lane prints per landed lane the input, cache read, cache write and output tokens of its lead, builder, reviewer and fixer shares and a median per role; --save-baseline writes them and --compare-baseline prints the change per role; unattributed runs are shown, not dropped — verify with `python3 plugin/tests/run.py test_cost -k PerLane`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: extend sampo cost's existing run readers (the --task and --lead paths) with --per-lane and --save-baseline/--compare-baseline; attribute subagent runs by attribution agent plus worktree path to lane to task. fails if: a run names neither (shown as unattributed). 2) Record tokens at each agent's finish into the ledger. fails if: only new runs count, no baseline today. 3) Do less: a one-off script. fails if: nothing re-measures after the cuts. Choice 1 (85%): the readers exist; the join is the new part.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first over fixture transcripts: two lanes with builder, reviewer, fixer runs and lead turns, one unattributed run; then implement in the cost module, save today's baseline
## Resume here
<!-- auto -->
- 2026-11-22T19:57:36Z steps 1/1 done
- git: worktree-agent-a176bb27ceeee38ee; 2 uncommitted: plugin/lib/sampo/cost.py, plugin/lib/sampo/repeats.py
- touched since last checkpoint: plugin/tests/test_cost.py, docs/map/ops-2.md, plugin/lib/sampo/cost.py, plugin/lib/sampo/repeats.py
## Docs impact
docs/map/ops-2.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost -k PerLane 2>&1 | tail -40` → exit 0 · Ran 6 tests in 3.6s (1 jobs, 16 at a time; slowest: PerLane 0s; cpu 3.3 s) / OK [ran] [tree c03d37429955] [world c30dcdb9a4] (2026-11-22T19:44:47Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k PerLane 2>&1 | tail -40` → exit 0 · Ran 6 tests in 3.6s (1 jobs, 16 at a time; slowest: PerLane 0s; cpu 3.3 s) / OK [ran] [tree c03d37429955] [world c30dcdb9a4] (2026-11-22T19:44:47Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k PerLane` → exit 0 · Ran 6 tests in 6.9s (1 jobs, 16 at a time; slowest: PerLane 1s; cpu 1.5 s) / OK [ran] [tree c03d37429955] [world c30dcdb9a4] (2026-11-22T19:46:11Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k PerLane` → ✗ exit 1 · Ran 9 tests in 2.2s (1 jobs, 16 at a time; slowest: PerLane 1s; cpu 1.7 s) / FAILED (1 classes: test_cost.PerLane) [ran] [tree 753d620c5925] [world c30dcdb9a4] (2026-11-22T19:49:51Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k PerLane` → ✗ exit 1 · Ran 9 tests in 1.4s (1 jobs, 16 at a time; slowest: PerLane 1s; cpu 1.2 s) / FAILED (1 classes: test_cost.PerLane) [ran] [tree 4e49f1c496a1] [world c30dcdb9a4] (2026-11-22T19:50:55Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k PerLane` → exit 0 · Ran 9 tests in 2.7s (1 jobs, 16 at a time; slowest: PerLane 1s; cpu 1.7 s) / OK [ran] [tree dda69200e974] [world c30dcdb9a4] (2026-11-22T19:51:05Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k PerLane` → exit 0 · Ran 9 tests in 2.4s (1 jobs, 16 at a time; slowest: PerLane 1s; cpu 1.7 s) / OK [ran] [tree 54e218f7abc4] [world c30dcdb9a4] (2026-11-22T19:53:50Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k PerLane 2>&1 | tail -60` → ✗ exit 1 · Ran 16 tests in 2.0s (1 jobs, 16 at a time; slowest: PerLane 1s; cpu 1.7 s) / FAILED (1 classes: test_cost.PerLane) [ran] [tree 2c012a34105e] [world c30dcdb9a4] (2026-11-22T19:59:25Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k PerLane 2>&1 | tail -40` → exit 0 · Ran 16 tests in 2.0s (1 jobs, 16 at a time; slowest: PerLane 1s; cpu 1.8 s) / OK [ran] [tree 2cc6f612c74e] [world c30dcdb9a4] (2026-11-22T20:00:12Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k PerLane` → exit 0 · Ran 16 tests in 4.5s (1 jobs, 16 at a time; slowest: PerLane 3s; cpu 2.5 s) / OK [ran] [tree 9cd5e9bb2294] [world c30dcdb9a4] (2026-11-22T20:01:47Z)
- (audit intent) `fm-reviewer (haiku) review of 5a649cd61 plus round 2 at 181eb6dbe` → fixed: out-of-window runs shown as unattributed, other role labelled, flags imply --per-lane, no earlier figure printed [tree 9cd5e9bb2294] (2026-11-22T20:02:38Z)
- (audit edge) `fm-reviewer edge: worktree lead folders, pre-lookback lanes, malformed baseline` → fixed test-first at 181eb6dbe: shared project_folders, earliest lane_new without cutoff, shape-checked baseline; 16 PerLane tests green [tree 9cd5e9bb2294] (2026-11-22T20:02:38Z)
- (audit adversary) `fm-reviewer: transcript paths and baseline parse` → held: only paths under the projects folder opened, sibling prefixes exact, malformed baseline ignored with its reason [tree 9cd5e9bb2294] (2026-11-22T20:02:39Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k PerLane` → exit 0 · Ran 16 tests in 2.0s (1 jobs, 16 at a time; slowest: PerLane 1s; cpu 1.7 s) / OK [ran] [tree 588705f86700] [world c30dcdb9a4] (2026-11-22T20:14:25Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 181eb6dbe)` → as recorded before the merge, after lane tip 181eb6dbe [tree 588705f86700] (2026-11-22T20:14:25Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 181eb6dbe)` → as recorded before the merge, after lane tip 181eb6dbe [tree 588705f86700] (2026-11-22T20:14:25Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 181eb6dbe)` → as recorded before the merge, after lane tip 181eb6dbe [tree 588705f86700] (2026-11-22T20:14:25Z)
## Log
- 2026-11-22T19:36:19Z created
- 2026-11-22T19:37:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5950.builder.md
- 2026-11-22T19:41:41Z focused
- 2026-11-22T19:41:41Z predicted from its closes: 31 min, 1 attempt(s)
- 2026-11-22T19:47:28Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T19:54:02Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:02:25Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:14:04Z merged worktree-agent-a176bb27ceeee38ee in merge train
- 2026-11-22T20:14:32Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T20:14:39Z done
- 2026-11-22T20:14:39Z land: close commit pending
- 2026-11-22T20:19:36Z committed e3463618a (1 file)
- 2026-11-22T20:19:37Z land: close committed
- 2026-11-22T20:19:37Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a176bb27ceeee38ee
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5947 [PERFORMANCE L, planned, 4 steps] Cut the token spend of subagents and the lead: tokens per landed lane by role, then the cuts
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-5501 [CLEAN M, planned, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
## Close fields
CHANGELOG: sampo cost --per-lane prints each landed lane's input, cache read, cache write and output tokens split by lead, builder, reviewer and fixer with a median per role, shows runs that fit no lane, and --save-baseline/--compare-baseline track the change per role (T-5950).
TITLE: sampo cost --per-lane: tokens per landed lane by role with a baseline (T-5950)
LESSON: a cost number by lane needs an attribution cascade (agent id, worktree id, event task) and a visible unattributed bucket, or the split silently drops the runs that matter.
NUMBERS: none: new measure; first baseline saved from the last 7 days of the project's own transcripts
DOCS: docs/map/ops-2.md
LENSES: cost: one pass over the projects folder transcripts (each capped at 50 MB) × on-demand runs only × ~100 agents, no hook calls it; error: a missing or unreadable transcript or an empty ledger gives a sentence and no traceback, and unattributed runs are listed, not dropped; races: transcripts still being written are read as they stand, and the baseline file is replaced atomically; test: `PerLane.test_per_lane_splits_each_landed_lane_by_role` fails without the change; input: transcript paths are read only under the projects folder (`test_per_lane_reads_no_transcript_outside_the_projects_folder`), and the transcript JSON is untrusted text that is parsed, never run.
## Measurements
none: new measure; first baseline saved from the last 7 days of the project's own transcripts
## Lessons
- a cost number by lane needs an attribution cascade (agent id, worktree id, event task) and a visible unattributed bucket, or the split silently drops the runs that matter.
## Files touched
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_cost.py
- docs/map/ops-2.md
- plugin/lib/sampo/repeats.py
