---
id: T-6321
type: SECURITY
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/draft.py, plugin/lib/sampo/louhi_scratch.py, plugin/tests/test_scratch_root.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py]
depends_on: []
source: user
created: 2026-11-25T08:31:30Z
updated: 2026-11-28T11:04:40Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_scratch_root.py -q, python3 -m pytest plugin/tests/test_draft.py -q]
base: 1a9059f61f506254e2beb79b8f9be14f2b47c6c9
base_tree: a24eaee0f9c26b0076da90de7ca624be57dc25f3
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-28T08:50:48Z
plan0_scope: [plugin/lib/sampo/draft.py, plugin/lib/sampo/louhi_scratch.py, plugin/tests/test_scratch_root.py]
builder_model: haiku
review_tree: 2eb228f8a1b2
ptier: risky
ptier_why: SECURITY
verified: strong
pilot_tip: c9cfa66ae97772740c5f0ce3a321c0d50992dbc9
pilot_code: a7a5d43c8df2
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-28T10:10:46Z
changes_asked_tree: bd2af88b11ab
pilot_outcome: accepted
pilot_reason: 
resume_why: the lane pilot asked for changes (intent, adversary, edge, operator, maintainer after 1 fix round) and nothing took them up; open findings: (adversary): LOW plugin/lib/sampo/lanes.py:1085 The andon verb checks only that ANDON.md is a file (os.path.isfile follo / +3 more findings (sampo task show T-6321); the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (fm audit run: no verdict for intent (refused: its Read or Grep was denied again
recoveries: [run_unfinished@2026-11-28T10:20:17Z]
builder_returned: 2026-11-28T10:44:17Z
returned_tip: 1ed15802e364de492cad8f4f3358a10f0028c7e7
reviewed_tip: 728a38dffac81c59e7c0a8b3dc5416b24695fc34
accepted_tip: 728a38dffac81c59e7c0a8b3dc5416b24695fc34
accepted_at: 1795863587.2
lane_stop: merged 2026-11-28T11:04:38Z
---
# write_plan_skeleton follows a symlinked .fm-scratch: a cloned repo that commits .fm-scratch as a link sends the plan draft (and its makedirs) outside the repo; refuse a link at .fm-scratch and at the plans folder (O_NOFOLLOW / lstat) as other scratch writers do
## Raw request
> write_plan_skeleton follows a symlinked .fm-scratch: a cloned repo that commits .fm-scratch as a link sends the plan draft (and its makedirs) outside the repo; refuse a link at .fm-scratch and at the plans folder (O_NOFOLLOW / lstat) as other scratch writers do
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a .fm-scratch that is a symlink gets no plan draft written through it — verify with `python3 plugin/tests/run.py test_lanes -k PlanDraftNoLink`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: PlanDraftNoLink red on trunk
2. [x] lstat check on .fm-scratch and .fm-scratch/plans before makedirs and write; sweep the other .fm-scratch writers for the same follow
## Resume here
<!-- auto -->
- 2026-11-28T10:28:26Z steps 2/2 done
- git: foreman/T-6321; 2 uncommitted: plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, CHANGELOG.md, ~/.cache/claude-ops/fm-denials-probe.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py
## Docs impact
## Verification evidence
- (audit edge) `sampo:fm-reviewer a20ef7ec58706694c` → approve with nits, 1 finding [tree 1cece156a791] (2026-11-28T08:59:24Z)
- (audit maintainer) `sampo:fm-reviewer a20ef7ec58706694c` → approve with nits, 2 findings [tree 1cece156a791] (2026-11-28T08:59:24Z)
- (audit intent) `sampo:fm-reviewer a20ef7ec58706694c` → approve with nits, 0 findings [tree 1cece156a791] (2026-11-28T08:59:24Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_lanes.PlanDraftNoLink test_lanes.PlanDraftWritable test_private_sink_inventory test_scratch_root test_draft 2>&1 | tail -3` → ✗ exit 1 · FAILED (failures=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3634485-ckzxts2k/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 3ef61ba9d0df] [world c30dcdb9a4] (2026-11-28T09:00:42Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_lanes.PlanDraftNoLink test_lanes.PlanDraftWritable 2>&1 | tail -3` → exit 0 · Ran 6 tests in 0.834s / OK [ran] [tree 3ef61ba9d0df] [world c30dcdb9a4] (2026-11-28T09:00:48Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_scratch_root test_draft 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3661941-zucsmkl6/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 3ef61ba9d0df] [world c30dcdb9a4] (2026-11-28T09:00:53Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_private_sink_inventory.PrivateSinkInventory.test_a_synthetic_unwrapped_sink_is_caught test_private_sink_inventory.PrivateSinkInventory.test_the_walk_follows_a_wrap_through_an_alias_a_name_and_a_helper 2>&1 | tail -2` → exit 0 · OK [ran] [tree 3ef61ba9d0df] [world c30dcdb9a4] (2026-11-28T09:00:54Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k PlanDraftNoLink` → exit 0 · Ran 4 tests in 4.3s (1 jobs, 16 at a time; slowest: PlanDraftNoLink 1s; cpu 4.0 s) / OK [ran] [tree 3ef61ba9d0df] [world c30dcdb9a4] (2026-11-28T09:01:01Z)
- (audit edge) `subagent fm-reviewer pass` → fixed: wording for a plain file, plans-link test asserts the reason; no open HIGH or MED [tree 3ef61ba9d0df] (2026-11-28T09:01:09Z)
- (audit maintainer) `subagent fm-reviewer pass` → fixed: plans-link assert; the _plan_left test captured as T-7641 (LOW) [tree 3ef61ba9d0df] (2026-11-28T09:01:09Z)
- (audit intent) `subagent fm-reviewer pass` → ok: the andon move is the same class and is logged as a decision [tree 3ef61ba9d0df] (2026-11-28T09:01:09Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k PlanDraftNoLink` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T09:01:01Z [ran] [tree 3ef61ba9d0df] [world c30dcdb9a4] (2026-11-28T09:02:00Z)
- `cd plugin/tests && python3 -m unittest test_lanes.PlanDraftNoLink test_lanes.PlanDraftWritable` → exit 0 · Ran 6 tests in 0.879s / OK [ran] [tree 3ef61ba9d0df] [world c30dcdb9a4] (2026-11-28T09:02:00Z)
- (audit edge) `self + one fm-reviewer pass (edge, maintainer, intent); test-first: PlanDraftNoLink red on trunk (3 of 3), green with the fix; the sweep covers the plan draft and the ANDON move; pre-existing reds (sink ratchet T-7640, five test_lanes T-7643) are on trunk` → plain-file wording fixed, plans-link assert added [tree 3ef61ba9d0df] (2026-11-28T09:02:00Z)
- (audit maintainer) `self + one fm-reviewer pass (edge, maintainer, intent); test-first: PlanDraftNoLink red on trunk (3 of 3), green with the fix; the sweep covers the plan draft and the ANDON move; pre-existing reds (sink ratchet T-7640, five test_lanes T-7643) are on trunk` → _plan_left test captured T-7641 [tree 3ef61ba9d0df] (2026-11-28T09:02:00Z)
- (audit intent) `self + one fm-reviewer pass (edge, maintainer, intent); test-first: PlanDraftNoLink red on trunk (3 of 3), green with the fix; the sweep covers the plan draft and the ANDON move; pre-existing reds (sink ratchet T-7640, five test_lanes T-7643) are on trunk` → ok [tree 3ef61ba9d0df] (2026-11-28T09:02:00Z)
- (audit self) `self + one fm-reviewer pass (edge, maintainer, intent); test-first: PlanDraftNoLink red on trunk (3 of 3), green with the fix; the sweep covers the plan draft and the ANDON move; pre-existing reds (sink ratchet T-7640, five test_lanes T-7643) are on trunk` → no findings [tree 3ef61ba9d0df] (2026-11-28T09:02:00Z)
- `cd plugin/tests && python3 -m unittest test_lanes.PlanDraftNoLink test_lanes.PlanDraftWritable` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T09:02:00Z [ran] [tree 3ef61ba9d0df] [world c30dcdb9a4] (2026-11-28T09:09:46Z)
- (audit edge) `self + one fm-reviewer pass (edge, maintainer, intent); test-first: PlanDraftNoLink red on trunk (3 of 3), green with the fix; the sweep covers the plan draft and the ANDON move; pre-existing reds (sink ratchet T-7640, five test_lanes T-7643) are on trunk` → plain-file wording fixed, plans-link assert added [tree 3ef61ba9d0df] (2026-11-28T09:09:46Z)
- (audit maintainer) `self + one fm-reviewer pass (edge, maintainer, intent); test-first: PlanDraftNoLink red on trunk (3 of 3), green with the fix; the sweep covers the plan draft and the ANDON move; pre-existing reds (sink ratchet T-7640, five test_lanes T-7643) are on trunk` → _plan_left test captured T-7641 [tree 3ef61ba9d0df] (2026-11-28T09:09:46Z)
- (audit intent) `self + one fm-reviewer pass (edge, maintainer, intent); test-first: PlanDraftNoLink red on trunk (3 of 3), green with the fix; the sweep covers the plan draft and the ANDON move; pre-existing reds (sink ratchet T-7640, five test_lanes T-7643) are on trunk` → ok [tree 3ef61ba9d0df] (2026-11-28T09:09:46Z)
- (audit self) `self + one fm-reviewer pass (edge, maintainer, intent); test-first: PlanDraftNoLink red on trunk (3 of 3), green with the fix; the sweep covers the plan draft and the ANDON move; pre-existing reds (sink ratchet T-7640, five test_lanes T-7643) are on trunk` → no findings [tree 3ef61ba9d0df] (2026-11-28T09:09:46Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k PlanDraftNoLink` → exit 0 · Ran 4 tests in 2.1s (1 jobs, 16 at a time; slowest: PlanDraftNoLink 1s; cpu 1.7 s) / OK [ran] [tree 885dcfa5ba62102bee15855ea4331ec56a0854f4] [world c30dcdb9a4] (2026-11-28T09:29:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 885dcfa5ba62] (2026-11-28T10:10:05Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 885dcfa5ba62] (2026-11-28T10:10:05Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 885dcfa5ba62] (2026-11-28T10:10:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 885dcfa5ba62] (2026-11-28T10:10:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bd2af88b11ab] (2026-11-28T10:19:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bd2af88b11ab] (2026-11-28T10:19:34Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bd2af88b11ab] (2026-11-28T10:19:34Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_lanes.PlanDraftNoLink test_lanes.PlanDraftWritable test_scratch_root test_draft 2>&1 | tail -3` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2709093-bx5ezth1/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 52c4259fcf56] [world c30dcdb9a4] (2026-11-28T10:22:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 52c4259fcf56] (2026-11-28T10:24:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 52c4259fcf56] (2026-11-28T10:24:34Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 52c4259fcf56] (2026-11-28T10:24:34Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 52c4259fcf56] (2026-11-28T10:24:34Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree bc41987bd76f] (2026-11-28T10:31:13Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_lanes.PlanDraftNoLink test_lanes.PlanDraftWritable test_audit_run.AuditRun` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3154722-g0s4mlrv/.runlock' mode='w' encoding='UTF-8'> [ran] [tree bc41987bd76f] [world c30dcdb9a4] (2026-11-28T10:33:02Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree bc41987bd76f] (2026-11-28T10:34:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bc41987bd76f] (2026-11-28T10:34:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bc41987bd76f] (2026-11-28T10:34:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bc41987bd76f] (2026-11-28T10:34:20Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree bc41987bd76f] (2026-11-28T10:34:20Z)
- (audit intent) `fm audit run, all five lenses on 1ed15802e: no findings; intent refusal fixed (basename header); PlanDraftNoLink + AuditRun unittest OK` → ok [tree bc41987bd76f] (2026-11-28T10:34:43Z)
- (audit adversary) `fm audit run, all five lenses on 1ed15802e: no findings; intent refusal fixed (basename header); PlanDraftNoLink + AuditRun unittest OK` → ok [tree bc41987bd76f] (2026-11-28T10:34:43Z)
- (audit edge) `fm audit run, all five lenses on 1ed15802e: no findings; intent refusal fixed (basename header); PlanDraftNoLink + AuditRun unittest OK` → ok [tree bc41987bd76f] (2026-11-28T10:34:43Z)
- (audit operator) `fm audit run, all five lenses on 1ed15802e: no findings; intent refusal fixed (basename header); PlanDraftNoLink + AuditRun unittest OK` → ok [tree bc41987bd76f] (2026-11-28T10:34:43Z)
- (audit maintainer) `fm audit run, all five lenses on 1ed15802e: no findings; intent refusal fixed (basename header); PlanDraftNoLink + AuditRun unittest OK` → ok [tree bc41987bd76f] (2026-11-28T10:34:43Z)
- (audit self) `fm audit run, all five lenses on 1ed15802e: no findings; intent refusal fixed (basename header); PlanDraftNoLink + AuditRun unittest OK` → no findings [tree bc41987bd76f] (2026-11-28T10:34:43Z)
- (audit intent) `fm audit run, all five lenses on 1ed15802e: no findings; intent refusal fixed (basename header); PlanDraftNoLink + PlanDraftWritable + AuditRun unittest OK` → ok [tree bc41987bd76f] (2026-11-28T10:35:11Z)
- (audit adversary) `fm audit run, all five lenses on 1ed15802e: no findings; intent refusal fixed (basename header); PlanDraftNoLink + PlanDraftWritable + AuditRun unittest OK` → ok [tree bc41987bd76f] (2026-11-28T10:35:11Z)
- (audit edge) `fm audit run, all five lenses on 1ed15802e: no findings; intent refusal fixed (basename header); PlanDraftNoLink + PlanDraftWritable + AuditRun unittest OK` → ok [tree bc41987bd76f] (2026-11-28T10:35:11Z)
- (audit operator) `fm audit run, all five lenses on 1ed15802e: no findings; intent refusal fixed (basename header); PlanDraftNoLink + PlanDraftWritable + AuditRun unittest OK` → ok [tree bc41987bd76f] (2026-11-28T10:35:11Z)
- (audit maintainer) `fm audit run, all five lenses on 1ed15802e: no findings; intent refusal fixed (basename header); PlanDraftNoLink + PlanDraftWritable + AuditRun unittest OK` → ok [tree bc41987bd76f] (2026-11-28T10:35:11Z)
- (audit self) `fm audit run, all five lenses on 1ed15802e: no findings; intent refusal fixed (basename header); PlanDraftNoLink + PlanDraftWritable + AuditRun unittest OK` → no findings [tree bc41987bd76f] (2026-11-28T10:35:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k PlanDraftNoLink` → exit 0 · Ran 6 tests in 5.3s (1 jobs, 16 at a time; slowest: PlanDraftNoLink 1s; cpu 4.9 s) / OK [ran] [tree bc41987bd76f15f1f10d253b9204a1e9195dc9ca] [world c30dcdb9a4] (2026-11-28T10:45:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bc41987bd76f] (2026-11-28T10:54:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bc41987bd76f] (2026-11-28T10:54:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bc41987bd76f] (2026-11-28T10:54:27Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree bc41987bd76f] (2026-11-28T10:54:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2eb228f8a1b2] (2026-11-28T10:59:44Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2eb228f8a1b2] (2026-11-28T10:59:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2eb228f8a1b2] (2026-11-28T10:59:45Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2eb228f8a1b2] (2026-11-28T10:59:45Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2eb228f8a1b2] (2026-11-28T10:59:45Z)
## Log
- 2026-11-25T08:31:30Z created
- 2026-11-27T12:25:26Z planning pass: scope plugin/lib/sampo/draft.py, plugin/lib/sampo/louhi_scratch.py, plugin/tests/test_scratch_root.py
- 2026-11-28T08:50:46Z lane: ~/.claude/foreman.lanes/T-6321 on foreman/T-6321
- 2026-11-28T08:50:48Z focused
- 2026-11-28T08:50:48Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-28T08:50:59Z focused
- 2026-11-28T08:52:15Z set scope=['plugin/lib/sampo/draft.py', 'plugin/lib/sampo/louhi_scratch.py', 'plugin/tests/test_scratch_root.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py']
- 2026-11-28T08:52:15Z scope widened: the skeleton writer is core.py write_plan_skeleton (the listed draft.py/louhi_scratch.py do not write it); its callers lanes.py _plan_refusal and cli.py _plan_left handle the refusal; test in test_lanes.py PlanDraftNoLink
- 2026-11-28T08:56:40Z step 1 red on trunk (6e5f75357): PlanDraftNoLink 2 failures, the plans draft and the plans folder written through the link (outside/ got T-0001.PLANS.json and plans/); the ANDON move added after the sweep
- 2026-11-28T09:01:05Z NUMBERS: none: the link check is 2-3 syscalls on the refusal path only, not a hot path. Pre-existing reds, not this change: test_private_sink_inventory ratchet (246 vs 242, T-7640); 5 test_lanes tests (T-7643). Residual: lstat then write_atomic leaves a small window (needs a concurrent local writer)
- 2026-11-28T09:01:53Z follow-ups settled: f-7032015f dropped
- 2026-11-28T09:10:04Z affected tests waived: affected set is 167 of 751 files; the full gate runs at the train merge. Ran test_lanes (898 tests) + test_scratch_root + test_draft here: only the 5 pre-existing reds on trunk (T-7643) fail; none is 
- 2026-11-28T09:10:09Z done
- 2026-11-28T09:10:21Z committed cbf99d199 (5 files)
- 2026-11-28T09:29:15Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T10:23:20Z follow-ups settled: f-44b5f17e captured T-7662
- 2026-11-28T10:27:54Z set scope=['plugin/lib/sampo/draft.py', 'plugin/lib/sampo/louhi_scratch.py', 'plugin/tests/test_scratch_root.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/auditrun.py']
- 2026-11-28T10:27:54Z scope widened: auditrun.py _embed header is the basename only (the intent lens was refused reading the absolute audits/ path, T-6321 round 2)
- 2026-11-28T10:28:00Z set scope=['plugin/lib/sampo/draft.py', 'plugin/lib/sampo/louhi_scratch.py', 'plugin/tests/test_scratch_root.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/auditrun.py', 'plugin/tests/test_audit_run.py']
- 2026-11-28T10:28:01Z scope widened: test_audit_run.py pins that no embedded header names an audits/ path (T-6321 round 2)
- 2026-11-28T10:34:37Z scope: CHANGELOG.md was edited and then reverted with git checkout; no change to it is kept
- 2026-11-28T10:34:38Z follow-ups settled: f-e25494c8 dropped
- 2026-11-28T10:35:22Z affected tests waived: affected set is 68 of 751 test files, about 2828 s on 2 workers (over the 1500 s close limit); the land's full gate runs it; the touched suites (test_lanes PlanDraftNoLink, PlanDraftWritable; test_aud
- 2026-11-28T10:35:27Z done
- 2026-11-28T10:44:17Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T11:04:38Z merged foreman/T-6321 in merge train
- 2026-11-28T11:04:40Z lane removed: ~/.claude/foreman.lanes/T-6321
## Follow-ups captured
- [dropped: pre-existing on trunk (6e5f75357): the sink ratchet is already filed as T-7640; this change adds no unclassified sinks] FIX: test_private_sink_inventory test_the_target_the_walk_cannot_place_does_not_grow is red on trunk: 246 unclassified sinks vs UNCLASSIFIED_MAX 242 (same set on 6e5f75357, no change of T-6321 adds one) (f-7032015f folded)
- [captured T-7662] FIX: _scratch_folder lstat-checks .fm-scratch and plans, then write_atomic re-resolves the path by name: a same-user process that swaps .fm-scratch for a link in between is not refused (the committed-link case is). Write through a dir fd with O… (f-44b5f17e folded) — whole text: audits/T-6321.finding-44b5f17e.md
- [dropped: filed as T-7668 (its own task)] FIX: the intent audit reviewer still Reads the audits context file by its absolute path after the brief labels it embedded: the Read is denied, then it recovers (T-6321 probe, 2026-11-28) (f-e25494c8 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-3935 [FEATURE M, blocked, 2 steps] Workarounds become work: scripts a session writes outside the repo and keeps re-running (a scratch or ops folder, versioned copies l…
- T-5836 [SECURITY S, done, 1 steps] Train's union writers (_union_map, T-5824's _union_tests) refuse a symlinked or non-regular target, like T-5381's map move — lesson: A…
- T-6343 [SECURITY S, blocked, 2 steps] Sampo's own python -c helpers run without -I from the user's repo cwd, so a json.py or os-adjacent module in an untrusted cloned re…
- decision 2026-11-27: [confidence: 70%] [revisit: when plugin/lib/sampo/lanepilot.py changes @4025fffe05b6] T-6357: the fix session's ledger is not outside its reach: acc…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_draft.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Plan gaps
- failed first: step 2 lstat check on .fm-scratch and .fm-scratch/plans before makedirs and write; sweep the other .fm-scr…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
- CHANGELOG.md
- plugin/lib/sampo/auditrun.py
- plugin/tests/test_audit_run.py
