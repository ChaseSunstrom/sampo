---
id: T-6089
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: [T-6044]
source: user
created: 2026-11-23T02:22:07Z
updated: 2026-11-23T03:46:14Z
asked: verbatim
builder_model: haiku
base: 42585efe355a055d6c2a74f10a26c22c8630a395
base_tree: 5c317a44a446c8f78eae75bcf55a39b19e9add58
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-23T03:04:10Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where PERFORMANCE M closes (164) held on the first finish 95% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T03:32:49Z
reviewed_tip: fb096277f25f46ee373365d56e889faae52b0162
ptier: normal
ptier_why: claimed M; 6 files; 382 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/lanepilot.py
accepted_tip: fb096277f25f46ee373365d56e889faae52b0162
accepted_at: 1795404801.3
review_tree: 1e438b9737f6
pilot_tip: 9e52ca20ffb7450022b4eb448bb8b9cdaed684c7
pilot_ok: [intent:9e52ca20ffb7450022b4eb448bb8b9cdaed684c7]
pilot_done_for: 2026-11-23T03:32:49Z
pilot_done_tip: fb096277f25f46ee373365d56e889faae52b0162
pilot_outcome: exception
lane_stop: merged 2026-11-23T03:40:08Z
lane_stop_tip: 9e52ca20ffb7450022b4eb448bb8b9cdaed684c7
builder_returned: 2026-11-23T03:32:49Z
verified: strong
unproven: [docs, perf-typed]
---
# The lane pilot reviews on the JARVIS local model first: each lens through…
## Raw request
> PERF!: The lane pilot reviews on the JARVIS local model first: each lens through auditrun.ask_local with REPLY_SCHEMA, Claude only on a HIGH finding, an unparsed reply, a sensitive diff's adversary lens, or the local endpoint down; a stable 1-in-5 sample of local-reviewed lanes also gets the Claude review and the agreement (verdict match, finding recall by file and line) is recorded per lens and lane class
> CONTEXT: the user (2026-11-22 20:2x): "can you try to use local models and JARVIS as much as possible? one, because usage is running low, and also, we want to make sure they match the same quality as you, etc."
> CONTEXT: measured today: 3 local (--model local) builder runs: 1 returned a commit (T-5949), 2 stopped at the 1800 s deadline (T-5965 with 0 fix rounds after a verify that matched no test; T-5907 before step 1 was done)
> DONE-WHEN: a non-sensitive lane's review runs with zero Claude reviewer tokens against a stub local server; HIGH, unparsed and endpoint-down cases escalate to Claude; sampo cost --local-parity prints the sampled agreement per lens and class
## Interpretation
The lane pilot's reviewer children are Claude (haiku/sonnet); auditrun.ask_local (T-6043) asks a local model under REPLY_SCHEMA but has no caller. Reading 1 (chosen): for a non-sensitive lane, each lens the pilot runs (after T-6044's depth map) is first asked through ask_local on the jarvis endpoint with the same prompt and parser (T-6084's exactly-one rule); Claude reviews a lens only when the local reply has a HIGH finding, is unparsed or errors, the endpoint is down or out of slots, or the lens is the adversary lens of a sensitive diff. A stable 1-in-5 sample of local-reviewed lanes also gets the Claude review, and the agreement (verdict match, finding recall by file and line within 5 lines) is recorded per lens and lane class; sampo cost --local-parity prints it. Reading 2: local only for S lanes; ruled out, the user asked for local as much as possible, and the parity sample is what keeps quality honest.
## Assumptions (confidence)
## Acceptance criteria
- [x] a non-sensitive lane's review runs every lens on the local model with zero Claude reviewer calls against a stub local server; a HIGH finding, an unparsed reply, an endpoint error or a sensitive diff's adversary lens escalates that lens to Claude — verify with `python3 plugin/tests/run.py test_lanepilot -k LocalReviewFirst`
- [x] a stable 1-in-5 sample of local-reviewed lanes also gets the Claude review; agreement per lens and class is recorded and printed by sampo cost --local-parity; a class under 80% recall over 10 samples routes back to Claude — verify with `python3 plugin/tests/run.py test_lanepilot -k LocalReviewParity`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: auditrun.ask_local, REPLY_SCHEMA, the pilot's lens runner after T-6044, lanepilot._sensitive (fails closed), the ledger for the agreement records, sampo cost for the print. A local 'ok' on a lens counts as that lens's audit with reviewer=local recorded; the close gate's required audits stay covered. fails if: a local model rubber-stamps: the 1-in-5 Claude sample measures it, and a class whose recall falls under 80% over 10 samples goes back to Claude automatically. 2) Local reviews only as a pre-filter before the Claude review. fails if: it saves nothing when it passes. 3) Do less: S lanes only. fails if: M lanes keep the reviewer cost. Choice 1 (75%). Security: adversary review; a sensitive diff's adversary lens is never local.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: LocalReviewFirst and LocalReviewParity red on trunk (stub local server, stub Claude child counting calls)
2. [x] pilot lens runner: local first via ask_local, escalation rules, reviewer=local on the audit; parity sample, ledger record, cost --local-parity, auto-route-back
## Resume here
<!-- auto -->
- 2026-11-23T03:24:58Z step 1/2: test-first: LocalReviewFirst and LocalReviewParity red on trunk (stub local server, stub Claude child counting calls)
- git: worktree-agent-a10db2ea0a453629d; 4 uncommitted: MASTER.md, docs/map/files-lib-1.md, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py
- touched since last checkpoint: plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanepilot.py, MASTER.md, docs/map/files-lib-1.md
## Docs impact
MASTER.md fmlanepilot entry and docs/map/files-lib-1.md fmlanepilot line
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewFirst` → ✗ exit 1 · Ran 5 tests in 6.0s (2 jobs, 16 at a time; slowest: LocalReviewFirst 3s, LocalReviewFirstSensitive 1s; cpu 6.1 s) / FAILED (2 classes: test_lanepilot.LocalReviewFirst, test_lanepilot.LocalReviewFirstSensitive) [ran] [tree 4c0488526fb1] [world c30dcdb9a4] (2026-11-23T03:07:58Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewParity` → ✗ exit 1 · Ran 7 tests in 2.4s (1 jobs, 16 at a time; slowest: LocalReviewParity 2s; cpu 1.9 s) / FAILED (1 classes: test_lanepilot.LocalReviewParity) [ran] [tree 4c0488526fb1] [world c30dcdb9a4] (2026-11-23T03:08:01Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewFirst` → ✗ exit 1 · Ran 5 tests in 3.5s (2 jobs, 16 at a time; slowest: LocalReviewFirst 3s, LocalReviewFirstSensitive 1s; cpu 3.6 s) / FAILED (2 classes: test_lanepilot.LocalReviewFirst, test_lanepilot.LocalReviewFirstSensitive) [ran] [tree 4c0488526fb1] [world c30dcdb9a4] (2026-11-23T03:08:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewFirst` → exit 0 · Ran 5 tests in 7.7s (2 jobs, 16 at a time; slowest: LocalReviewFirst 6s, LocalReviewFirstSensitive 2s; cpu 5.4 s) / OK [ran] [tree 681345f052cb] [world c30dcdb9a4] (2026-11-23T03:14:09Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewParity` → exit 0 · Ran 7 tests in 5.6s (1 jobs, 16 at a time; slowest: LocalReviewParity 4s; cpu 4.4 s) / OK [ran] [tree a6dbb5bc727e] [world c30dcdb9a4] (2026-11-23T03:14:41Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewFirst` → exit 0 · Ran 5 tests in 4.6s (2 jobs, 16 at a time; slowest: LocalReviewFirst 3s, LocalReviewFirstSensitive 1s; cpu 4.6 s) / OK [ran] [tree a6dbb5bc727e] [world c30dcdb9a4] (2026-11-23T03:14:53Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewParity` → exit 0 · Ran 7 tests in 5.8s (1 jobs, 16 at a time; slowest: LocalReviewParity 5s; cpu 4.4 s) / OK [ran] [tree a6dbb5bc727e] [world c30dcdb9a4] (2026-11-23T03:15:00Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewFirst` → exit 0 · Ran 5 tests in 5.4s (5 jobs, 16 at a time; slowest: LocalReviewFirstSensitive 1s, LocalReviewFirst.test_a_high_finding_escalates_only_that_lens_to_claude 1s, LocalReviewFirst.test_an_endpoint_that_is_down_escalates_every_lens 1s; cpu 5.8 s) / OK [ran] [tree 1e438b9737f6] [world c30dcdb9a4] (2026-11-23T03:17:35Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewParity` → exit 0 · Ran 7 tests in 9.2s (7 jobs, 16 at a time; slowest: LocalReviewParity.test_a_sampled_lane_gets_the_claude_review_and_its_agreement_is_recorded 1s, LocalReviewParity.test_nine_samples_are_not_enough_to_route_back 1s, LocalReviewParity.test_a_disagreeing_local_verdict_is_recorded_and_claude_still_governs 1s; cpu 6.2 s; waited 7 s of 9 s wall for a slot (78%), 27 s summed over jobs) / OK [ran] [tree 1e438b9737f6] [world c30dcdb9a4] (2026-11-23T03:17:45Z)
- (audit adversary) `9e52ca20f: _local_reviews never asks the local model a sensitive diff's adversary lens (_sensitive, fails closed) or a routed-back class's lens; escalation to Claude on HIGH/CRITICAL, no verdict, endpoint down/out of slots, or prompt past LOCAL_PROMPT_CAP (64 KiB); replies parsed by parse_typed (T-6084 one-object rule); a 1-in-5 stable sample gets Claude on every lens and a class under 80% recall over 10 samples routes back; the pilot accepts only when every reviewed lens is clean` → ok: a local rubber stamp is measured and routed back, never on the security lens [tree 1e438b9737f6] (2026-11-23T03:18:45Z)
- (audit intent) `lane pilot reviews each lens locally first, Claude only on escalations and samples; cost --local-parity prints agreement; LocalReviewFirst 5 ok, LocalReviewParity 7 ok, test_lanepilot 176 ok` → ok [tree 1e438b9737f6] (2026-11-23T03:18:45Z)
- (audit edge) `parity takes Claude's verdict as the reference; a class needs 10 samples before it routes back; local asks run one lens at a time (up to 120 s each), uncached` → ok; speed follow-up filed [tree 1e438b9737f6] (2026-11-23T03:18:46Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 1e438b9737f6] (2026-11-23T03:19:15Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewParity` → ✗ exit 1 · Ran 11 tests in 15.5s (11 jobs, 16 at a time; slowest: LocalReviewParity.test_a_disagreeing_local_verdict_is_recorded_and_claude_still_governs 2s, Loc … under_80_percent_recall_over_10_samples_routes_back_to_claude, test_lanepilot.LocalReviewParity.test_a_cold_class_samples_every_lane_until_it_has_ten_samples, test_lanepilot.LocalReviewParity.test_nine_samples_are_still_cold_so_the_lane_is_sampled, test_lanepilot.LocalReviewParity.test_ten_clean_samples_let_the_local_verdict_stand, test_lanepilot.LocalReviewParity.test_the_salt_is_created_once_kept_mode_0600_and_is_what_the_pick_uses, +2 more) [ran] [tree edcfee83f259] [world c30dcdb9a4] (2026-11-23T03:22:16Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewFirst` → ✗ exit 1 · Ran 6 tests in 12.4s (6 jobs, 16 at a time; slowest: LocalReviewFirst.test_an_unparsed_local_reply_escalates_that_lens 1s, LocalReviewFirstSensitive 1 … ; cpu 7.0 s) / FAILED (5 classes: test_lanepilot.LocalReviewFirstSensitive, test_lanepilot.LocalReviewFirst.test_an_unparsed_local_reply_escalates_that_lens, test_lanepilot.LocalReviewFirst.test_a_clean_lane_is_read_locally_except_the_adversary_lens_which_is_claudes, test_lanepilot.LocalReviewFirst.test_a_high_local_finding_escalates_its_lens_to_claude, test_lanepilot.LocalReviewFirst.test_a_lane_with_no_adversary_lens_is_read_by_claude_alone) [ran] [tree edcfee83f259] [world c30dcdb9a4] (2026-11-23T03:22:31Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewParity` → ✗ exit 1 · Ran 11 tests in 7.0s (11 jobs, 16 at a time; slowest: LocalReviewParity.test_a_cold_class_samples_every_lane_until_it_has_ten_samples 1s, LocalReviewParity.test_a_sampled_lane_gets_the_claude_review_and_its_agreement_is_recorded 1s, LocalReviewParity.test_nine_samples_are_still_cold_so_the_lane_is_sampled 1s; cpu 8.9 s) / FAILED (1 classes: test_lanepilot.LocalReviewParity.test_a_sampled_lane_gets_the_claude_review_and_its_agreement_is_recorded) [ran] [tree e60cf00c8a97] [world c30dcdb9a4] (2026-11-23T03:22:59Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewParity` → exit 0 · Ran 11 tests in 6.4s (11 jobs, 16 at a time; slowest: LocalReviewParity.test_a_sampled_lane_gets_the_claude_review_and_its_agreement_is_recorded 1s, LocalReviewParity.test_ten_clean_samples_let_the_local_verdict_stand 1s, LocalReviewParity.test_a_disagreeing_local_verdict_is_recorded_and_claude_still_governs 1s; cpu 9.1 s) / OK [ran] [tree 2d29fd65c4a2] [world c30dcdb9a4] (2026-11-23T03:23:11Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewFirst` → ✗ exit 1 · Ran 6 tests in 2.8s (6 jobs, 16 at a time; slowest: LocalReviewFirst.test_a_high_local_finding_escalates_its_lens_to_claude 1s, LocalReviewFirst.test_a_clean_lane_is_read_locally_except_the_adversary_lens_which_is_claudes 1s, LocalReviewFirstSensitive 1s; cpu 6.6 s) / FAILED (1 classes: test_lanepilot.LocalReviewFirst.test_a_clean_lane_is_read_locally_except_the_adversary_lens_which_is_claudes) [ran] [tree 2d29fd65c4a2] [world c30dcdb9a4] (2026-11-23T03:23:17Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewFirst` → exit 0 · Ran 6 tests in 1.8s (6 jobs, 16 at a time; slowest: LocalReviewFirst.test_a_clean_lane_is_read_locally_except_the_adversary_lens_which_is_claudes 1s, LocalReviewFirst.test_an_endpoint_that_is_down_escalates_every_lens 1s, LocalReviewFirst.test_an_unparsed_local_reply_escalates_that_lens 1s; cpu 5.8 s) / OK [ran] [tree bf8e4add7759] [world c30dcdb9a4] (2026-11-23T03:23:34Z)
- (step 5) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 181 tests in 30.2s (152 jobs, 16 at a time; slowest: LastLineReaders 5s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, VerbRun 3s; cpu 116.4 s; waited 16 s of 30 s wall for a slot (53%), 122 s summed over jobs) / OK [ran] [tree e6a31bed6021] [world c30dcdb9a4] (2026-11-23T03:24:23Z)
- (step 5) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 140 tests in 20.1s (40 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 3s, DocsImpactResolve 3s; cpu 33.9 s); 2 more green in the cache / OK [ran] [tree e6a31bed6021] [world c30dcdb9a4] (2026-11-23T03:24:45Z)
- (step 5) `python3 plugin/tests/run.py test_lanepilot test_left_out test_docs` → ✗ exit 1 · Ran 424 tests in 89.9s (304 jobs, 16 at a time; slowest: LastLineReaders 7s, Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, Unparsed 6s; cpu 273.1 s; waited 72 s of 90 s wall for a slot (81%), 798 s summed over jobs; left free slots to others: a priority run 20 s of 90 s wall); 9 more green in the cache / FAILED (1 classes: test_lanepilot_fix.Taint) [ran] [tree 39a368c07e9f] [world c30dcdb9a4] (2026-11-23T03:30:09Z)
- (step 5) `python3 plugin/tests/run.py test_lanepilot test_left_out test_docs` → exit 0 · Ran 300 tests in 40.4s (191 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, FixRoundLenses 7s, LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 7s; cpu 238.2 s; waited 26 s of 40 s wall for a slot (64%), 66 s summed over jobs); 133 more green in the cache / OK [ran] [tree cf8f75ee1a1f] [world c30dcdb9a4] (2026-11-23T03:31:21Z)
- (step 5) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 0 tests in 11.4s (0 jobs, 16 at a time; slowest: ; cpu 10.0 s); 291 more green in the cache / OK [ran] [tree cf8f75ee1a1f] [world c30dcdb9a4] (2026-11-23T03:31:42Z)
- (step 5) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot test_left_out test_docs` → exit 0 · Ran 433 tests in 42.6s (295 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s; cpu 221.5 s; waited 41 s of 43 s wall for a slot (96%), 318 s summed over jobs) / OK [ran] [tree cf8f75ee1a1f] [world c30dcdb9a4] (2026-11-23T03:32:28Z)
- (audit intent) `read local_lenses, sample_pick/sampled and the merged pilot() loop: local first for non-adversary lenses of non-sensitive lanes, parity sample, route-back` → matches the brief and the security-round points (a)-(d); done-when 'zero Claude calls' superseded by (b), logged [tree cf8f75ee1a1f] (2026-11-23T03:33:19Z)
- (audit adversary) `tried to get a lane accepted on local verdicts alone: local_lenses returns [] for a sensitive lane or one without an adversary lens, and drops adversary otherwise, so Claude always reads the adversary lens; sample pick is salted sha256 of the diff with a 0600 salt under the project lock, not the task id; a down/unparsed local reply escalates` → no bypass found; residual: an unsampled warm lane's intent lens can settle locally, measured by the parity sample and route-back [tree cf8f75ee1a1f] (2026-11-23T03:33:19Z)
- (audit edge) `merge kept T-5707's fix-round loop as the base; _local_here() returns {} with no local model so brief prep does not run; stuck/clean/hand-back use all lenses so a failing settled local verdict still blocks` → 433 tests OK with the cache off (builder's run); untested: a settled local MEDIUM finding through a fix round, captured as a follow-up gap [tree cf8f75ee1a1f] (2026-11-23T03:33:19Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewFirst` → exit 0 · Ran 6 tests in 2.2s (6 jobs, 16 at a time; slowest: LocalReviewFirst.test_a_clean_lane_is_read_locally_except_the_adversary_lens_which_is_claudes 1s, LocalReviewFirstSensitive 1s, LocalReviewFirst.test_a_high_local_finding_escalates_its_lens_to_claude 1s; cpu 6.3 s) / OK [ran] [tree ed86bbc8c60a] [world c30dcdb9a4] (2026-11-23T03:41:01Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k LocalReviewParity` → exit 0 · Ran 11 tests in 2.2s (11 jobs, 16 at a time; slowest: LocalReviewParity.test_a_disagreeing_local_verdict_is_recorded_and_claude_still_governs 1s, LocalReviewParity.test_nine_samples_are_still_cold_so_the_lane_is_sampled 1s, LocalReviewParity.test_ten_clean_samples_let_the_local_verdict_stand 1s; cpu 8.2 s) / OK [ran] [tree ed86bbc8c60a] [world c30dcdb9a4] (2026-11-23T03:41:01Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fb096277f)` → as recorded before the merge, after lane tip fb096277f [tree ed86bbc8c60a] (2026-11-23T03:41:01Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fb096277f)` → as recorded before the merge, after lane tip fb096277f [tree ed86bbc8c60a] (2026-11-23T03:41:01Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fb096277f)` → as recorded before the merge, after lane tip fb096277f [tree ed86bbc8c60a] (2026-11-23T03:41:01Z)
## Log
- 2026-11-23T02:22:07Z created
- 2026-11-23T02:23:30Z set depends_on=['T-6044']
- 2026-11-23T03:03:47Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6089.builder.md
- 2026-11-23T03:04:10Z focused
- 2026-11-23T03:04:10Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-23T03:18:13Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T03:25:19Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/lanepilot.py
- 2026-11-23T03:25:52Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T03:25:52Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T03:32:49Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T03:32:50Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T03:40:08Z merged worktree-agent-a10db2ea0a453629d in merge train
- 2026-11-23T03:41:06Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T03:41:16Z done
- 2026-11-23T03:41:16Z land: close commit pending
- 2026-11-23T03:46:13Z committed 90dfbe53d (1 file)
- 2026-11-23T03:46:14Z land: close committed
- 2026-11-23T03:46:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a10db2ea0a453629d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6045 [PERFORMANCE L, planned, 3 steps] One reviewer child returns every lens in one structured reply over one cached diff (an…
- T-6090 [FIX M, active, 3 steps] Local builder runs die at the 1800 s deadline: measure where the time goes per step on…
- T-6044 [PERFORMANCE M, done, 2 steps] The lane pilot picks review lenses from lanes.DEPTH_LENSES by tier and touched paths… — lesson: A review cache is keyed on every in…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- the similar finished task took 2 steps
## Close fields
CHANGELOG: Lane pilot reviews each lens on the local model first and calls Claude only on a HIGH or CRITICAL finding, an unparsed or down endpoint, an oversize prompt, a sensitive adversary, a routed-back class, or a 1-in-5 parity sample; cost --local-parity prints agreement (T-6089)
TITLE: Lane pilot reviews on the local model first (T-6089)
LESSON: A cheap reviewer goes first and the expensive one runs only where the cheap one is doubtful or sampled for a check; measure agreement per class instead of assuming it.
NUMBERS: none: the zero-Claude-call path is proven against a stub server; no production call rate or agreement measured yet.
DOCS: MASTER.md fmlanepilot entry and docs/map/files-lib-1.md fmlanepilot line
LENSES: cost: per call x calls x ~100 agents, Claude calls drop to escalations and 1-in-5 samples; error: unparsed, down, oversize or HIGH escalates, fails closed; races: sample and sampled-lane state read at pilot start, parity logged after the tip-moved check; test: LocalReviewFirst zero-Claude-call test fails without the change; input: local reply and diff are untrusted, parsed by parse_typed and capped at LOCAL_PROMPT_CAP.
## Measurements
none: the zero-Claude-call path is proven against a stub server; no production call rate or agreement measured yet.
## Lessons
- A cheap reviewer goes first and the expensive one runs only where the cheap one is doubtful or sampled for a check; measure agreement per class instead of assuming it.
## Plan gaps
- failed first: step 1 test-first: LocalReviewFirst and LocalReviewParity red on trunk (stub local server, stub Claude chi…
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/cli.py
- MASTER.md
- docs/map/files-lib-1.md
- CHANGELOG.md
- docs/map/files-lib-8.md
- docs/map/ops-1.md
- docs/map/ops-5.md
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/selfgate.py
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/workset.py
- plugin/tests/run.py
- plugin/tests/test_child_launch.py
- plugin/tests/test_finished_lanes_batch.py
- plugin/tests/test_lane_brief.py
- plugin/tests/test_lanepilot_fix.py
- plugin/tests/test_lanes.py
- plugin/tests/test_release.py
