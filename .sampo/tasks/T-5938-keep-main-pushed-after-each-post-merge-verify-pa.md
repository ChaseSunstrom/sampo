---
id: T-5938
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T19:04:42Z
updated: 2026-11-24T13:00:04Z
asked: derived
builder_model: haiku
base: 58b7404c42941215cfbd654860e6d1e539d4c5a8
base_tree: 7955bfdb578fd12ec06392fbabfbf888d69ad664
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-22T19:10:47Z
plan0_scope: []
pilot_for: 2026-11-22T20:50:55Z
review_tree: 579a0afaca9a
changes_asked: a3f5f40883861b30d
changes_asked_at: 2026-11-22T20:33:44Z
changes_asked_tree: 579a0afaca9a
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py
lane_stop_tip: 2001585d3d954534040855e556d236fe2877cbec
resolves: [merge_conflict@2026-11-22T19:56:20Z]
recoveries: [merge_conflict@2026-11-22T20:21:43Z]
builder_returned: 2026-11-22T20:50:55Z
reviewed_tip: a32484c14ac7d9c9e3e70348f8828a3269d26032
accepted_at: 1795380682.0
lane_stop: merged 2026-11-22T20:55:28Z
verified: strong
unproven: [docs]
---
# Keep main pushed: after each post-merge verify passes in full, the land ships trunk to the remote's main itself (no hand sampo ship)
## Raw request
> Keep main pushed: after each post-merge verify passes in full, the land ships trunk to the remote's main itself (no hand sampo ship)
## Interpretation
user: 'and can you make sure to keep pushing to main?' The land already ships after every train (T-3849) but only on a task's publish grant, which its last ship spends; with no grant left, origin main fell 85 min and 400+ commits behind. Reading 1 (chosen): a standing, never-spent grant the user's words turn on. Reading 2, ruled out: a timer that pushes every N minutes, because the land already knows the right moment (after a train) and a timer would push unverified heads.
## Assumptions (confidence)
## Acceptance criteria
- [x] with the project's standing ship on (sampo ship auto on, which records who turned it on and why in meta), train._grant_of returns a standing grant when no task holds one, the land ships after every train that merged, and the grant is never spent; sampo ship auto off stops it; a task's own publish grant still wins and is spent as today — verify with `python3 plugin/tests/run.py test_train -k StandingShip`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: StandingShip tests (on → _grant_of gives a standing grant and _ship never spends it; off → None; a task grant wins); then add the meta key, sampo ship auto on|off|status in cli.py, and the _grant_of/_give_back branch in train.py; docs line in docs/map
## Resume here
<!-- auto -->
- 2026-11-22T20:39:42Z steps 1/1 done
- git: worktree-agent-ac53dee5585c72686; 4 uncommitted: plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/tests/test_land_ship.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_train.py, plugin/lib/sampo/release.py, plugin/tests/test_land_ship.py, plugin/lib/sampo/train.py
## Docs impact
docs/map/files-lib-3.md (fmrelease bullet)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k StandingShip` → ✗ exit 1 · Ran 6 tests in 7.0s (1 jobs, 16 at a time; slowest: StandingShip 1s; cpu 5.2 s) / FAILED (1 classes: test_train.StandingShip) [ran] [tree 9c96da252d6c] [world c30dcdb9a4] (2026-11-22T19:12:58Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k StandingShip` → exit 0 · Ran 6 tests in 3.1s (1 jobs, 16 at a time; slowest: StandingShip 1s; cpu 1.8 s) / OK [ran] [tree 3c769cfbe311] [world c30dcdb9a4] (2026-11-22T19:13:09Z)
- (step 1) `python3 plugin/tests/run.py test_train -k StandingShip` → exit 0 · Ran 6 tests in 1.4s (1 jobs, 16 at a time; slowest: StandingShip 1s; cpu 1.2 s) / OK [ran] [tree 67a496af8301] [world c30dcdb9a4] (2026-11-22T19:14:18Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k StandingShip 2>&1 | tail -40` → ✗ exit 1 · Ran 17 tests in 7.6s (1 jobs, 16 at a time; slowest: StandingShip 3s; cpu 3.2 s) / FAILED (1 classes: test_train.StandingShip) [ran] [tree d20a9524200c] [world c30dcdb9a4] (2026-11-22T19:24:02Z)
- (audit adversary) `fm-reviewer rounds 2-4 plus the automated commit security review; round 5 (2001585d3) applies their suggested fix: no find() short-circuit, _not_the_users for every prompt` → held: flag decided by sender identity for every prompt, signed under the MAC; zero-width-split ask from a nested claude flagged and refused as a quote (new test); unknown process flags, fails closed [tree 285cf6d50b0d] (2026-11-22T19:51:37Z)
- (audit intent) `reviewer rounds 3-4 intent lens; round 5 changes only the flag condition` → clean: only a real keep-pushing ask from the user's own main-session prompt turns the standing ship on; lanes/pilot refused for on and off [tree 285cf6d50b0d] (2026-11-22T19:51:37Z)
- (audit edge) `reviewer round 4 edge plus round 5 runs (test_hooks+test_selfgate 628, StandingShip 19, ship/userwords/docs 171)` → held: old unflagged events verify; a prompt with no claude process is flagged (fails closed) [tree 285cf6d50b0d] (2026-11-22T19:51:38Z)
- `python3 plugin/tests/run.py test_land_ship -k Died` → ✗ exit 1 · Ran 6 tests in 38.2s (1 jobs, 16 at a time; slowest: Died 35s; cpu 5.3 s) / FAILED (1 classes: test_land_ship.Died) (start tree + this task's tests) [ran] [tree 3b9c6bd36d36] [world c30dcdb9a4] (2026-11-22T20:27:26Z)
- `python3 plugin/tests/run.py test_land_ship -k Died` → exit 0 · Ran 6 tests in 5.3s (1 jobs, 16 at a time; slowest: Died 5s; cpu 2.6 s) / OK [ran] [tree 3b9c6bd36d36] [world c30dcdb9a4] (2026-11-22T20:27:26Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k StandingShip` → exit 0 · Ran 19 tests in 2.1s (1 jobs, 16 at a time; slowest: StandingShip 1s; cpu 1.8 s) / OK [ran] [tree 3b9c6bd36d36] [world c30dcdb9a4] (2026-11-22T20:28:00Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k StandingShip` → exit 0 · Ran 19 tests in 2.2s (1 jobs, 16 at a time; slowest: StandingShip 1s; cpu 1.8 s) / OK [ran] [tree 579a0afaca9a] [world c30dcdb9a4] (2026-11-22T20:30:08Z)
- (step 1) `python3 plugin/tests/run.py test_land_ship -k Died` → exit 0 · Ran 6 tests in 4.6s (6 jobs, 16 at a time; slowest: Died.test_died_a_ship_killed_by_sigterm_says_so_clears_its_marker_and_takes_its_ship_with_it 4s, Died.test_died_the_next_ship_starts_at_once_and_the_log_says_why_it_did_not_wait 1s, Died.test_died_an_in_line_ship_goes_ahead_beside_a_dead_marker_and_says_so 1s; cpu 3.5 s) / OK [ran] [tree 579a0afaca9a] [world c30dcdb9a4] (2026-11-22T20:30:14Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k StandingShip` → exit 0 · Ran 21 tests in 3.9s (1 jobs, 16 at a time; slowest: StandingShip 3s; cpu 2.9 s) / OK [ran] [tree cb569e89e2e0] [world c30dcdb9a4] (2026-11-22T20:49:34Z)
- (step 1) `python3 plugin/tests/run.py test_land_ship test_userwords test_guard_exec_vectors -k Died -k Cap -k Grant -k KeepPushedQuote -k StandingShipConfine` → exit 0 · Ran 27 tests in 8.1s (21 jobs, 16 at a time; slowest: Died.test_died_a_ship_killed_by_sigterm_says_so_clears_its_marker_and_takes_its_ship_with_it 5s, Cap 2s, Grant.test_grant_an_in_line_ship_never_runs_beside_a_detached_one 2s; cpu 10.2 s) / OK [ran] [tree cb569e89e2e0] [world c30dcdb9a4] (2026-11-22T20:49:45Z)
- `python3 plugin/tests/run.py test_land_ship test_userwords test_guard_exec_vectors test_train test_hooks -k Died -k Cap -k KeepPushedQuote -k StandingShipConfine -k a_prompt_with_no_flag -k matches_nothing -k a_push_cut_short` → ✗ exit 1 · Ran 33 tests in 35.9s (17 jobs, 16 at a time; slowest: Died.test_died_a_running_ship_is_never_reaped 30s, Died.test_died_a_ship_killed_by_sigterm_says_so_clears_its_marker_and_takes_its_ship_with_it 4s, Cap 2s; cpu 11.8 s) / FAILED (15 classes: test_land_ship.Died.test_died_a_ship_killed_by_sigterm_says_so_clears_its_marker_and_takes_its_ship_with_it, test_land_ship.Grant, test_train.StandingShip, test_land_ship.Cap, test_hooks.PromptMac, +10 more) (start tree + this task's tests) [ran] [tree cb569e89e2e0] [world c30dcdb9a4] (2026-11-22T20:50:32Z)
- `python3 plugin/tests/run.py test_land_ship test_userwords test_guard_exec_vectors test_train test_hooks -k Died -k Cap -k KeepPushedQuote -k StandingShipConfine -k a_prompt_with_no_flag -k matches_nothing -k a_push_cut_short` → exit 0 · Ran 33 tests in 6.7s (17 jobs, 16 at a time; slowest: Died.test_died_a_ship_killed_by_sigterm_says_so_clears_its_marker_and_takes_its_ship_with_it 5s, CapabilityMiss 2s, Cap 2s; cpu 9.0 s) / OK [ran] [tree cb569e89e2e0] [world c30dcdb9a4] (2026-11-22T20:50:32Z)
- (audit intent) `fm-reviewer round 1 (sonnet) + builder fix round a32484c14` → no findings; AC1 21 tests and step 1 27 tests green, prove red→green [tree cb569e89e2e0] (2026-11-22T20:51:20Z)
- (audit adversary) `fm-reviewer: grant state on signal, env marker pops, fmguard _ship_auto_on, killpg sinks` → fixed: a signalled ship gives a spent task grant back unless ls-remote shows the push; both marker names popped; auto blocked only as first positional; only real int pids reach killsafe. Residual: an unquoted --task $X splitting to 'auto on' passes (guard can't see quoting) [tree cb569e89e2e0] (2026-11-22T20:51:20Z)
- (audit edge) `fm-reviewer: signals during finally, group children outliving the ship, legacy prompts without headless flag` → fixed: signals ignored before handler restore, group killed on any signal, PROMPT_FLAG_FROM cutoff for flag-less prompts; open: a signal between Popen and the proc assignment [tree cb569e89e2e0] (2026-11-22T20:51:20Z)
- (audit operator) `fm-reviewer: per-prompt /proc walk cost` → fixed: _not_the_users runs only for prompts that read as an ask, once per hook call [tree cb569e89e2e0] (2026-11-22T20:51:21Z)
- (audit maintainer) `fm-reviewer: SIGTERM test strength, userwords why slice` → fixed: the test asserts the ship's group is gone (removing the kill fails Died and Cap); why is the asking sentence [tree cb569e89e2e0] (2026-11-22T20:51:21Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k StandingShip` → exit 0 · Ran 21 tests in 3.9s (1 jobs, 16 at a time; slowest: StandingShip 2s; cpu 3.0 s) / OK [ran] [tree a25281a829c6] [world c30dcdb9a4] (2026-11-22T20:55:46Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a32484c14)` → as recorded before the merge, after lane tip a32484c14 [tree a25281a829c6] (2026-11-22T20:55:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a32484c14)` → as recorded before the merge, after lane tip a32484c14 [tree a25281a829c6] (2026-11-22T20:55:46Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a32484c14)` → as recorded before the merge, after lane tip a32484c14 [tree a25281a829c6] (2026-11-22T20:55:46Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a32484c14)` → as recorded before the merge, after lane tip a32484c14 [tree a25281a829c6] (2026-11-22T20:55:46Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a32484c14)` → as recorded before the merge, after lane tip a32484c14 [tree a25281a829c6] (2026-11-22T20:55:46Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a32484c14)` → as recorded before the merge, after lane tip a32484c14 [tree a25281a829c6] (2026-11-22T20:55:46Z)
## Log
- 2026-11-22T19:04:42Z created
- 2026-11-22T19:04:46Z guard authorization added: publish
- 2026-11-22T19:10:33Z set tier=S
- 2026-11-22T19:10:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5938.builder.md
- 2026-11-22T19:10:47Z focused
- 2026-11-22T19:10:47Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-22T19:14:30Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T19:34:48Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:47:16Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:51:16Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:56:20Z land: parked: conflicts with foreman/build: plugin/tests/test_train.py
- 2026-11-22T20:21:43Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a84f88695fa0f691a removed, work kept on worktree-agent-a84f88695fa0f691a — recovery 1 of 2: merge conflict
- 2026-11-22T20:21:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5938.builder.md
- 2026-11-22T20:23:24Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ac53dee5585c72686: its start point is now this checkout's (was 8dc57de82); work done in the other is not in this diff
- 2026-11-22T20:23:24Z focused
- 2026-11-22T20:30:33Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:50:55Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T20:55:28Z merged worktree-agent-ac53dee5585c72686 in merge train
- 2026-11-22T20:56:07Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T20:56:12Z done
- 2026-11-22T20:56:12Z land: close commit pending
- 2026-11-22T21:11:22Z committed 45a591412 (1 file)
- 2026-11-22T21:11:24Z land: close committed
- 2026-11-22T21:11:24Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac53dee5585c72686
- 2026-11-24T13:00:04Z publish grant used by sampo lane land
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3666 [PERFORMANCE M, done, 4 steps] Sampo ship pushes the newest commit the post-merge verify passed, reusing its green full… — lesson: A reuse record must be keyed by…
- T-3849 [FIX M, done, 2 steps] Merged work ships after each train, not only when a whole land ends: GitHub got no code from 13:16 to 23:5x on 2026-11-07 because the eveni…
- T-4645 [FIX M, done, 1 steps] A train's own ship (sampo lane land: shipping on the grant) started while an earlier… — lesson: A wait that reads one writer's marker misse…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
## Close fields
CHANGELOG: sampo ship auto on|off|status turns on a standing ship: with no task holding a publish grant the land still ships trunk to the remote's main after every train that merged, on a grant no push spends, and a task's own grant still wins (T-5938).
TITLE: Standing ship keeps the remote's main pushed after every train (T-5938)
LESSON: A permission the user gives in words needs a standing form that is never spent; a one-shot grant that each ship spends leaves the land silent the moment the last one is used.
NUMBERS: none: a behaviour switch, no measured quantity
DOCS: docs/map/files-lib-3.md (fmrelease bullet)
LENSES: cost: one meta read per `_grant_of` call, a few per train, ~100 agents negligible; error: a corrupt meta reads as off, so a land never stops on it; a refused ship is still only a line; races: the standing grant is never written, so it has no spend race, and a ship already running is still joined or waited for; test: `test_train.StandingShip.test_the_standing_grant_is_never_spent_by_a_ship_of_either_kind` fails without the change; input: `--why` is stripped and cut to 300 characters, and the `auto` argument must be exactly `on`, `off` or `status`.
## Measurements
none: a behaviour switch, no measured quantity
## Lessons
- A permission the user gives in words needs a standing form that is never spent; a one-shot grant that each ship spends leaves the land silent the moment the last one is used.
## Files touched
- plugin/tests/test_train.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-3.md
- plugin/lib/fmguard.py
- plugin/tests/test_guard_exec_vectors.py
- plugin/lib/sampo/userwords.py
- plugin/tests/run.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_hooks.py
- plugin/tests/test_land_ship.py
- plugin/tests/test_userwords.py
