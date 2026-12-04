---
id: T-6086
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T02:13:11Z
updated: 2026-11-23T02:55:57Z
asked: derived
builder_model: sonnet
base: dd89655a24503c712b0ae76b061cfbcafa83984f
base_tree: 038fe365b20869f5bb06ad5b39fa5d285070b9dd
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T02:13:32Z
plan0_scope: []
builder_returned: 2026-11-23T02:17:07Z
pilot_for: 2026-11-23T02:17:07Z
review_tree: 542ccaf30e20
reviewed_tip: f34f91e52bcfe6da162e0e8277a19493eb089c7b
ptier: trivial
ptier_why: tests only
accepted_tip: f34f91e52bcfe6da162e0e8277a19493eb089c7b
accepted_at: 1795400352.4
pilot_done_for: 2026-11-23T02:17:07Z
pilot_done_tip: f34f91e52bcfe6da162e0e8277a19493eb089c7b
pilot_outcome: accepted
lane_stop: merged 2026-11-23T02:44:34Z
verified: strong
---
# Trunk red: test_kalevala.KalevalaStep asserts session_argv's argv while the claude_bench gate (models.open_here, T-5584) is off, so argv is None
## Raw request
> Trunk red: test_kalevala.KalevalaStep asserts session_argv's argv while the claude_bench gate (models.open_here, T-5584) is off, so argv is None
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_kalevala KalevalaStep passes on a machine with claude_bench off and on — verify with `python3 plugin/tests/run.py test_kalevala -k KalevalaStep`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test_a_session_prompt_does_one_step_and_its_cost_is_kalevalas: patch kalevala.models.open_here to True for the argv assertion and assert session_argv returns None with it False; sweep test_kalevala and sibling tests for other session_argv/claude -p argv assertions that depend on the host's claude_bench switch; confirm test_art_card_pair.Check on trunk and fix it in the same lane if red
## Resume here
## Docs impact
none: test only
## Verification evidence
- (audit intent) `lead read the builder report and cause` → KalevalaStep opens the claude_bench gate in setUp; gate-off case asserts None; test_kalevala 165 OK [tree 542ccaf30e20] (2026-11-23T02:17:23Z)
- (audit maintainer) `tests only, one class setUp patch with addCleanup` → ok [tree 542ccaf30e20] (2026-11-23T02:17:23Z)
- (audit edge) `art_card_pair.Check on trunk` → green, 19 OK [tree 542ccaf30e20] (2026-11-23T02:17:23Z)
- `python3 plugin/tests/run.py test_kalevala -k KalevalaStep` → exit 0 · Ran 42 tests in 26.4s (1 jobs, 16 at a time; slowest: KalevalaStep 21s; cpu 11.3 s) / OK (start tree + this task's tests) [ran] [tree 542ccaf30e20] [world c30dcdb9a4] (2026-11-23T02:18:18Z)
- `python3 plugin/tests/run.py test_kalevala -k KalevalaStep` → exit 0 · Ran 42 tests in 21.4s (1 jobs, 16 at a time; slowest: KalevalaStep 20s; cpu 6.8 s) / OK [ran] [tree 542ccaf30e20] [world c30dcdb9a4] (2026-11-23T02:18:18Z)
- (audit self) `fm audit run (claude -p reviewer)` → ok [tree 542ccaf30e20] (2026-11-23T02:19:11Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala -k KalevalaStep` → exit 0 · Ran 42 tests in 22.8s (1 jobs, 16 at a time; slowest: KalevalaStep 21s; cpu 7.1 s) / OK [ran] [tree f26e4da91190] [world c30dcdb9a4] (2026-11-23T02:46:38Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala -k KalevalaStep` → exit 0 · Ran 42 tests in 22.8s (1 jobs, 16 at a time; slowest: KalevalaStep 21s; cpu 7.1 s) / OK [ran] [tree f26e4da91190] [world c30dcdb9a4] (2026-11-23T02:46:38Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f34f91e52)` → as recorded before the merge, after lane tip f34f91e52 [tree f26e4da91190] (2026-11-23T02:46:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f34f91e52)` → as recorded before the merge, after lane tip f34f91e52 [tree f26e4da91190] (2026-11-23T02:46:38Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f34f91e52)` → as recorded before the merge, after lane tip f34f91e52 [tree f26e4da91190] (2026-11-23T02:46:38Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f34f91e52)` → as recorded before the merge, after lane tip f34f91e52 [tree f26e4da91190] (2026-11-23T02:46:38Z)
## Log
- 2026-11-23T02:13:11Z created
- 2026-11-23T02:13:14Z set priority=urgent
- 2026-11-23T02:13:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6086.builder.md
- 2026-11-23T02:13:32Z focused
- 2026-11-23T02:13:32Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T02:17:08Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T02:44:34Z merged worktree-agent-a9b661e8553c593e8 in merge train
- 2026-11-23T02:46:40Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T02:46:45Z done
- 2026-11-23T02:46:45Z land: close commit pending
- 2026-11-23T02:55:55Z committed 82b1a5595 (1 file)
- 2026-11-23T02:55:57Z land: close committed
- 2026-11-23T02:55:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9b661e8553c593e8
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5872 [FIX S, done, 1 steps] test_roles.SeedReview red on trunk: test_seeded_bugs_score_a_reviewer_by_whether_it_names_them fails because claude_bench is off for this p…
- T-5821 [FIX S, done, 3 steps] Trunk red: test_hooks.ModelSwitchBack (6 of 10) since T-5794: modelup now types only… — lesson: A fake tmux for a gated send must answer ev…
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
## Close fields
CHANGELOG: test_kalevala.KalevalaStep no longer depends on the host's claude_bench switch, and a gate-off case asserts session_argv is None (T-6086).
TITLE: KalevalaStep sets its own claude_bench gate (T-6086)
LESSON: a test of a gated verb opens the gate in its own setUp, for the whole class, not in one assertion.
NUMBERS: none: test fix
DOCS: none: test only
WHY-NOT-CAUGHT: none: the gate landed (T-5584) on a machine where it was on
LENSES: cost: one extra patch per test x 1 class x ~100 agents, negligible; error: gate patched in-process only, a failing test fails closed; races: none, the patch is per test and removed by addCleanup; test: test_a_session_argv_is_none_while_the_claude_bench_gate_is_off, plus the six KalevalaStep tests that fail on a gate-off host without the setUp patch; input: none, no paths or hosts, and no Popen pid reaches os.kill.
## Regression test
none: a test-only fix; the red was the old test on trunk (FOREMAN_NO_TEST_CACHE=1 run.py test_kalevala -k KalevalaStep: AttributeError at line 576 with claude_bench off); the fixed class passes on the start tree and now (prove: 42 OK both)
## Measurements
none: test fix
## Why not caught
none: the gate landed (T-5584) on a machine where it was on
## Lessons
- a test of a gated verb opens the gate in its own setUp, for the whole class, not in one assertion.
## Files touched
- plugin/tests/test_kalevala.py
