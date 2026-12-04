---
id: T-5890
type: FEATURE
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/skills/intake/references/planning.md, plugin/tests/test_lanes.py, plugin/tests/test_task_plan.py]
depends_on: []
source: discovered
created: 2026-11-22T16:34:08Z
updated: 2026-11-30T03:32:35Z
asked: derived
builder_model: haiku
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-22T16:35:31Z
plan0_scope: []
pilot_for: 2026-11-22T18:04:05Z
review_tree: 929950ab8117
changes_asked: ad44395bc6bfb3c84
changes_asked_at: 2026-11-22T17:40:25Z
changes_asked_tree: 512e24c8db3e
inferred_deps: [T-5884, T-5889]
inferred_why: T-5884: named in its request; T-5889: named in its request
plan_verify: [python -I -m pytest -q plugin/tests/test_lanes.py plugin/tests/test_lane_brief.py, python -I -m pytest -q plugin/tests/test_task_plan.py plugin/tests/test_planning.py]
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-29T23:18:23Z
returned_tip: 5159bc650988f96532ab0ba8c848a975c620c87a
reviewed_tip: 5159bc650988f96532ab0ba8c848a975c620c87a
accepted_tip: 5159bc650988f96532ab0ba8c848a975c620c87a
accepted_at: 1795994336.3
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T03:29:41Z
---
# Planning an M task takes one call: sampo lane brief runs the cold rival read itself when the choice is under 80% sure, and task new / task plan fill the mechanical plan gaps (an Undo line for a check-only step, the Choice N (NN%) wording when a percent is written another way) instead of refusing; today T-5884 and T-5889 each took 3-4 refused rounds
## Raw request
> Planning an M task takes one call: sampo lane brief runs the cold rival read itself when the choice is under 80% sure, and task new / task plan fill the mechanical plan gaps (an Undo line for a check-only step, the Choice N (NN%) wording when a percent is written another way) instead of refusing; today T-5884 and T-5889 each took 3-4 refused rounds
## Interpretation
User 2026-11-22: minimize turns and having to recheck and redo things, automate as much as possible, not just simple things. Each plan-gate refusal costs the lead a full turn and a re-read. The gate's rules stay; only what a tool can settle itself (run the rival read, recognise 'confidence 70%' as a percent, add 'Undo: nothing changes' to a read-only check step) moves into the tool.
## Assumptions (confidence)
## Acceptance criteria
- [x] lane brief on a plan whose choice is under 80% runs the rival read and continues when it returns; a percent written as 'confidence 70%' counts; a step that only reads or runs a check gets an Undo line filled; the gate still refuses a plan missing a real option — verify with `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests for the three auto-fills and the still-refused real gap
2. [x] run the rival read inline from lane brief (bounded time; on timeout refuse as today with the command)
3. [x] fill mechanical gaps in core's plan gap check with a note on the brief saying what was filled
## Resume here
<!-- auto -->
- 2026-11-22T17:57:18Z steps 3/3 done
- git: worktree-agent-af3f1026e91c8ce86; 3 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/doors.py, plugin/skills/intake/references/planning.md
- touched since last checkpoint: .fm-scratch/edit.json, plugin/tests/test_core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/doors.py, plugin/skills/intake/references/planning.md, plugin/lib/sampo/core.py
## Docs impact
plugin/skills/intake/references/planning.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival 2>&1 | tail -30` → ✗ exit 1 · Ran 10 tests in 3.9s (2 jobs, 16 at a time; slowest: PlanAutoFill 0s, BriefRival 0s; cpu 3.8 s) / FAILED (2 classes: test_core.PlanAutoFill, test_lanes.BriefRival) [ran] [tree e5f379581c1f] [world c30dcdb9a4] (2026-11-22T16:39:35Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival 2>&1 | tail -40` → exit 0 · Ran 11 tests in 3.5s (2 jobs, 16 at a time; slowest: PlanAutoFill 2s, BriefRival 1s; cpu 2.7 s) / OK [ran] [tree 3d14c45204f1] [world c30dcdb9a4] (2026-11-22T16:43:58Z)
- (step 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival 2>&1 | tail -40` → exit 0 · Ran 11 tests in 3.5s (2 jobs, 16 at a time; slowest: PlanAutoFill 2s, BriefRival 1s; cpu 2.7 s) / OK [ran] [tree 3d14c45204f1] [world c30dcdb9a4] [rewound] (2026-11-22T16:43:58Z)
- (step 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · Ran 11 tests in 3.0s (2 jobs, 16 at a time; slowest: PlanAutoFill 2s, BriefRival 1s; cpu 2.7 s) / OK [ran] [tree 3d14c45204f1] [world c30dcdb9a4] [rewound] (2026-11-22T16:46:01Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k BriefRival` → exit 0 · Ran 5 tests in 1.9s (1 jobs, 16 at a time; slowest: BriefRival 1s; cpu 1.4 s) / OK [ran] [tree 3d14c45204f1] [world c30dcdb9a4] [rewound] (2026-11-22T16:46:07Z)
- (step 3) `python3 plugin/tests/run.py test_core -k PlanAutoFill` → exit 0 · Ran 6 tests in 2.8s (1 jobs, 16 at a time; slowest: PlanAutoFill 2s; cpu 2.2 s) / OK [ran] [tree 3d14c45204f1] [world c30dcdb9a4] [rewound] (2026-11-22T16:46:11Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · Ran 11 tests in 3.5s (2 jobs, 16 at a time; slowest: PlanAutoFill 2s, BriefRival 1s; cpu 2.7 s) / OK [ran] [tree 3d14c45204f1] [world c30dcdb9a4] (2026-11-22T16:46:18Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → ✗ exit 1 · Ran 14 tests in 7.9s (2 jobs, 16 at a time; slowest: PlanAutoFill 3s, BriefRival 1s; cpu 3.3 s) / FAILED (1 classes: test_core.PlanAutoFill) [ran] [tree 7a7f157cddff] [world c30dcdb9a4] (2026-11-22T17:43:09Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · Ran 14 tests in 4.6s (2 jobs, 16 at a time; slowest: PlanAutoFill 2s, BriefRival 1s; cpu 3.1 s) / OK [ran] [tree a2aad13ce561] [world c30dcdb9a4] (2026-11-22T17:43:27Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → ✗ exit 1 · Ran 15 tests in 6.3s (2 jobs, 16 at a time; slowest: PlanAutoFill 2s, BriefRival 1s; cpu 3.1 s) / FAILED (2 classes: test_core.PlanAutoFill, test_lanes.BriefRival) [ran] [tree c6d0591826c3] [world c30dcdb9a4] (2026-11-22T17:47:01Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · (no output) [ran] [tree c68c5c3bb902] [world c30dcdb9a4] (2026-11-22T17:47:14Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → ✗ exit 1 · Ran 17 tests in 6.7s (2 jobs, 16 at a time; slowest: PlanAutoFill 3s, BriefRival 1s; cpu 3.3 s) / FAILED (1 classes: test_core.PlanAutoFill) [ran] [tree f27f25340b3c] [world c30dcdb9a4] (2026-11-22T17:48:03Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · Ran 17 tests in 3.9s (2 jobs, 16 at a time; slowest: PlanAutoFill 2s, BriefRival 1s; cpu 3.2 s) / OK [ran] [tree 5484ce6fae5c] [world c30dcdb9a4] (2026-11-22T17:48:11Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · Ran 16 tests in 4.0s (2 jobs, 16 at a time; slowest: PlanAutoFill 3s, BriefRival 1s; cpu 3.5 s) / OK [ran] [tree 7da53d6b8a09] [world c30dcdb9a4] (2026-11-22T17:54:49Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · Ran 18 tests in 5.3s (2 jobs, 16 at a time; slowest: PlanAutoFill 3s, BriefRival 1s; cpu 3.8 s) / OK [ran] [tree bf730654f0e0] [world c30dcdb9a4] (2026-11-22T17:59:15Z)
- (audit adversary) `fm-reviewer, 4 rounds (full, delta x3) plus 3 automated scans` → pass: check-only is now an allow-list end to end: fmguard.read_only segments only (git status/rev-parse, grep, ls), no test runners, linking-word prose only, every earlier step scanned for config/git config/env writes; fails closed [tree bf730654f0e0] (2026-11-22T18:01:07Z)
- (audit edge) `fm-reviewer` → pass: an existing Undo is replaced once (idempotent); (95% of rows) is not a confidence; RIVAL_WAIT 90 s refuses on timeout as before [tree bf730654f0e0] (2026-11-22T18:01:07Z)
- (audit intent) `fm-reviewer` → pass with a narrowing: lane brief fills the confidence wording and a reader-only step's Undo line and waits for the rival read in one call; test-run steps no longer qualify (docs updated) [tree bf730654f0e0] (2026-11-22T18:01:08Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · Ran 20 tests in 5.0s (2 jobs, 16 at a time; slowest: PlanAutoFill 3s, BriefRival 1s; cpu 3.7 s) / OK [ran] [tree 43b38be6ca5d] [world c30dcdb9a4] (2026-11-22T18:02:57Z)
- (step 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill` → exit 0 · Ran 17 tests in 3.0s (1 jobs, 16 at a time; slowest: PlanAutoFill 2s; cpu 2.8 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:33:43Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k BriefRival` → exit 0 · Ran 5 tests in 1.3s (1 jobs, 16 at a time; slowest: BriefRival 0s; cpu 1.1 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:33:47Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · Ran 22 tests in 6.5s (2 jobs, 16 at a time; slowest: PlanAutoFill 5s, BriefRival 1s; cpu 4.7 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:33:57Z)
- (audit self) `Read the merged diff 33d176e1ca (cli.py task_new, core.py earlier_steps/undo_ok/plan_autofill/fill_choice_pct, doors.py check_only/autofill_undo, lanes.py _autofill and builder_brief) against the criteria; traced the filled-note list through mutate; ran test_core PlanAutoFill and test_lanes BriefRival` → pass: each fill is a percent or an Undo line on a read-only step; the refusal for a real gap is unchanged; no defect found in the merged code [tree 1a93bd215ca8] (2026-11-29T02:34:05Z)
- (audit adversary) `Read check_only and its call sites against fmguard.read_only: python, sampo and fm are not in _READS so any step that runs them is refused; git passes only status and rev-parse; find -delete, sed -i, tail -f, rg --pre, sort -o and date -s are refused; earlier steps naming git config, a dotfile, or NAME=value block the Undo; fill_choice_pct only rewrites a percent that carries a confidence word` → pass: no path makes 'Undo: nothing changes' true of a step that writes, runs a test or sets config; fails closed on anything unknown [tree 1a93bd215ca8] (2026-11-29T02:34:08Z)
- (step 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · Ran 22 tests in 4.7s (2 jobs, 16 at a time; slowest: PlanAutoFill 3s, BriefRival 1s; cpu 4.5 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T22:59:11Z)
- (step 2) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · Ran 22 tests in 4.8s (2 jobs, 16 at a time; slowest: PlanAutoFill 3s, BriefRival 1s; cpu 4.6 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T22:59:17Z)
- (step 3) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · Ran 22 tests in 4.7s (2 jobs, 16 at a time; slowest: PlanAutoFill 3s, BriefRival 1s; cpu 4.5 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T22:59:23Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T22:59:23Z [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T23:00:15Z)
- (audit self) `self: read plan_autofill, fill_choice_pct (confidence-worded percent only, 0-100), _plan_refusal/_rival_wait (RIVAL_WAIT 90 s, refuses on timeout with the command); the 22 criterion tests pass on HEAD; test_task_plan + test_planning 48 OK; the gate still refuses a plan missing a real option` → no findings [tree 40241e8bdea4] (2026-11-29T23:00:15Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k PlanAutoFill test_lanes -k BriefRival` → exit 0 · Ran 22 tests in 5.7s (2 jobs, 16 at a time; slowest: PlanAutoFill 4s, BriefRival 1s; cpu 4.7 s) / OK [ran] [tree 929950ab8117e57a05b45b634976e135b0d0bad5] [world c30dcdb9a4] (2026-11-29T23:18:31Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 929950ab8117] (2026-11-29T23:18:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 929950ab8117] (2026-11-29T23:18:53Z)
## Log
- 2026-11-22T16:34:08Z created
- 2026-11-22T16:34:09Z set priority=urgent
- 2026-11-22T16:34:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5890.builder.md
- 2026-11-22T16:35:31Z focused
- 2026-11-22T16:35:31Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-22T17:35:59Z focused
- 2026-11-22T17:37:28Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T17:45:14Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T17:49:55Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T17:55:59Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T18:01:00Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T18:04:06Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T18:17:31Z merged worktree-agent-af3f1026e91c8ce86 in merge train
- 2026-11-22T22:26:52Z brainstorm: catalogue brainstorm-catalogue-20261122 cluster Q1 (value 4, effort S, partial). 13 ideas converge here: plan_gaps/plan_skeleton/plan_autofill (core.py:6904/7017/6507) and the all-gaps-at-once refusal exist; make the first plan call return the skeleton with mechanical gaps already filled so 3-4 refused rounds per M plan drop to one.
- 2026-11-29T00:16:02Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af3f1026e91c8ce86
- 2026-11-29T02:34:13Z scope: the task has no scope globs, so every edit is outside them; the edits are the one planning path the approach names (cli.py task_new, lanes.py builder_brief, core.py plan_autofill and undo_ok, doors.py check_only), its test classes in test_core and test_lanes, and the planning.md reference it changes
- 2026-11-29T10:42:07Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/skills/intake/references/planning.md, plugin/tests/test_lanes.py, plugin/tests/test_task_plan.py
- 2026-11-29T22:58:13Z lane: ~/.claude/foreman.lanes/T-5890 on foreman/T-5890
- 2026-11-29T22:58:14Z focused
- 2026-11-29T22:58:22Z rewind: the working files (tree 40241e8bdea4) are back to before the proof of step(s) 1, 2, 3: reopened, their proofs kept as rewound
- 2026-11-29T23:00:19Z done
- 2026-11-29T23:00:28Z committed e097fb2e31 (1 file)
- 2026-11-29T23:18:23Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:41Z merged foreman/T-5890 in merge train
- 2026-11-30T03:32:35Z lane removed: ~/.claude/foreman.lanes/T-5890
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5728 [FIX M, active, 3 steps] Plan refusals in one round: `sampo lane brief` and `sampo task plan` print every gap at…
- T-5516 [FEATURE M, done, 4 steps] FEATURE: automate the chores that cost agent turns, measured from one session's turns… — lesson: A chore that repeats per item should b…
- T-5731 [FEATURE M, active, 3 steps] Turn-cost ledger: count each refused Sampo command, guard refusal, hook timeout and…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
## Close fields
CHANGELOG: Planning an M task takes one call: lane brief fills a percent worded "confidence 70%" and an Undo line on a check-only step, and waits for the cold rival read in the same call (T-5890).
TITLE: Plan gaps a tool can settle are filled, the rival read is waited for in lane brief (T-5890)
LESSON: A gate refusal should only be for what the tool cannot settle itself; whatever it can settle, it should fill and note.
NUMBERS: none: behaviour change, not measured against a metric
DOCS: plugin/skills/intake/references/planning.md
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/skills/intake/references/planning.md, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Measurements
none: behaviour change, not measured against a metric
## Lessons
- A gate refusal should only be for what the tool cannot settle itself; whatever it can settle, it should fill and note.
