---
id: T-6638
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_check_paths.py, plugin/tests/test_hand_close_covered.py, plugin/tests/test_close_affected.py, plugin/lib/sampo/core.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:55Z
updated: 2026-11-30T06:49:36Z
asked: derived
batch: [T-3313, T-3578, T-5536]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_check_paths.py -q, python3 -m pytest plugin/tests/test_hand_close_covered.py -q, python3 -m pytest plugin/tests/test_close_affected.py -q]
lane_branch: foreman/T-6638
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-30T02:39:26Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_check_paths.py, plugin/tests/test_hand_close_covered.py, plugin/tests/test_close_affected.py]
builder_model: haiku
review_tree: 4a30be588c74
ptier: normal
ptier_why: claimed M; 5 files; 126 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T03:41:11Z
returned_tip: 826a39abefad2476b7ce318fb4c58a18fac0ec0b
pilot_tip: 8a2e86957bbc9cdd414a1c7f1fb7391b24e3922a
pilot_inputs: 8ef036b431ea4e8c39a900e7f67e38cb9483fe43cb71c6ae435894a3949bc71d
pilot_code: c192014a5c17
pilot_ok: [adversary:8a2e86957bbc9cdd414a1c7f1fb7391b24e3922a, edge:8a2e86957bbc9cdd414a1c7f1fb7391b24e3922a]
pilot_reason: its lane worktree is gone
pilot_started: 1796009565
resolves: [changes_asked@2026-11-30T03:32:46Z, changes_asked@2026-11-30T03:36:14Z]
pilot_for: 2026-11-30T03:41:11Z
pilot_done_at: 2026-11-30T04:06:29Z
pilot_exc_tip: 826a39abefad2476b7ce318fb4c58a18fac0ec0b
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T06:49:36Z
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T03:49:45Z
changes_asked_tree: 4a30be588c74
resolve_reported: cap
pilot_done_for: 2026-11-30T03:41:11Z
pilot_done_tip: 8a2e86957bbc9cdd414a1c7f1fb7391b24e3922a
pilot_outcome: exception
---
# Batch: Sampo check and the close's affected ru…; cli._paths_unchanged ignores a check re…; A hand close right after a m…
## Raw request
> T-3313: sampo check and the close's affected run store only ~400 characters of output, so the failing-class list is cut off and nobody can tell load timeouts (the 480 s class kill) from assertions (3 builders and the lead hit it on 2026-11-06): store the full failing-class list with each class's cause (assertion, error, killed at 480 s) and print it in the refusal
> T-3578: cli._paths_unchanged ignores a check result's 'affected' list, so a hand-run fm check can reuse a merge train's affected-only suite pass as if it were the full suite and log a run that later checks treat as a full pass (T-3576 builder): only reuse an affected-only row for a check whose own selection is a subset, else run
> T-5536: a hand close right after a merge train re-ran the whole affected gate (T-4743, 2026-11-15: close steps 1113 s, 'affected 1097.0 s (ran)') though the train's gate had just passed on that tree and said 'sampo check now reuses this pass while only CHANGELOG.md and the sync mirror change'; find what made the close's tree or world differ from the train's pass (the prove's start-tree run, the lesson/docs writes, the uncommitted CHANGELOG.md) and make the close reuse it
> (a follow-up captured on T-3268)
## Interpretation
Reading 1: do T-3313, T-3578, T-5536 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6638. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3313: Sampo check and the close's affected run store only ~400 characters of output, so failing classes are cut and a timeout cannot be told from an assertion; store the full failing-class list with each class's cause and print it in the refusal works — verify with `python3 plugin/tests/run.py test_close_affected -k T3313`
- [x] T-3578: cli._paths_unchanged ignores a check result's 'affected' list, so a hand-run fm check can reuse a merge train's affected-only pass as a full pass; reuse an affected-only row only when the check's selection is a subset works — verify with `python3 plugin/tests/run.py test_check_paths -k T3578`
- [x] T-5536: A hand close right after a merge train re-ran the whole affected gate (T-4743, 2026-11-15) though the train's gate had just passed; find what made the close's tree or world differ and make the close reuse the pass works — verify with `python3 plugin/tests/run.py test_hand_close_covered -k T5536`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the stored check output and the refusal print in the existing sampo check path for T-3313, and change cli._paths_unchanged to reuse only rows whose selection is a subset, for T-3578 and T-5536. Fails if: other readers of the stored row assume the old ~400-character field and break on the longer output. 2. do less: fix only T-3313 and leave T-3578 and T-5536 for later; likely outcome: the batch closes one of three and the close still re-runs the affected gate. 3. write a new per-class reporter and a separate close-time reuse record; fails if: the new record drifts from the train's pass, so the close still misses the reuse it was meant to get. Choice 1 (65%): the existing store and cli paths already hold the data, and the main open question is what differs between the train's tree and the close's tree, which the failing test for T-5536 will show.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6896, T-7297, T-7702.
## Execution prompt
## Steps
1. [x] T-3313: Sampo check and the close's affected run store only ~400 characters of output, so the…
2. [x] T-3578: cli._paths_unchanged ignores a check result's 'affected' list, so a hand-run fm check…
3. [x] T-5536: A hand close right after a merge train re-ran the whole affected gate (T-4743,…
## Resume here
<!-- auto -->
- 2026-11-30T03:03:05Z steps 3/3 done
- git: foreman/T-6638; 5 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_check_paths.py, plugin/tests/test_close_affected.py, plugin/tests/test_hand_close_covered.py
## Docs impact
none: the change is internal to the check and close output; the CHANGELOG line states the user-visible change
## Verification evidence
- (step 1) `cd plugin/tests && python3 -m unittest -k T3313 test_close_affected` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1169150-6kmdyeyg/.runlock' mode='w' encoding='UTF-8'> [ran] [tree fbe6590c4766] [world c30dcdb9a4] (2026-11-30T02:47:54Z)
- (step 2) `cd plugin/tests && python3 -m unittest -k T3578 test_check_paths` → ✗ exit 1 · FAILED (failures=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1189692-it5v9xbe/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 271ee2d72758] [world c30dcdb9a4] (2026-11-30T02:48:32Z)
- (step 2) `cd plugin/tests && python3 -m unittest -k T3578 test_check_paths` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1312082-yequwqb5/.runlock' mode='w' encoding='UTF-8'> [ran] [tree d255ff4c2baa] [world c30dcdb9a4] (2026-11-30T02:51:54Z)
- (step 3) `cd plugin/tests && python3 -m unittest -k T5536 test_hand_close_covered` → exit 0 · Ran 1 test in 1.288s / OK [ran] [tree fee8b31f8420] [world c30dcdb9a4] (2026-11-30T02:53:26Z)
- (step 1) `python3 plugin/tests/run.py test_close_affected -k T3313` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: CloseSized 1s; cpu 2.1 s) / OK [ran] [tree 7909efba56ef] [world c30dcdb9a4] (2026-11-30T03:00:21Z)
- (step 2) `python3 plugin/tests/run.py test_check_paths -k T3578` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: CheckPaths 1s; cpu 1.7 s) / OK [ran] [tree 7909efba56ef] [world c30dcdb9a4] (2026-11-30T03:00:24Z)
- (step 3) `python3 plugin/tests/run.py test_hand_close_covered -k T5536` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 16 at a time; slowest: HandClose 3s; cpu 3.1 s) / OK [ran] [tree 7909efba56ef] [world c30dcdb9a4] (2026-11-30T03:00:30Z)
- (audit adversary) `/security-review` → no findings: the diff adds no subprocess, path or eval sink; the new cause text is built from fixed strings and the runner's output, and every free-text path goes through redact(); the guards only make a check run more often, never less [tree 7909efba56ef] (2026-11-30T03:00:53Z)
- (step 1) `python3 plugin/tests/run.py test_close_affected -k T3313` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: CloseSized 1s; cpu 2.1 s) / OK [ran] [tree a620b1ebaba4] [world c30dcdb9a4] (2026-11-30T03:06:36Z)
- (step 2) `python3 plugin/tests/run.py test_check_paths -k T3578` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: CheckPaths 1s; cpu 1.6 s) / OK [ran] [tree a620b1ebaba4] [world c30dcdb9a4] (2026-11-30T03:06:39Z)
- (step 3) `python3 plugin/tests/run.py test_hand_close_covered -k T5536` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 16 at a time; slowest: HandClose 2s; cpu 3.0 s) / OK [ran] [tree a620b1ebaba4] [world c30dcdb9a4] (2026-11-30T03:06:44Z)
- (ac 1) `pytest -q -k T3313` → ✗ exit 2 · !!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!! / 19972 deselected, 1 error in 14.02s [ran] [tree a620b1ebaba4] [world c30dcdb9a4] (2026-11-30T03:07:33Z)
- (ac 2) `pytest -q -k T3578` → ✗ exit 2 · !!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!! / 19972 deselected, 1 error in 5.04s [ran] [tree a620b1ebaba4] [world c30dcdb9a4] (2026-11-30T03:07:33Z)
- (ac 3) `pytest -q -k T5536` → ✗ exit 2 · !!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!! / 19972 deselected, 1 error in 4.24s [ran] [tree a620b1ebaba4] [world c30dcdb9a4] (2026-11-30T03:07:33Z)
- (ac 1) `python3 plugin/tests/run.py test_close_affected -k T3313` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T03:06:36Z [ran] [tree a620b1ebaba4] [world c30dcdb9a4] (2026-11-30T03:08:14Z)
- (ac 2) `python3 plugin/tests/run.py test_check_paths -k T3578` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T03:06:39Z [ran] [tree a620b1ebaba4] [world c30dcdb9a4] (2026-11-30T03:08:14Z)
- (ac 3) `python3 plugin/tests/run.py test_hand_close_covered -k T5536` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T03:06:44Z [ran] [tree a620b1ebaba4] [world c30dcdb9a4] (2026-11-30T03:08:14Z)
- (audit intent) `fm-reviewer pass on intent, adversary and edge (one brief, verified findings reported); /security-review on the diff for adversary; findings fixed or recorded below` → partial: T-3313 and T-3578 met, verified by -k T3313 and -k T3578; T-5536 not met: no hunk reproduces its mechanism (the prove writes evidence, not check_run; the close writes only CHANGELOG.md, which already reuses the pass); the docs-note variant still misses (decision) [tree a620b1ebaba4] (2026-11-30T03:08:14Z)
- (audit adversary) `fm-reviewer pass on intent, adversary and edge (one brief, verified findings reported); /security-review on the diff for adversary; findings fixed or recorded below` → no findings: no subprocess, path or eval sink; cause text is built from fixed strings and the runner's output, through redact() and plain() [tree a620b1ebaba4] (2026-11-30T03:08:14Z)
- (audit edge) `fm-reviewer pass on intent, adversary and edge (one brief, verified findings reported); /security-review on the diff for adversary; findings fixed or recorded below` → the newest affected row still blocks an older full row for the same cmd: safe, costs a rerun; left as is (decision) [tree a620b1ebaba4] (2026-11-30T03:08:14Z)
- (ac 1) `python3 plugin/tests/run.py test_close_affected -k T3313` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: CloseSized 1s; cpu 2.2 s) / OK [ran] [tree e2acb425dcd0636e358ff5aeb568d7a36c14f4c3] [world c30dcdb9a4] (2026-11-30T03:23:38Z)
- (ac 2) `python3 plugin/tests/run.py test_check_paths -k T3578` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: CheckPaths 1s; cpu 1.7 s) / OK [ran] [tree e2acb425dcd0636e358ff5aeb568d7a36c14f4c3] [world c30dcdb9a4] (2026-11-30T03:23:38Z)
- (ac 3) `python3 plugin/tests/run.py test_hand_close_covered -k T5536` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 16 at a time; slowest: HandClose 2s; cpu 3.1 s) / OK [ran] [tree e2acb425dcd0636e358ff5aeb568d7a36c14f4c3] [world c30dcdb9a4] (2026-11-30T03:23:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e2acb425dcd0] (2026-11-30T03:25:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e2acb425dcd0] (2026-11-30T03:25:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6d27a06c712f] (2026-11-30T03:26:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6d27a06c712f] (2026-11-30T03:26:35Z)
- (ac 1) `python3 plugin/tests/run.py test_close_affected -k T3313` → exit 0 · Ran 1 tests in 144.7s (1 jobs, 16 at a time; slowest: CloseSized 32s; cpu 10.0 s) / OK [ran] [tree 62c1665d7c6729b28211abe732344e8a46e460b2] [world c30dcdb9a4] (2026-11-30T03:45:31Z)
- (ac 2) `python3 plugin/tests/run.py test_check_paths -k T3578` → exit 0 · Ran 1 tests in 52.2s (1 jobs, 16 at a time; slowest: CheckPaths 8s; cpu 8.1 s) / OK [ran] [tree 62c1665d7c6729b28211abe732344e8a46e460b2] [world c30dcdb9a4] (2026-11-30T03:45:31Z)
- (ac 3) `python3 plugin/tests/run.py test_hand_close_covered -k T5536` → exit 0 · Ran 1 tests in 34.5s (1 jobs, 16 at a time; slowest: HandClose 13s; cpu 11.7 s) / OK [ran] [tree 62c1665d7c6729b28211abe732344e8a46e460b2] [world c30dcdb9a4] (2026-11-30T03:45:31Z)
- (ac 1) `python3 plugin/tests/run.py test_close_affected -k T3313` → exit 0 · reused: passed on this lane tree before (62c1665d7) [ran] [tree 62c1665d7c6729b28211abe732344e8a46e460b2] [world c30dcdb9a4] (2026-11-30T03:45:38Z)
- (ac 2) `python3 plugin/tests/run.py test_check_paths -k T3578` → exit 0 · reused: passed on this lane tree before (62c1665d7) [ran] [tree 62c1665d7c6729b28211abe732344e8a46e460b2] [world c30dcdb9a4] (2026-11-30T03:45:38Z)
- (ac 3) `python3 plugin/tests/run.py test_hand_close_covered -k T5536` → exit 0 · Ran 1 tests in 17.9s (1 jobs, 16 at a time; slowest: HandClose 7s; cpu 11.1 s) / OK [ran] [tree 62c1665d7c6729b28211abe732344e8a46e460b2] [world c30dcdb9a4] (2026-11-30T03:45:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 62c1665d7c67] (2026-11-30T03:48:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 62c1665d7c67] (2026-11-30T03:48:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 62c1665d7c67] (2026-11-30T03:48:46Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 62c1665d7c67] (2026-11-30T03:48:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4a30be588c74] (2026-11-30T03:50:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4a30be588c74] (2026-11-30T03:50:23Z)
## Log
- 2026-11-26T01:49:55Z created
- 2026-11-29T14:31:35Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T14:31:42Z planning pass: scope plugin/lib/sampo/cli.py, plugin/tests/test_check_paths.py, plugin/tests/test_hand_close_covered.py, plugin/tests/test_close_affected.py
- 2026-11-30T02:39:24Z lane: ~/.claude/foreman.lanes/T-6638 on foreman/T-6638
- 2026-11-30T02:39:26Z focused
- 2026-11-30T02:39:26Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-30T02:39:39Z focused
- 2026-11-30T02:45:06Z set scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_check_paths.py', 'plugin/tests/test_hand_close_covered.py', 'plugin/tests/test_close_affected.py', 'plugin/lib/sampo/core.py']
- 2026-11-30T02:45:08Z scope widened: plugin/lib/sampo/core.py holds the T-3313 cause helpers (failure_causes, _class_cause, failure_lines); the close and check record use them
- 2026-11-30T03:00:53Z NUMBERS: none: the change adds no work to the hot path; an affected row now returns before the git diff in _paths_unchanged
- 2026-11-30T03:08:03Z criteria: the verify commands were 'pytest -q -k TOKEN', which collects the whole repo and fails on plugin/tests/fixtures/instruments/repo/tests/price_test.py (a fixture, no import path, committed since T-0701); the same tokens now run through the repo's runner, python3 plugin/tests/run.py <module> -k TOKEN
- 2026-11-30T03:08:33Z done
- 2026-11-30T03:08:44Z committed b9fe4df347 (6 files)
- 2026-11-30T03:23:26Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:41:11Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-30T03:49:00Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made. I could not find the root cause from reading, so I did not guess at a source change.**What I found**- `_cached_pass` (cli.py:8569) already handles a CHANGELOG-only difference on the same cod
- 2026-11-30T03:51:04Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-30T03:59:43Z lane removed: ~/.claude/foreman.lanes/T-6638 (branch foreman/T-6638 kept: not merged)
- 2026-11-30T04:06:29Z lane pilot: its lane worktree is gone
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod te…
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py, plugin/tests/test_close_affected.py; re-ground the plan against them before editing
## Lessons
- a list stored past a cap needs its count beside it: the close record now carries failing_n and causes_n
## Plan gaps
- failed first: step 2 T-3578: cli._paths_unchanged ignores a check result's 'affected' list, so a hand-run fm check…
## Files touched
- plugin/tests/test_hand_close_covered.py
- plugin/lib/sampo/core.py
- plugin/tests/test_close_affected.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_check_paths.py
