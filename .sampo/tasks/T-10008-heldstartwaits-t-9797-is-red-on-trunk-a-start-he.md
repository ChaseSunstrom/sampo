---
id: T-10008
type: FIX
tier: S
status: active
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/moonheld.py, plugin/tests/test_wait_deadline.py, plugin/tests/test_drive_wait.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-02T10:33:20Z
updated: 2026-12-03T05:05:29Z
asked: derived
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanepilot_fix -k HeldStartWaits]
base: 25d6ead41316083cdc3501c889e0c91154f7fc60
base_tree: a9adcafdcb9269f1c3528fba94a2f5a97c98ce6d
lane_born: 2026-12-02T18:26:43Z
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T18:26:47Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/moonheld.py, plugin/tests/test_wait_deadline.py, plugin/tests/test_drive_wait.py]
builder_model: local
recoveries: [run_unfinished@2026-12-02T19:27:03Z]
run_kept: ~/.claude/foreman.lanes/T-10008
builder_local: jarvis
builder_returned: 2026-12-03T02:47:54Z
returned_tip: 708a4d910fde3c2b5000b209d003ec46b1bdfa8e
verify_gaps: []
pilot_for: 2026-12-03T02:47:54Z
review_tree: 4a2b65efe40b
reviewed_tip: 708a4d910fde3c2b5000b209d003ec46b1bdfa8e
ptier: small
ptier_why: claimed S
accepted_tip: 708a4d910fde3c2b5000b209d003ec46b1bdfa8e
accepted_at: 1796266301.8
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-03T02:47:54Z
pilot_done_tip: 708a4d910fde3c2b5000b209d003ec46b1bdfa8e
pilot_done_at: 2026-12-03T02:50:04Z
lane_stop: merged 2026-12-03T03:33:56Z
hand_close: 2026-12-03T05:05:29Z
---
# HeldStartWaits (T-9797) is red on trunk: a start held by a pilot round never starts once the hold clears
## Raw request
> HeldStartWaits (T-9797) is red on trunk: a start held by a pilot round never starts once the hold clears
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_serve HeldStartWaits passes on trunk — verify with `python3 plugin/tests/run.py test_serve -k HeldStartWaits`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Find why _run_pool with n=1 left=1 never starts the task after pilotsig.held turns false (0 != 1 after 125 s on foreman/build 6a87c7b320, twice; also on T-9691's merged lane; added by T-9797 in 5201c08e42); fix test-first
## Resume here
<!-- auto -->
- 2026-12-03T02:44:56Z steps 1/1 done
- git: worktree-agent-ae015b7155b16f0be; 2 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/lib/sampo/serve.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_serve -k HeldStartWaits` → exit 0 · Ran 1 tests in 36.6s (1 jobs, 14 at a time; slowest: HeldStartWaits 34s; cpu 2.8 s) / OK [ran] [tree ca0038c10e8e] [world c30dcdb9a4] (2026-12-02T18:38:07Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k HeldStartWaits` → ✗ exit 1 · Ran 1 tests in 139.9s (1 jobs, 14 at a time; slowest: HeldStartWaits 126s; cpu 7.8 s) / FAILED (1 classes: test_serve.HeldStartWaits) [ran] [world c30dcdb9a4] (2026-12-03T02:34:01Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k HeldStartWaits` → ✗ exit 124 · run.py: rerun with --deadline 200 to let the classes it stopped finish (T-4262) / run.py: stopped at its deadline [ran] [tree a9adcafdcb92] [world c30dcdb9a4] (2026-12-03T02:36:30Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k HeldStartWaits` → exit 0 · Ran 1 tests in 5.4s (1 jobs, 14 at a time; slowest: HeldStartWaits 4s; cpu 3.2 s) / OK [ran] [tree 4a2b65efe40b] [world c30dcdb9a4] (2026-12-03T02:47:31Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k HeldStartWaits` → exit 0 · Ran 1 tests in 5.7s (1 jobs, 14 at a time; slowest: HeldStartWaits 4s; cpu 3.3 s) / OK [ran] [tree 4a2b65efe40bdb7f0d325bb6cc222f39aab41990] [world c30dcdb9a4] (2026-12-03T02:48:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4a2b65efe40b] (2026-12-03T02:49:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4a2b65efe40b] (2026-12-03T02:49:49Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 4a2b65efe40b] (2026-12-03T02:51:23Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 4a2b65efe40b] (2026-12-03T02:51:24Z)
## Log
- 2026-12-02T10:33:20Z created
- 2026-12-02T10:33:57Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/moonheld.py, plugin/tests/test_wait_deadline.py, plugin/tests/test_drive_wait.py
- 2026-12-02T18:26:43Z lane: ~/.claude/foreman.lanes/T-10008 on foreman/T-10008
- 2026-12-02T18:26:47Z focused
- 2026-12-02T18:26:47Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T18:27:17Z focused
- 2026-12-02T18:34:16Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/moonheld.py', 'plugin/tests/test_wait_deadline.py', 'plugin/tests/test_drive_wait.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-12-02T18:34:16Z scope widened to serve.py and test_serve.py: the failing HeldStartWaits test and the pool's start() live there (planner's second verify names test_lanepilot_fix, which holds no HeldStartWaits class)
- 2026-12-03T02:28:06Z lane removed: ~/.claude/foreman.lanes/T-10008 (branch foreman/T-10008 kept: not merged); ended 1 leftover process: claude
- 2026-12-03T02:34:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10008.builder.md
- 2026-12-03T02:34:30Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ae015b7155b16f0be: its start point is now this checkout's (was d566f9daa); work done in the other is not in this diff
- 2026-12-03T02:34:30Z focused
- 2026-12-03T02:34:37Z focused
- 2026-12-03T02:48:02Z set priority=urgent
- 2026-12-03T03:33:56Z merged worktree-agent-ae015b7155b16f0be in merge train
- 2026-12-03T03:34:01Z land: close refused: T-10008 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10008, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 3f1fc8d459ba 708a4d910f d58d8f6f420a
- 2026-12-03T05:05:29Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae015b7155b16f0be (branch foreman/T-10008 kept: not merged)
- 2026-12-03T05:05:29Z left for a hand close T-10008: its merge is on trunk; its lane is removed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7014 [FIX M, planned, 2 steps] Pilot resolver loop: a changes_asked fix round's child reads its own claim as held, exits none, and its tick restarts it (35 resolvers, …
- T-8412 [FIX M, done, 5 steps] Batch: A lane held 'built on X' while X is blo…; Review findings left on T-2886 after it…; Baseline red at 20c331568, l… — lesson: an exemp…
- T-6764 [FIX M, blocked, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends … — lesson: A par…
- decision 2026-12-02: [confidence: 8%] test_serve HeldStartWaits fails on base too: left as a pre-existing red, not fixed in T-6635
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_moons_held.py
## Preflight
Changed in scope since this was planned (2026-12-02): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
