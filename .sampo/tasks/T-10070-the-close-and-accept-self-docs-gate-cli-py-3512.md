---
id: T-10070
type: FIX
tier: S
status: active
priority: urgent
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_close_gates.py]
depends_on: []
source: discovered
created: 2026-12-02T15:34:30Z
updated: 2026-12-03T20:45:23Z
asked: derived
builder: 2026-12-02T16:19:32Z
builder_model: haiku
builder_local: jarvis
lane: ~/.claude/foreman/.claude/worktrees/agent-aeb73fd3acf6a6bb1
lane_branch: worktree-agent-aeb73fd3acf6a6bb1
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-12-02T16:23:42Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_close_gates.py]
lane_started: 2026-12-02T16:24:42Z
verify_gaps: []
pilot_for: tip:0fbc638c4d28a07c36c43f4ba1df3e832a4233fd
review_tree: a7004d6b78a1
lane_passed: {"tree": "ddcc6a3d9e76ac9232cc76ed2e6eaf95bc727a24", "cmds": ["python3 plugin/tests/run.py test_close_gates -k self_docs"]}
reviewed_tip: 1b88f96095decb7ebdf7e1a426217a1fb79334c2
ptier: small
ptier_why: claimed S
accepted_tip: 1b88f96095decb7ebdf7e1a426217a1fb79334c2
accepted_at: 1796330723.5
pilot_tip: 0fbc638c4d28a07c36c43f4ba1df3e832a4233fd
pilot_inputs: fe8a8103c0c12fed0406479024d68b436683b3ea63a6e47008611aa0c2cc1fad
pilot_code: 689ba8f5e534
pilot_ok: [adversary:0fbc638c4d28a07c36c43f4ba1df3e832a4233fd, edge:0fbc638c4d28a07c36c43f4ba1df3e832a4233fd]
pilot_relayed: 2026-12-03T00:30:32Z
pilot_reason: sampo: refused: T-10070 not accepted, nothing recorded: the close would refuse this lane: no CHANGELOG line in its Close fields. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens) and the lines it names
deferred_to: T-10263
deferred_tree: a7004d6b78a1
pilot_done_at: 2026-12-03T03:50:04Z
pilot_started: 1796245355
resolves: [changes_asked@2026-12-02T21:02:36Z]
lane_stop: refused 2026-12-02T23:05:01Z
lane_stop_tip: 86895aa33a57783c040ac9424d36feb6b6c7b5ee
run_kept: ~/.claude/foreman/.claude/worktrees/agent-aeb73fd3acf6a6bb1
recoveries: [run_unfinished@2026-12-03T00:15:16Z]
changes_asked: lane-pilot
changes_asked_at: 2026-12-03T00:29:11Z
changes_asked_tree: a7004d6b78a1
pilot_exc_tip: 0fbc638c4d28a07c36c43f4ba1df3e832a4233fd
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:50:04Z
inferred_deps: [T-7334, T-10042]
inferred_why: T-7334: named in its request; T-10042: named in its request
pilot_done_for: tip:0fbc638c4d28a07c36c43f4ba1df3e832a4233fd
pilot_done_tip: 0fbc638c4d28a07c36c43f4ba1df3e832a4233fd
pilot_outcome: exception
---
# The close and accept self-docs gate (cli.py:3512 doctor.check_self_docs() with no args)…
## Raw request
> The close and accept self-docs gate (cli.py:3512 doctor.check_self_docs() with no args) reads the main checkout's MASTER.md, not the lane's tree, so any uncommitted doc line in the main checkout refuses every lane's close and accept (4th time: T-5778, T-7334, T-7364, T-10042). Pass the lane's tree (p.root) as T-9061 already does for accept's files; test: a dirty main-checkout MASTER.md naming a fake command does not refuse a clean lane's close
## Interpretation
The self-docs close/accept gate must judge the docs of the tree being closed or accepted (the lane's worktree for an accept or land, the project root for a close), never the running plugin's own checkout, so an uncommitted line in the main checkout's MASTER.md no longer refuses every lane.
## Assumptions (confidence)
## Acceptance criteria
- [ ] an accept-path call cli._self_docs_gaps(p, b, view, tree=LANE) asks doctor.check_self_docs for LANE and LANE/plugin, not the running checkout — verify with `python3 plugin/tests/run.py test_close_gates -k self_docs`
- [ ] train.py's accept gaps pass the lane's path as the tree, and the close in cli.py passes p.root — verify with `python3 plugin/tests/run.py test_close_one_view test_close_gates`
## Non-goals
## Approach (options → choice → why)
Options: (a) give _self_docs_gaps a tree argument and call doctor.check_self_docs(tree, tree/plugin); (b) read MASTER.md at the lane tip with git show; (c) skip the gate during land. Choice (a): check_self_docs already takes home and plugin (cli.py:9821 and doctor.py:3739 call it that way), so this is the smallest change that reads the right files, and (c) would let stale docs merge.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red first in plugin/tests/test_close_gates.py next to test_the_self_docs_gate_still_counts_the_lanes_own_cli_change: patch doctor.check_self_docs with a mock, call cli._self_docs_gaps(lp, b, tree=lp) for a lane that changed plugin/lib/sampo/cli.py, assert the mock was called with (lp, os.path.join(lp, 'plugin')); it fails today (no tree argument).
2. [x] plugin/lib/sampo/cli.py _self_docs_gaps (about line 3503): add tree=None; call doctor.check_self_docs(root, os.path.join(root, 'plugin')) with root = tree or p.root; the close caller (about line 2093) keeps its call (p.root is used).
3. [x] plugin/lib/sampo/train.py about line 8004: pass tree=path to cli._self_docs_gaps; run test_close_gates, test_close_one_view and test_doctor green.
## Resume here
## Docs impact
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_close_one_view test_close_gates` → ✗ exit 1 · Ran 7 tests in 44.0s (1 jobs, 14 at a time; slowest: Guard 4s; cpu 14.9 s); 122 more green in the cache / FAILED (1 classes: test_close_one_view.Guard) [ran] [world c30dcdb9a4] (2026-12-02T16:19:00Z)
- (ac 1) `python3 plugin/tests/run.py test_close_gates -k self_docs` → ✗ exit 1 · Ran 4 tests in 59.8s (4 jobs, 14 at a time; slowest: MergedTrunkLaneGates.test_the_self_docs_gate_ignores_the_cli_change_trunk_made 5s, MergedTrunkLan … ne_path_as_the_self_docs_tree 5s, MergedTrunkLaneGates.test_the_self_docs_gate_still_counts_the_lanes_own_cli_change 5s; cpu 8.3 s; waited 5 s of 60 s wall for a slot (9%), 11 s summed over jobs) / FAILED (2 classes: test_close_gates.MergedTrunkLaneGates.test_the_accept_close_refusals_pass_the_lane_path_as_the_self_docs_tree, test_close_gates.MergedTrunkLaneGates.test_the_self_docs_gate_reads_the_lane_tree_it_is_given_not_the_running_checkout) [ran] [tree fb612c8d2ee3] [world c30dcdb9a4] (2026-12-02T16:27:15Z)
- (ac 1) `python3 plugin/tests/run.py test_close_gates -k self_docs` → exit 0 · Ran 4 tests in 23.8s (4 jobs, 14 at a time; slowest: MergedTrunkLaneGates.test_the_accept_close_refusals_pass_the_lane_path_as_the_self_docs_tree 4s, MergedTrunkLaneGates.test_the_self_docs_gate_reads_the_lane_tree_it_is_given_not_the_running_checkout 3s, MergedTrunkLaneGates.test_the_self_docs_gate_ignores_the_cli_change_trunk_made 3s; cpu 3.7 s; waited 10 s of 24 s wall for a slot (41%), 19 s summed over jobs) / OK [ran] [tree 462e841ef020] [world c30dcdb9a4] (2026-12-02T16:29:54Z)
- (step 3) `python3 plugin/tests/run.py test_close_gates -k self_docs` → exit 0 · Ran 4 tests in 23.8s (4 jobs, 14 at a time; slowest: MergedTrunkLaneGates.test_the_accept_close_refusals_pass_the_lane_path_as_the_self_docs_tree 4s, MergedTrunkLaneGates.test_the_self_docs_gate_reads_the_lane_tree_it_is_given_not_the_running_checkout 3s, MergedTrunkLaneGates.test_the_self_docs_gate_ignores_the_cli_change_trunk_made 3s; cpu 3.7 s; waited 10 s of 24 s wall for a slot (41%), 19 s summed over jobs) / OK [ran] [tree 462e841ef020] [world c30dcdb9a4] (2026-12-02T16:29:54Z)
- (audit intent) `fm-reviewer read cli.py finish path and train.py _close; I confirmed task_root returns p.root once the branch is merged, so the close at cli.py:2093 judges main` → changes: HIGH cli.py:2093 the close still calls _self_docs_gaps(p, b) with no tree; in the land the lane is merged, so task_root gives main too: pass the lane folder while it exists (meta lane, a worktree) whether or not it is merged; MEDIUM test_close_gates.py:969-982 the tests only assert mock args: add an unmocked test with a dirty main MASTER.md naming fm frobnicate and a clean lane [tree 462e841ef020] (2026-12-02T16:56:29Z)
- (audit edge) `fm-reviewer read doctor.py _fm_commands` → changes: MEDIUM doctor.py:2028-2032 _fm_commands reads the running parser, so a lane that adds and documents a verb fails with 'fm X isn't an fm command' under tree=LANE: take the verb set from the judged tree, or accept verbs the lane's own cli.py defines [tree 462e841ef020] (2026-12-02T16:56:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 462e841ef020] (2026-12-02T16:59:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 462e841ef020] (2026-12-02T16:59:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 462e841ef020] (2026-12-02T16:59:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 462e841ef020] (2026-12-02T16:59:51Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e76940cb2cac] (2026-12-02T17:01:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e76940cb2cac] (2026-12-02T17:01:02Z)
- (audit edge) `fm audit run (findings deferred to T-10105)` → ok [tree e76940cb2cac] (2026-12-02T17:01:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ddcc6a3d9e76] (2026-12-02T21:14:16Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ddcc6a3d9e76] (2026-12-02T21:14:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ddcc6a3d9e76] (2026-12-02T21:14:26Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ddcc6a3d9e76] (2026-12-02T21:14:26Z)
- (step 1) `python3 plugin/tests/run.py test_close_gates -k self_docs` → exit 0 · Ran 6 tests in 3.3s (6 jobs, 14 at a time; slowest: MergedTrunkLaneGates.test_the_accept_close_refusals_pass_the_lane_path_as_the_self_docs_tree 1s, MergedTrunkLaneGates.test_the_self_docs_gate_reads_the_lane_tree_it_is_given_not_the_running_checkout 1s, MergedTrunkLaneGates.test_the_self_docs_gate_still_counts_the_lanes_own_cli_change 1s; cpu 3.7 s) / OK [ran] [tree 9e6297492fd6] [world c30dcdb9a4] (2026-12-03T00:20:36Z)
- (step 2) `python3 plugin/tests/run.py test_close_one_view test_close_gates` → exit 0 · Ran 0 tests in 17.4s (0 jobs, 14 at a time; slowest: ; cpu 13.3 s); 133 more green in the cache / OK [ran] [tree a7004d6b78a1] [world c30dcdb9a4] (2026-12-03T00:22:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a7004d6b78a1] (2026-12-03T00:29:46Z)
- (audit intent) `fm audit run (findings deferred to T-10263)` → ok [tree a7004d6b78a1] (2026-12-03T00:29:47Z)
- (audit edge) `fm audit run (findings deferred to T-10263)` → ok [tree a7004d6b78a1] (2026-12-03T00:29:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a7004d6b78a1] (2026-12-03T00:30:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a7004d6b78a1] (2026-12-03T00:30:25Z)
- (audit intent) `fm audit run (findings deferred to T-10263)` → ok [tree a7004d6b78a1] (2026-12-03T00:30:25Z)
- (audit intent) `fm audit run (findings deferred to T-10263)` → ok [tree a7004d6b78a1] (2026-12-03T01:35:24Z)
- (audit adversary) `fm audit run (findings deferred to T-10263)` → ok [tree a7004d6b78a1] (2026-12-03T01:35:25Z)
- (audit edge) `fm audit run (findings deferred to T-10263)` → ok [tree a7004d6b78a1] (2026-12-03T01:35:26Z)
- (audit intent) `fm audit run (findings deferred to T-10263)` → ok [tree a7004d6b78a1] (2026-12-03T03:49:56Z)
- (audit adversary) `fm audit run (findings deferred to T-10263)` → ok [tree a7004d6b78a1] (2026-12-03T03:49:57Z)
- (audit edge) `fm audit run (findings deferred to T-10263)` → ok [tree a7004d6b78a1] (2026-12-03T03:49:57Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/agent-aeb73fd3acf6a6bb1 && nice -n 15 python3 plugin/tests/run.py test_close_gates -k self_docs 2>&1 | tail -8` → exit 0 · Ran 6 tests in 4.5s (6 jobs, 16 at a time; slowest: MergedTrunkLaneGates.test_the_accept_close_refusals_pass_the_lane_path_as_the_self_docs_tree 2s, MergedTrunkLaneGates.test_self_docs_gate_ignores_a_dirty_main_master_naming_a_fake_command 2s, MergedTrunkLaneGates.test_the_self_docs_gate_ignores_the_cli_change_trunk_made 2s; cpu 4.3 s) / OK [ran] [tree a51faba26005] [world c30dcdb9a4] (2026-12-03T13:07:48Z)
- (audit intent) `builder self-review at tip 0fbc638c4d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_close_gates -k self_docs OK (6 tests); test_close_one_view.Guard OK (7); MergedTrunkLaneGates OK (22); adversary: read doctor._printable and tree=p.root, no hole [tree a51faba26005] (2026-12-03T13:19:39Z)
- (audit adversary) `builder self-review at tip 0fbc638c4d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → diff is cli.py one-arg change, doctor._printable control-char escape; no guard code touched; no secfindings for T-10070 [tree a51faba26005] (2026-12-03T13:19:40Z)
- (audit edge) `builder self-review at tip 0fbc638c4d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → self_docs tests with dirty main MASTER and lane tree pass; Guard class passes after trunk merge [tree a51faba26005] (2026-12-03T13:19:40Z)
- (audit intent) `builder self-review at tip 1b88f96095; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_close_gates -k self_docs OK (6); test_close_one_view test_close_gates OK (134); test_docs test_left_out test_fast_equiv OK (163); intent: self-docs gate takes the judged tree (cli.py close passes tree=p.root) [tree b6d2949dbdfd] (2026-12-03T20:45:13Z)
- (audit adversary) `builder self-review at tip 1b88f96095; lead check: trunk merged, criteria and repo-shape re-run in the lane` → diff is cli.py one-arg change plus doctor._printable control-char escape of echoed names; no guard/ward/confine code touched; no secfindings section for T-10070 [tree b6d2949dbdfd] (2026-12-03T20:45:13Z)
- (audit edge) `builder self-review at tip 1b88f96095; lead check: trunk merged, criteria and repo-shape re-run in the lane` → dirty main MASTER with lane tree and control-char names covered by self_docs tests; Guard class passes after trunk merge [tree b6d2949dbdfd] (2026-12-03T20:45:14Z)
## Log
- 2026-12-02T15:34:30Z created
- 2026-12-02T16:15:12Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_close_gates.py']
- 2026-12-02T16:19:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10070.builder.md
- 2026-12-02T16:23:42Z focused
- 2026-12-02T16:23:42Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-12-02T16:24:19Z focused
- 2026-12-02T19:25:35Z merged worktree-agent-aeb73fd3acf6a6bb1 in merge train
- 2026-12-02T19:25:45Z land: close refused: T-10070 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10070, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ d39dc45bf43d 81482393e5 b558083cb74c
- 2026-12-02T21:06:34Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-02T22:06:07Z land: close refused: T-10070 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10070, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ d05d668d72f2 86895aa33a 9e8ea7ebf0d7
- 2026-12-02T23:04:59Z left out of a merge train: its merge turns the repo-shape classes red (test_close_one_view.Guard)
- 2026-12-02T23:05:01Z land: parked: its merge turns the repo-shape classes red (test_close_one_view.Guard)
- 2026-12-03T00:22:46Z decided: allow task show --diff in the close guard (ALLOWED reason: working-tree stat, no task base) rather than move it; close passes tree=p.root. Committed 0fbc638c4d; close refused in-lane (builder task): main thread closes
- 2026-12-03T00:29:57Z lane pilot: changes needed: intent, adversary, edge after 2 fix rounds (sampo: refused: T-10070 not accepted, nothing recorded: the close would refuse this lane: no CHANGELOG line in its Close fields. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens) and the lines it names); marked c
- 2026-12-03T01:35:37Z lane pilot: sampo: refused: T-10070 not accepted, nothing recorded: the close would refuse this lane: no CHANGELOG line in its Close fields. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens) and the lines it names
- 2026-12-03T03:50:04Z lane pilot: sampo: refused: T-10070 not accepted, nothing recorded: the close would refuse this lane: no CHANGELOG line in its Close fields. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens) and the lines it names
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, done, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py… — lesson: A state …
- T-4349 [FEATURE M, blocked, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- decision 2026-11-27: [check: python3 plugin/tests/run.py test_lane_land test_fast_equiv test_lane_train] T-4013: the lane's red_after_merge was a stale gate park; closed…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Close fields
CHANGELOG: The close and accept self-docs gate now judges the docs of the tree being closed or accepted (the lane's own folder, or the project root for a close) instead of the running checkout, so an uncommitted line in the main checkout's MASTER.md no longer refuses every lane's close, and names a lane supplies are escaped in its refusals (T-10070)
TITLE: Self-docs gate reads the tree it judges (T-10070)
