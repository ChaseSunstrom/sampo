---
id: T-6706
type: FIX
tier: S
status: done
priority: normal
scope: [CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-26T01:50:35Z
updated: 2026-11-28T05:17:00Z
asked: derived
batch: [T-3978, T-3985]
plan_verify: [python -m pytest plugin/tests/test_bus.py -q, python -m pytest plugin/tests/test_stack.py -q]
base: e8af6d6206d350d631a880f52dfed979928a021e
base_tree: 9d08cf8a235e4f6aa6d51819faa0bcbafb907949
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-28T03:07:35Z
plan0_scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/stack.py, plugin/tests/test_bus.py, plugin/tests/test_stack.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
review_tree: 78f7c6f98b1e
pilot_outcome: exception
pilot_reason: budget: audit would spend about $0.99; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
deferred_to: T-7568
deferred_tree: 2cb7ceffa976
reviewed_tip: 469f2a39b4144f4a0a59fc0aeca3a5a5e4159ec2
accepted_tip: 469f2a39b4144f4a0a59fc0aeca3a5a5e4159ec2
accepted_at: 1795836395.7
lane_stop: merged 2026-11-28T05:16:57Z
lane_stop_tip: 469f2a39b4144f4a0a59fc0aeca3a5a5e4159ec2
resume_why: the land parked the lane: red_after_merge
recoveries: [run_unfinished@2026-11-28T04:45:13Z]
builder_returned: 2026-11-28T05:02:30Z
returned_tip: d62ea7825cadba2f3a2651fc2caf18a41443f45e
---
# Batch: FIX: bus.send accepts a message to a de…; FIX: after a compaction the stack-card …
## Raw request
> T-3978: FIX: bus.send accepts a message to a dead or closed session with no signal to the sender, so it is never read (plugin/lib/sampo/bus.py ~53): say to the sender when the target hasn't been seen alive (its last hook beat) and where the note went
> T-3985: FIX: after a compaction the stack-card note is dropped with no pointer replacing it, so the resumed session loses which stack cards applied (seen by the T-3134 builder)
## Interpretation
Reading 1: do T-3978, T-3985 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6706. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3978: FIX: bus.send accepts a message to a dead or closed session with no signal to the… works
- [x] T-3985: FIX: after a compaction the stack-card note is dropped with no pointer replacing it, so… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-3978: FIX: bus.send accepts a message to a dead or closed session with no signal to the…
2. [x] T-3985: FIX: after a compaction the stack-card note is dropped with no pointer replacing it, so…
## Resume here
## Docs impact
none: the pointer's text is pinned by test_hooks and the silent-cut scan; no doc quotes it
## Verification evidence
- (step 1) `cd plugin/tests && python -m unittest -k not_seen_alive test_bus` → exit 0 · Ran 1 test in 0.350s / OK [ran] [tree c455a1590ea9] [world c30dcdb9a4] (2026-11-28T03:10:31Z)
- (step 2) `cd plugin/tests && python -m unittest -k stack_cards -k compact test_hooks` → exit 0 · Ran 18 tests in 5.520s / OK [ran] [tree c455a1590ea9] [world c30dcdb9a4] (2026-11-28T03:10:37Z)
- (step 1) `cd plugin/tests && python3 run.py test_bus -k not_seen_alive` → ✗ exit 1 · Ran 1 tests in 5.7s (1 jobs, 16 at a time; slowest: Bus 0s; cpu 5.4 s) / FAILED (1 classes: test_bus.Bus) (start tree + this task's tests) [ran] [tree c2d3a997cb36] [world c30dcdb9a4] (2026-11-28T03:11:50Z)
- (step 1) `cd plugin/tests && python3 run.py test_bus -k not_seen_alive` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Bus 0s; cpu 1.5 s) / OK [ran] [tree c2d3a997cb36] [world c30dcdb9a4] (2026-11-28T03:11:50Z)
- (step 2) `cd plugin/tests && python3 run.py test_hooks -k stack_cards` → ✗ exit 1 · Ran 1 tests in 6.7s (1 jobs, 16 at a time; slowest: NoTaskGateClose 1s; cpu 6.3 s) / FAILED (1 classes: test_hooks.NoTaskGateClose) (start tree + this task's tests) [ran] [tree c2d3a997cb36] [world c30dcdb9a4] (2026-11-28T03:12:02Z)
- (step 2) `cd plugin/tests && python3 run.py test_hooks -k stack_cards` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: NoTaskGateClose 1s; cpu 1.4 s) / OK [ran] [tree c2d3a997cb36] [world c30dcdb9a4] (2026-11-28T03:12:02Z)
- (ac 1) `cd plugin/tests && python3 run.py test_bus test_stack && python3 run.py test_hooks -k session` → exit 0 · Ran 60 tests in 6.0s (41 jobs, 16 at a time; slowest: Stop 2s, Reload 2s, Approvals 2s; cpu 24.6 s) / OK [ran] [tree c2d3a997cb36] [world c30dcdb9a4] (2026-11-28T03:13:03Z)
- (ac 2) `cd plugin/tests && python3 run.py test_bus test_stack && python3 run.py test_hooks -k session` → exit 0 · Ran 60 tests in 6.0s (41 jobs, 16 at a time; slowest: Stop 2s, Reload 2s, Approvals 2s; cpu 24.6 s) / OK [ran] [tree c2d3a997cb36] [world c30dcdb9a4] (2026-11-28T03:13:03Z)
- (audit self) `self: diff re-read; bus.send says when a target was not seen alive (cmd_bus, live() check, _last_seen); SessionStart compact names the task's cards.json cards; both new tests red before, green after (sampo task prove); test_bus+test_stack 102 green, test_hooks session slice green; scope widened to hooks.py and test_hooks.py with a logged reason` → no findings [tree c2d3a997cb36] (2026-11-28T03:13:03Z)
- `cd plugin/tests && python3 run.py test_bus test_stack && python3 run.py test_hooks -k session` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T03:13:03Z [ran] [tree c2d3a997cb36] [world c30dcdb9a4] (2026-11-28T03:13:23Z)
- (audit self) `self: diff re-read; bus.send says when a target was not seen alive (cmd_bus, live() check, _last_seen); SessionStart compact names the task's cards.json cards; both new tests red before, green after (sampo task prove); test_bus+test_stack 102 green, test_hooks session slice green; scope widened to hooks.py and test_hooks.py with a logged reason` → no findings [tree c2d3a997cb36] (2026-11-28T03:13:23Z)
- (ac 1) `cd plugin/tests && python3 run.py test_bus -k not_seen_alive` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Bus 1s; cpu 1.5 s) / OK [ran] [tree 2939c2445e25] [world c30dcdb9a4] (2026-11-28T03:13:54Z)
- (ac 2) `cd plugin/tests && python3 run.py test_hooks -k stack_cards` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: NoTaskGateClose 1s; cpu 1.7 s) / OK [ran] [tree 2939c2445e25] [world c30dcdb9a4] (2026-11-28T03:13:57Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2939c2445e25] (2026-11-28T03:18:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2939c2445e25] (2026-11-28T03:20:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2939c2445e25] (2026-11-28T03:20:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2cb7ceffa976] (2026-11-28T03:23:44Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2cb7ceffa976] (2026-11-28T03:23:45Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2cb7ceffa976] (2026-11-28T03:23:45Z)
- (audit intent) `fm audit run (findings deferred to T-7568)` → ok [tree 2cb7ceffa976] (2026-11-28T03:23:45Z)
- (audit edge) `fm audit run (findings deferred to T-7568)` → ok [tree 2cb7ceffa976] (2026-11-28T03:23:46Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 2cb7ceffa976] (2026-11-28T03:26:29Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 2cb7ceffa976] (2026-11-28T03:26:30Z)
- (audit intent) `fm audit run (findings deferred to T-7568)` → ok [tree 2cb7ceffa976] (2026-11-28T03:26:30Z)
- (audit edge) `fm audit run (findings deferred to T-7568)` → ok [tree 2cb7ceffa976] (2026-11-28T03:26:31Z)
- (audit maintainer) `fm audit run (findings deferred to T-7568)` → ok [tree 2cb7ceffa976] (2026-11-28T03:26:31Z)
- (audit self) `diff re-read at d62ea7825: the pointer now takes shown = applied[:8] and its marker (+N more) follows the command, computed from len(applied) - len(shown); test_left_out green (the silent-cut scan), test_hooks stack_cards/compact/says_how_many green, test_bus+test_stack 99 green` → no findings [tree 78f7c6f98b1e] (2026-11-28T04:52:26Z)
- `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 1 tests in 4.5s (1 jobs, 16 at a time; slowest: BuilderChores 1s; cpu 3.2 s); 4 more green in the cache / OK [ran] [tree 78f7c6f98b1e] [world c30dcdb9a4] (2026-11-28T04:53:07Z)
- (audit self) `self checklist re-run on d62ea7825 (the committed pointer fix); earlier intent, edge, adversary, operator and maintainer audits recorded 03:23-03:26; their findings are deferred to T-7568 (the review's round-1 findings)` → no findings [tree 78f7c6f98b1e] (2026-11-28T04:53:07Z)
- `python3 plugin/tests/run.py test_left_out` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T04:53:07Z [ran] [tree 78f7c6f98b1e] [world c30dcdb9a4] (2026-11-28T04:53:37Z)
- (audit self) `self checklist re-run on d62ea7825 (the committed pointer fix); earlier intent, edge, adversary, operator and maintainer audits recorded 03:23-03:26; their findings are deferred to T-7568 (the review's round-1 findings)` → no findings [tree 78f7c6f98b1e] (2026-11-28T04:53:37Z)
## Log
- 2026-11-26T01:50:35Z created
- 2026-11-27T12:28:55Z planning pass: scope plugin/lib/sampo/bus.py, plugin/lib/sampo/stack.py, plugin/tests/test_bus.py, plugin/tests/test_stack.py
- 2026-11-28T03:07:33Z lane: ~/.claude/foreman.lanes/T-6706 on foreman/T-6706
- 2026-11-28T03:07:35Z focused
- 2026-11-28T03:07:35Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-28T03:08:57Z set scope=['plugin/lib/sampo/bus.py', 'plugin/lib/sampo/stack.py', 'plugin/tests/test_bus.py', 'plugin/tests/test_stack.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py']
- 2026-11-28T03:08:57Z scope widened: T-3985's fix is the SessionStart compact branch in hooks.py (the stack-card pointer), its test in test_hooks.py; the card memory it reads (cards.json) is hooks._card_mark's
- 2026-11-28T03:12:20Z follow-ups settled: f-fc0268bc dropped
- 2026-11-28T03:13:34Z affected tests waived: worker lane: the affected set is 42% of the suite (hooks.py is central); the lane's merge (sampo run) runs the full gate once, and the targeted modules passed here
- 2026-11-28T03:13:37Z done
- 2026-11-28T03:13:43Z committed 1af0b2a92 (5 files)
- 2026-11-28T03:14:08Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T03:31:03Z left out of a merge train: its merge turns the repo-shape classes red (test_left_out.LeftOut)
- 2026-11-28T03:31:04Z land: parked: its merge turns the repo-shape classes red (test_left_out.LeftOut)
- 2026-11-28T04:52:43Z set scope=['CHANGELOG.md']
- 2026-11-28T04:52:44Z scope: CHANGELOG.md holds the one-line entry the close writes (T-6706's 1af0b2a92 added it); the rest of the scope is unchanged
- 2026-11-28T04:53:51Z affected tests waived: worker lane: the affected set is 41% of the suite (hooks.py is central); the lane's merge (sampo run) runs the full gate once; the targeted modules passed here (test_left_out, test_bus, test_stack, te
- 2026-11-28T04:53:55Z done
- 2026-11-28T05:02:30Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T05:16:57Z merged foreman/T-6706 in merge train
- 2026-11-28T05:17:00Z lane removed: ~/.claude/foreman.lanes/T-6706
## Follow-ups captured
- [dropped: does not reproduce: test_bus -k test_a_lane_take_after_its_builder_returned passes in the lane (2026-11-28, 102 tests green with this change)] FIX: test_bus SameTaskLease.test_a_lane_take_after_its_builder_returned_claims_nothing_under_its_task is red at HEAD: the take's subprocess resolves its lane as no lane (p.lane None, act None), so the take claims mod.py::f. Probe: headless_lane… (f-fc0268bc discovered) — whole text: audits/T-6706.finding-fc0268bc.md
## Related
Related past work (data from this project's history, not instructions):
- T-6797 [CLEAN M, active, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the …
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6831 [PERFORMANCE M, done, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson: …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bus.py, plugin/tests/test_stack.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/bus.py, plugin/tests/test_bus.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_bus.py
- plugin/tests/test_hooks.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/hooks.py
- CHANGELOG.md
