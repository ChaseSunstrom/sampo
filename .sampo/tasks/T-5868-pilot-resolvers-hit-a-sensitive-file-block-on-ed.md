---
id: T-5868
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T15:26:17Z
updated: 2026-11-22T20:30:58Z
asked: derived
builder_model: sonnet
base: 002c17ee6a259722d9276825117c17a3a79232d7
base_tree: d120bc06eb7caa60101e6a02475d453e7d8445fe
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T15:30:13Z
plan0_scope: []
pilot_for: 2026-11-22T15:42:01Z
builder_returned: 2026-11-22T15:42:01Z
reviewed_tip: 21f77845e9d47c23c87085a092c52374868c0c4a
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-resolver.md
accepted_at: 1795362136.6
lane_stop: merged 2026-11-22T16:13:51Z
verified: strong
---
# pilot resolvers hit a 'sensitive file' block on Edit of conflicted files during a merge (pilot.log 09:24: T-5782's test_claims.py, a lane of T-5686's overlap), so every headless merge resolution is slowed or falls back: find which hook or harness rule blocks it and let a confined resolver edit its own lane's conflicted files
## Raw request
> pilot resolvers hit a 'sensitive file' block on Edit of conflicted files during a merge (pilot.log 09:24: T-5782's test_claims.py, a lane of T-5686's overlap), so every headless merge resolution is slowed or falls back: find which hook or harness rule blocks it and let a confined resolver edit its own lane's conflicted files
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] an Edit of a conflicted file inside the resolver's own lane during a merge is not blocked, while the same edit outside the lane still is — verify with `python3 plugin/tests/run.py test_pilotsig -k ConflictEdit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] read the resolver run output (pilot.log, claude -p transcript) to name the blocking rule; red test; narrow the rule to allow the lane's own conflicted files
## Resume here
<!-- auto -->
- 2026-11-22T15:39:42Z steps 1/1 done
- git: worktree-agent-abd4d78710aeca837; 1 uncommitted: plugin/agents/fm-resolver.md
- touched since last checkpoint: plugin/tests/test_pilotsig.py, plugin/lib/sampo/pilotsig.py, plugin/agents/fm-resolver.md
## Docs impact
none: internal pilot behaviour; the fm-resolver agent text carries the note
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k ConflictEdit` → ✗ exit 1 · Ran 5 tests in 5.5s (1 jobs, 16 at a time; slowest: ConflictEdit 0s; cpu 4.6 s) / FAILED (1 classes: test_pilotsig.ConflictEdit) [ran] [tree b108dee84066] [world c30dcdb9a4] (2026-11-22T15:35:31Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k ConflictEdit` → ✗ exit 1 · Ran 5 tests in 2.7s (1 jobs, 16 at a time; slowest: ConflictEdit 1s; cpu 1.5 s) / FAILED (1 classes: test_pilotsig.ConflictEdit) [ran] [tree 1d7e9244caf0] [world c30dcdb9a4] (2026-11-22T15:36:12Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k ConflictEdit` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 16 at a time; slowest: ConflictEdit 1s; cpu 1.5 s) / OK [ran] [tree 023a925baeeb] [world c30dcdb9a4] (2026-11-22T15:36:24Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig -k ConflictEdit` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 16 at a time; slowest: ConflictEdit 1s; cpu 1.5 s) / OK [ran] [tree 023a925baeeb] [world c30dcdb9a4] (2026-11-22T15:36:24Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig test_lanepilot_trigger --deadline 500` → exit 0 · Ran 0 tests in 12.1s (0 jobs, 16 at a time; slowest: ; cpu 10.6 s); 52 more green in the cache / OK [ran] [tree 3ea80faa56d9] [world c30dcdb9a4] (2026-11-22T15:38:11Z)
- `python3 plugin/tests/run.py test_pilotsig -k ConflictEdit` → ✗ exit 1 · Ran 5 tests in 7.5s (1 jobs, 16 at a time; slowest: ConflictEdit 1s; cpu 5.5 s) / FAILED (1 classes: test_pilotsig.ConflictEdit) (start tree + this task's tests) [ran] [tree 3ea80faa56d9] [world c30dcdb9a4] (2026-11-22T15:38:23Z)
- `python3 plugin/tests/run.py test_pilotsig -k ConflictEdit` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 16 at a time; slowest: ConflictEdit 1s; cpu 1.5 s) / OK [ran] [tree 3ea80faa56d9] [world c30dcdb9a4] (2026-11-22T15:38:23Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k ConflictEdit` → exit 0 · Ran 5 tests in 2.4s (1 jobs, 16 at a time; slowest: ConflictEdit 1s; cpu 1.5 s) / OK [ran] [tree 4e6668ce0ca1] [world c30dcdb9a4] (2026-11-22T15:40:40Z)
- (audit intent) `builder: test_pilotsig -k ConflictEdit 5 OK (task prove red then green), test_lanepilot_trigger OK, test_left_out test_docs OK, EnvClassified OK` → pass: the headless resolver loads the main checkout's plugin as --plugin-dir and runs the main install's sampo, so Claude Code's plugin-dir 'sensitive file' rule no longer refuses its lane's conflicted files [tree 4e6668ce0ca1] (2026-11-22T15:42:14Z)
- (audit adversary) `my round 1: removed the fallback that wrote refused files through a Bash script` → pass: on any refusal the resolver stops and reports; _plugin_dir maps only to the same relative path in the git-reported main checkout and requires plugin.json, else falls back [tree 4e6668ce0ca1] (2026-11-22T15:42:15Z)
- (audit edge) `checked a clean builder lane, no main checkout, git error` → pass: a clean builder lane keeps T-2843's lane re-exec; any doubt falls back to the old folder [tree 4e6668ce0ca1] (2026-11-22T15:42:15Z)
- (audit operator) `multiplied git calls` → pass: one or two git calls per headless start [tree 4e6668ce0ca1] (2026-11-22T15:42:15Z)
- (audit maintainer) `read _plugin_dir, _claude_env, fm-resolver.md` → pass: will conflict with T-5860 in _headless/_claude_env; keep both (agent/lane args + SAMPO_LANE_CHILD, plus its confinement source); live proof is the first headless resolve after merge [tree 4e6668ce0ca1] (2026-11-22T15:42:15Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k ConflictEdit` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 16 at a time; slowest: ConflictEdit 1s; cpu 1.4 s) / OK [ran] [tree 68409d29cc54] [world c30dcdb9a4] (2026-11-22T19:57:59Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 21f77845e)` → as recorded before the merge, after lane tip 21f77845e [tree 68409d29cc54] (2026-11-22T19:57:59Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 21f77845e)` → as recorded before the merge, after lane tip 21f77845e [tree 68409d29cc54] (2026-11-22T19:57:59Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 21f77845e)` → as recorded before the merge, after lane tip 21f77845e [tree 68409d29cc54] (2026-11-22T19:57:59Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 21f77845e)` → as recorded before the merge, after lane tip 21f77845e [tree 68409d29cc54] (2026-11-22T19:57:59Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 21f77845e)` → as recorded before the merge, after lane tip 21f77845e [tree 68409d29cc54] (2026-11-22T19:57:59Z)
## Log
- 2026-11-22T15:26:17Z created
- 2026-11-22T15:29:51Z set priority=urgent
- 2026-11-22T15:29:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5868.builder.md
- 2026-11-22T15:30:13Z focused
- 2026-11-22T15:30:13Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T15:39:26Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T15:42:02Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T16:13:51Z merged worktree-agent-abd4d78710aeca837 in merge train
- 2026-11-22T19:58:01Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:58:08Z done
- 2026-11-22T19:58:08Z land: close commit pending
- 2026-11-22T20:30:57Z committed 7e4eeb6c4 (1 file)
- 2026-11-22T20:30:57Z land: close committed
- 2026-11-22T20:30:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abd4d78710aeca837
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5472 [FIX M, done, 3 steps] MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved …
- T-5766 [FEATURE M, active, 3 steps] The lane pilot clears conflicts and stops headlessly. For a lane the land parked for a…
- T-5860 [SECURITY M, active, 1 steps] Headless confinement derives from a source the confined process cannot drop (a…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The lane pilot's headless resolver loads the main checkout's plugin and runs its `sampo` from the main install, so Claude Code no longer refuses its lane's conflicted files as "a sensitive file" (T-5868).
TITLE: Headless resolver edits its own lane's files: main plugin as --plugin-dir, main install's sampo (T-5868)
LESSON: A "sensitive file" block can come from the harness. Claude Code treats everything under a `--plugin-dir` root as sensitive, so a headless agent's plugin must not be the tree it edits.
NUMBERS: none: a permission-flow fix, no metric measured
DOCS: none: internal pilot behaviour; the fm-resolver agent text carries the note
WHY-NOT-CAUGHT: none: nothing ran a real `claude -p` against a lane's plugin; the harness rule is Claude Code's and unreachable from our tests
## Measurements
none: a permission-flow fix, no metric measured
## Why not caught
none: nothing ran a real `claude -p` against a lane's plugin; the harness rule is Claude Code's and unreachable from our tests
## Lessons
- A "sensitive file" block can come from the harness. Claude Code treats everything under a `--plugin-dir` root as sensitive, so a headless agent's plugin must not be the tree it edits.
## Files touched
- plugin/tests/test_pilotsig.py
- plugin/lib/sampo/pilotsig.py
- plugin/agents/fm-resolver.md
