---
id: T-10304
type: FIX
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-03T04:52:16Z
updated: 2026-12-04T00:31:49Z
asked: derived
builder: 2026-12-03T04:56:55Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/agent-a56c6ee0882d5ed94
lane_branch: worktree-agent-a56c6ee0882d5ed94
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-03T05:10:37Z
plan0_scope: []
lane_started: 2026-12-03T05:11:29Z
builder_returned: 2026-12-03T06:28:39Z
returned_tip: 49260bcbb6da949fa9c90f682a80e085021c9b76
verify_gaps: []
pilot_for: 2026-12-03T06:28:39Z
lane_passed: {"tree": "682d2368e9391025fd8c6f940d6bfc0b411d5a78", "cmds": ["python3 plugin/tests/run.py test_lanes -k LTaskBrief"]}
review_tree: 682d2368e939
reviewed_tip: aea33ce19aaf02567fbcfd862bf08a9294579e5b
ptier: normal
ptier_why: agent-driving prose: plugin/skills/intake/references/delegate.md
accepted_tip: 49260bcbb6da949fa9c90f682a80e085021c9b76
accepted_at: 1796279988.1
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-03T06:28:39Z
pilot_done_tip: 9c6db42f0d6d68823d615d9c619405acba598850
pilot_done_at: 2026-12-03T06:39:52Z
lane_stop: merged 2026-12-04T00:31:34Z
lane_stop_tip: 49260bcbb6da949fa9c90f682a80e085021c9b76
---
# lane brief takes an L task (a Sonnet or Opus builder) instead of keeping it in the main thread
## Raw request
> lane brief takes an L task (a Sonnet or Opus builder) instead of keeping it in the main thread
## Interpretation
Reading 1 (chosen): the user's standing rule (2026-11-27) is that every task, L included, goes to a builder; the code still refuses: builder_brief raises 'a builder takes an S or M task; an L task stays in the main thread' (lanes.py ~8170) and brief --ready's not_ready skips L (lanes.py ~6880), so 52 planned L tasks and 34 stuck L lanes can only wait on the 3-slot queue runner. Change both so an L task briefs to a Sonnet builder (Opus when the plan marks it cross-cutting or security), keeping XL/HUGE/GIANT (c.is_big) going through their children and keeping the local-model S-only rule. Reading 2 (ruled out): split every L into S/M children first (T-7031's route); slower, and T-7031 has been dormant for days.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo lane brief briefs an L task with a Sonnet-or-stronger builder, and brief --ready includes L tasks — verify with `python3 plugin/tests/run.py test_lanes -k LTaskBrief`
## Non-goals
## Approach (options → choice → why)
Option 1: drop the L refusal in builder_brief and not_ready; pick the builder model by tier (S/M haiku as today, L sonnet, opus when type is SECURITY or the scope spans 4+ modules). likely outcome: small diff, L tasks brief at once. Option 2: use-what-exists: reuse the existing model-pick helper the brief already calls (the launch line's model field) and only add an L branch. likely outcome: smallest change. Option 3: do-less: allow L only with an explicit flag (--tier-ok). fails if: --ready still skips L, so nothing changes for the night run. Option 4: split L into children (T-7031). fails if: it needs the split planner, which is not landed. Choice 2 (85%): add the L branch to the existing model pick, remove both refusals, update help/docs text that says L stays in the main thread.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Test-first in test_lanes (class LTaskBrief): an L task briefs with model sonnet (opus for SECURITY), --ready no longer skips it, an XL/HUGE/GIANT task still refuses, a local builder still takes S only
2. [x] Change builder_brief (lanes.py ~8170) and not_ready (lanes.py ~6880); update help and docs text that says an L stays in the main thread
3. [x] Run test_lanes -k LTaskBrief, test_lanes -k Brief and test_split
## Resume here
<!-- auto -->
- 2026-12-03T06:21:29Z step 1/3: Test-first in test_lanes (class LTaskBrief): an L task briefs with model sonnet (opus for SECURITY), --ready no longer skips it, an XL/HUGE/GIANT task still refuses, a local builder still takes S only
- git: worktree-agent-a56c6ee0882d5ed94; 6 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/spawn.py, plugin/skills/intake/references/delegate.md, plugin/tests/test_big_tiers.py, plugin/tests/test_builder.py, plugin/tests/test_lanes.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LTaskBrief` → ✗ exit 1 · run.py: no test matches test_lanes with -k LTaskBrief [ran] [world c30dcdb9a4] (2026-12-03T04:56:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LTaskBrief` → ✗ exit 1 · Ran 7 tests in 87.1s (1 jobs, 14 at a time; slowest: LTaskBrief 13s; cpu 9.9 s; waited 36 s of 87 s wall for a slot (41%), 36 s summed over jobs) / FAILED (1 classes: test_lanes.LTaskBrief) [ran] [tree 85fc2eefef6d] [world c30dcdb9a4] (2026-12-03T05:16:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LTaskBrief` → ✗ exit 1 · Ran 7 tests in 35.5s (1 jobs, 14 at a time; slowest: LTaskBrief 14s; cpu 5.3 s) / FAILED (1 classes: test_lanes.LTaskBrief) [ran] [tree 9cf9eb87dbf1] [world c30dcdb9a4] (2026-12-03T05:22:35Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LTaskBrief` → exit 0 · Ran 7 tests in 42.0s (1 jobs, 14 at a time; slowest: LTaskBrief 13s; cpu 5.4 s; waited 20 s of 42 s wall for a slot (48%), 20 s summed over jobs) / OK [ran] [tree 6abbfb974544] [world c30dcdb9a4] (2026-12-03T05:25:21Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k LTaskBrief` → exit 0 · Ran 7 tests in 42.0s (1 jobs, 14 at a time; slowest: LTaskBrief 13s; cpu 5.4 s; waited 20 s of 42 s wall for a slot (48%), 20 s summed over jobs) / OK [ran] [tree 6abbfb974544] [world c30dcdb9a4] (2026-12-03T05:25:21Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LTaskBrief` → exit 0 · Ran 7 tests in 13.5s (1 jobs, 14 at a time; slowest: LTaskBrief 9s; cpu 5.0 s) / OK [ran] [tree 682d2368e939] [world c30dcdb9a4] (2026-12-03T06:03:15Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k LTaskBrief` → exit 0 · Ran 7 tests in 13.5s (1 jobs, 14 at a time; slowest: LTaskBrief 9s; cpu 5.0 s) / OK [ran] [tree 682d2368e939] [world c30dcdb9a4] (2026-12-03T06:03:15Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LTaskBrief` → exit 0 · Ran 7 tests in 35.3s (1 jobs, 14 at a time; slowest: LTaskBrief 11s; cpu 5.3 s; waited 17 s of 35 s wall for a slot (47%), 17 s summed over jobs) / OK [ran] [tree 682d2368e9391025fd8c6f940d6bfc0b411d5a78] [world c30dcdb9a4] (2026-12-03T06:29:21Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 682d2368e939] (2026-12-03T06:38:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 682d2368e939] (2026-12-03T06:38:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 682d2368e939] (2026-12-03T06:38:52Z)
- (audit intent) `builder self-review at tip 49260bcbb6; lead fast path, criteria and repo-shape re-run in the lane` → test_lanes -k LTaskBrief 7 tests OK; builder_brief and not_ready now take L (sonnet, opus for SECURITY or 4+ scope folders), XL/big and local S-only rules kept [tree 682d2368e939] (2026-12-03T07:58:13Z)
- (audit adversary) `builder self-review at tip 49260bcbb6; lead fast path` → read the lanes.py, spawn.py and delegate.md diff: no guard/ward/confine code touched; the new purpose stamp only lets an opus L launch through the model-routing hook, grants no permission; no secfindings section for T-10304 [tree 682d2368e939] (2026-12-03T07:58:15Z)
- (audit edge) `builder self-review at tip 49260bcbb6; lead fast path` → test_left_out+test_docs 88 tests OK, test_run -k EnvClassified OK; L that races still refuses; unset tier refuses [tree 682d2368e939] (2026-12-03T07:58:18Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a56c6ee0882d5ed94 && nice -n 15 python3 plugin/tests/run.py test_lanes -k LTaskBrief 2>&1 | tail -15` → exit 0 · Ran 7 tests in 7.3s (1 jobs, 16 at a time; slowest: LTaskBrief 4s; cpu 4.9 s) / OK [ran] [tree 4a39e2e9a74f] [world c30dcdb9a4] (2026-12-03T12:51:04Z)
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a56c6ee0882d5ed94 && nice -n 15 python3 plugin/tests/run.py test_lanes -k LTaskBrief 2>&1 | tail -15` → exit 0 · Ran 7 tests in 7.3s (1 jobs, 16 at a time; slowest: LTaskBrief 4s; cpu 4.9 s) / OK [ran] [tree 4a39e2e9a74f] [world c30dcdb9a4] (2026-12-03T12:51:04Z)
- (audit intent) `builder self-review at tip aea33ce19a; lead check: trunk merged, criteria re-run in the lane` → python3 plugin/tests/run.py test_lanes -k LTaskBrief: 7 tests OK; L briefs to sonnet (opus for SECURITY or 4+ folders), --ready includes L, XL/HUGE/GIANT and local-S rules kept [tree 4a39e2e9a74f] (2026-12-03T12:51:18Z)
- (audit adversary) `builder self-review at tip aea33ce19a; lead check: trunk merged, criteria re-run in the lane` → read lanes.py and spawn.py diff: not guard code; opus stamp is the same text-stamp mechanism as existing PURPOSE; no new exec, secret or injection surface; L race parents refused [tree 4a39e2e9a74f] (2026-12-03T12:51:18Z)
- (audit edge) `builder self-review at tip aea33ce19a; lead check: trunk merged, criteria re-run in the lane` → LTaskBrief 7 OK; edge: unset tier refused, L race parent refused, empty scope sonnet, 4-folder scope opus [tree 4a39e2e9a74f] (2026-12-03T12:51:19Z)
## Log
- 2026-12-03T04:52:16Z created
- 2026-12-03T04:53:03Z planning pass: fill refused: T-10304: the written plan still has a gap: Interpretation names 1 distinct reading; 2+ readings needed, or the one reading and the one you ruled out and why
- 2026-12-03T04:56:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10304.builder.md
- 2026-12-03T05:10:37Z focused
- 2026-12-03T05:10:37Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-03T05:11:15Z focused
- 2026-12-03T07:30:21Z land: parked: the self-change gate holds it: guard: timeout 30 bash ~/.cache/claude-ops/sync_jarvis.sh --run 'tmux capture-pane -pt 0 | grep -v "^\s*$"…: base system, branch allow; guard: timeout 30 bash ~/.cache/claude-ops/sync_jarvis.sh --run 'pgrep -af "^claude" | cut -c1-140; tmux c…: base system, branch all…
- 2026-12-03T14:56:50Z user approved core in Claude Code's permission prompt
- 2026-12-03T22:21:27Z left out of a merge train: its merge turns the repo-shape classes red (test_selfgate.BaseCache)
- 2026-12-04T00:31:34Z merged worktree-agent-a56c6ee0882d5ed94 in merge train
- 2026-12-04T00:31:49Z land: close refused: T-10304 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10304, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 9122687aef56 aea33ce19a 1f72843d51c8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7031 [FEATURE M, active, 5 steps] An L task is split into builder lanes instead of waiting on the lead
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- T-8403 [FIX M, blocked, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a loc…
- decision 2026-11-27: [reverses: an L stays in the main thread] A planned L goes to a builder (whole, or split into children); the 2026-10-31 rows that keep an L in the m…
- the similar finished task took 7 steps
