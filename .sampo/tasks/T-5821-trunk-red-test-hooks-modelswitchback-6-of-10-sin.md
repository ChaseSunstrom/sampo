---
id: T-5821
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T11:23:48Z
updated: 2026-11-22T20:30:23Z
asked: derived
builder_model: sonnet
base: 1ce75892a9b9d77405c96702792a1b08b0813156
base_tree: 61dcd1fdca7758ec0f790ac7efbca80060bb5351
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T11:24:32Z
plan0_scope: []
builder_returned: 2026-11-22T11:29:25Z
pilot_for: 2026-11-22T11:29:25Z
reviewed_tip: 3a163503160571281d7f16bc6d390f483c8d2196
accepted_at: 1795347008.2
lane_stop: merged 2026-11-22T12:46:14Z
ptier: small
ptier_why: claimed S
verified: strong
---
# Trunk red: test_hooks.ModelSwitchBack (6 of 10) since T-5794: modelup now types only…
## Raw request
> Trunk red: test_hooks.ModelSwitchBack (6 of 10) since T-5794: modelup now types only after tmuxpane.ready, which needs a Claude Code idle screen, and the test's fake tmux returns none. Keep T-5794's ready gate; give the fake tmux an idle Claude Code screen (capture-pane output) so the switch-back types /model best again, and add one test that a not-ready pane gets no keys
## Interpretation
Reading 1: the tests are stale: T-5794 made modelup type only into a pane tmuxpane.ready calls an idle Claude Code, and the fake tmux in ModelSwitchBack returns no such screen; give the fake an idle Claude Code capture so the existing assertions hold, and add a not-ready case. Reading 2: T-5794 broke the switch-back in production. Chosen: Reading 1, because typing into a pane that is not an idle Claude Code is exactly what T-5794 stopped, and the real switch-back runs only at an idle prompt.
## Assumptions (confidence)
## Acceptance criteria
- [x] ModelSwitchBack is green with T-5794's ready gate kept, and a not-ready pane gets no keys — verify with `python3 plugin/tests/run.py test_hooks -k ModelSwitchBack`
## Non-goals
## Approach (options → choice → why)
1) the fake tmux's capture-pane prints an idle Claude Code screen (the shape tmuxpane.claude_here and state(strict=True) read) and its process query names claude. Outcome: tests exercise the real gate. Fails if the fake drifts from the real screen (reuse the fixture other tmuxpane tests use). 2) patch tmuxpane.ready to True in the tests. Outcome: quick green. Fails: the gate goes untested in this path. 3) loosen modelup's gate. Outcome: green. Fails: reopens T-5794's bug. Choice 1 (85%): tests the real path with the gate kept.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Reproduce the 6 failures and find the screen shape tmuxpane.ready needs (reuse an existing fixture if any)
2. [x] Give ModelSwitchBack's fake tmux that idle screen; add a test that a busy or non-Claude pane gets no keys
3. [x] Run test_hooks -k ModelSwitchBack, test_tmuxpane and test_left_out
## Resume here
## Docs impact
none: test-only change; no user-facing behaviour or docs moved.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k ModelSwitchBack` → ✗ exit 1 · Ran 10 tests in 5.2s (1 jobs, 16 at a time; slowest: ModelSwitchBack 1s; cpu 4.0 s) / FAILED (1 classes: test_hooks.ModelSwitchBack) [ran] [tree 3660f7f0d5fd] [world c30dcdb9a4] (2026-11-22T11:25:17Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k ModelSwitchBack` → ✗ exit 1 · run.py: no test matches test_hooks with -k ModelSwitchBack [ran] [tree e3a53a2ddd17] [world c30dcdb9a4] (2026-11-22T11:26:16Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ModelSwitchBack` → ✗ exit 1 · run.py: no test matches test_hooks with -k ModelSwitchBack [ran] [tree e3a53a2ddd17] [world c30dcdb9a4] (2026-11-22T11:26:20Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k ModelSwitchBack` → exit 0 · Ran 11 tests in 3.9s (1 jobs, 16 at a time; slowest: ModelSwitchBack 2s; cpu 2.2 s) / OK [ran] [tree e8b3bdfdcfff] [world c30dcdb9a4] (2026-11-22T11:26:34Z)
- (step 3) `python3 plugin/tests/run.py test_modelup` → exit 0 · Ran 6 tests in 10.6s (1 jobs, 16 at a time; slowest: SwitchBack 0s; cpu 7.8 s) / OK [ran] [tree e8b3bdfdcfff] [world c30dcdb9a4] (2026-11-22T11:26:56Z)
- (step 3) `python3 plugin/tests/run.py test_bus -k WakeStrict` → exit 0 · Ran 7 tests in 1.3s (1 jobs, 16 at a time; slowest: WakeStrict 1s; cpu 1.1 s) / OK [ran] [tree e8b3bdfdcfff] [world c30dcdb9a4] (2026-11-22T11:26:59Z)
- (step 3) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 4 tests in 4.7s (1 jobs, 16 at a time; slowest: LeftOut 0s; cpu 4.4 s) / OK [ran] [tree e8b3bdfdcfff] [world c30dcdb9a4] (2026-11-22T11:27:07Z)
- (step 3) `python3 plugin/tests/run.py test_keeper` → exit 0 · Ran 33 tests in 13.8s (8 jobs, 16 at a time; slowest: KeeperSafety 3s, KeeperCompact 3s, KeeperPhase.test_phase_drives_code_tick_and_a_priced_profile_has_no_row 3s; cpu 20.2 s) / OK [ran] [tree e8b3bdfdcfff] [world c30dcdb9a4] (2026-11-22T11:27:22Z)
- `python3 plugin/tests/run.py test_hooks -k ModelSwitchBack` → exit 0 · Ran 11 tests in 4.7s (1 jobs, 16 at a time; slowest: ModelSwitchBack 1s; cpu 4.4 s) / OK (start tree + this task's tests) [ran] [tree e8b3bdfdcfff] [world c30dcdb9a4] (2026-11-22T11:27:32Z)
- `python3 plugin/tests/run.py test_hooks -k ModelSwitchBack` → exit 0 · Ran 11 tests in 1.7s (1 jobs, 16 at a time; slowest: ModelSwitchBack 1s; cpu 1.5 s) / OK [ran] [tree e8b3bdfdcfff] [world c30dcdb9a4] (2026-11-22T11:27:32Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ModelSwitchBack` → ✗ exit 1 · Ran 11 tests in 1.8s (1 jobs, 16 at a time; slowest: ModelSwitchBack 1s; cpu 1.5 s) / FAILED (1 classes: test_hooks.ModelSwitchBack) [ran] [tree 65f648d4a6df] [world c30dcdb9a4] (2026-11-22T11:27:49Z)
- (audit intent) `read the test diff; ModelSwitchBack 6 of 10 red to 11 green` → pass: the fake tmux answers the process query and snapshot pid T-5794's gate reads; gate kept [tree e8b3bdfdcfff] (2026-11-22T11:30:06Z)
- (audit adversary) `checked the gate is really exercised` → pass: builder's mutation check (removing tmuxpane.ready from modelup._send) turns the half-typed and not-ready tests red [tree e8b3bdfdcfff] (2026-11-22T11:30:06Z)
- (audit edge) `checked a shell, a foreign and a busy pane` → pass: new test: none of them gets keys [tree e8b3bdfdcfff] (2026-11-22T11:30:06Z)
- (audit operator) `ran test_modelup, test_bus WakeStrict, test_keeper, test_left_out, test_docs` → pass: green; test-only fix so prove cannot go red first (T-5814 covers that route) [tree e8b3bdfdcfff] (2026-11-22T11:30:07Z)
- (audit maintainer) `read setUp and live_child` → pass: live_child duplicated with test_keeper because of a circular import, noted as a follow-up [tree e8b3bdfdcfff] (2026-11-22T11:30:07Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ModelSwitchBack` → exit 0 · Ran 11 tests in 3.4s (1 jobs, 16 at a time; slowest: ModelSwitchBack 2s; cpu 2.2 s) / OK [ran] [tree 126b103cc2cc] [world c30dcdb9a4] (2026-11-22T19:24:21Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3a1635031)` → as recorded before the merge, after lane tip 3a1635031 [tree 126b103cc2cc] (2026-11-22T19:24:21Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3a1635031)` → as recorded before the merge, after lane tip 3a1635031 [tree 126b103cc2cc] (2026-11-22T19:24:21Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3a1635031)` → as recorded before the merge, after lane tip 3a1635031 [tree 126b103cc2cc] (2026-11-22T19:24:21Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3a1635031)` → as recorded before the merge, after lane tip 3a1635031 [tree 126b103cc2cc] (2026-11-22T19:24:21Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3a1635031)` → as recorded before the merge, after lane tip 3a1635031 [tree 126b103cc2cc] (2026-11-22T19:24:21Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3a1635031)` → as recorded before the merge, after lane tip 3a1635031 [tree 126b103cc2cc] (2026-11-22T19:24:21Z)
## Log
- 2026-11-22T11:23:48Z created
- 2026-11-22T11:24:16Z set priority=urgent
- 2026-11-22T11:24:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5821.builder.md
- 2026-11-22T11:24:32Z focused
- 2026-11-22T11:24:32Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T11:29:25Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T12:46:14Z merged worktree-agent-afdb1934c8b796f08 in merge train
- 2026-11-22T19:24:25Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:24:32Z done
- 2026-11-22T19:24:32Z land: close commit pending
- 2026-11-22T20:30:22Z committed f8e79957d (1 file)
- 2026-11-22T20:30:23Z land: close committed
- 2026-11-22T20:30:23Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-afdb1934c8b796f08
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4747-recheck: Verdict: changes needed.** The stamp is the right design, but its time windows and its spend-on-refusal rule let typed text through. Two hooks.j…
- research T-4747-review: Verdict: changes needed.** The tests I read cover all three acceptance criteria. I could not run them, so the claims below come from reading the …
- T-3742 [FEATURE M, done, 5 steps] Models stay newest and best, by default (sampo setting models.newest, on): Claude Code,… — lesson: A help position is a unique key: pic…
- decision 2026-10-23: A broken code.toml: fm code config falls back to defaults and names the line; runs keep refusing it
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The ModelSwitchBack tests answer as an idle Claude Code pane again, so the switch-back is tested through the T-5794 ready gate, with a case that a shell, a foreign or a busy pane gets no keys (T-5821).
TITLE: ModelSwitchBack fake pane answers as an idle Claude Code (T-5821)
LESSON: A fake tmux for a gated send must answer every query the gate makes (the pane's process and its screen), not only the screen it reads first.
NUMBERS: ModelSwitchBack failing tests: 6 of 10 -> 0 of 11 (python3 plugin/tests/run.py test_hooks -k ModelSwitchBack)
DOCS: none: test-only change; no user-facing behaviour or docs moved.
## Measurements
ModelSwitchBack failing tests: 6 of 10 -> 0 of 11 (python3 plugin/tests/run.py test_hooks -k ModelSwitchBack)
## Lessons
- A fake tmux for a gated send must answer every query the gate makes (the pane's process and its screen), not only the screen it reads first.
## Plan gaps
- failed first: step 1 Reproduce the 6 failures and find the screen shape tmuxpane.ready needs (reuse an existing fixture …
- failed first: step 2 Give ModelSwitchBack's fake tmux that idle screen; add a test that a busy or non-Claude pane gets n…
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/modelup.py
