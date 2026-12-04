---
id: T-6299
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T07:23:41Z
updated: 2026-11-25T10:07:25Z
asked: derived
builder_model: haiku
base: 826105d1f3ad8c18070a47ad029c0a343f923da5
base_tree: eb5b9ee3006bddc2da9d1129e109d3a3d7338255
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T08:06:56Z
plan0_scope: []
pilot_for: 2026-11-25T09:03:04Z
review_tree: aeaa45feffa1
pilot_ok: [intent:e31547908cac2e15d30cf110a8e3b6732cb1f5f8, edge:e31547908cac2e15d30cf110a8e3b6732cb1f5f8, operator:e31547908cac2e15d30cf110a8e3b6732cb1f5f8]
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T09:08:46Z
changes_asked_tree: aeaa45feffa1
pilot_outcome: exception
pilot_done_for: 2026-11-25T09:03:04Z
pilot_done_tip: e31547908cac2e15d30cf110a8e3b6732cb1f5f8
builder_returned: 2026-11-25T09:03:04Z
pilot_tip: e31547908cac2e15d30cf110a8e3b6732cb1f5f8
pilot_code: 4d48e814c599
reviewed_tip: e31547908cac2e15d30cf110a8e3b6732cb1f5f8
ptier: small
ptier_why: claimed S
accepted_tip: e31547908cac2e15d30cf110a8e3b6732cb1f5f8
accepted_at: 1795597974.4
lane_stop: merged 2026-11-25T10:06:52Z
verified: strong
unproven: [docs]
---
# A task's scope covers the test modules of the code it names (map tests_for), so a builder editing test_hooks.py for a hooks.py task needs no ANDON and no lead answer (T-5686, 2026-11-25)
## Raw request
> A task's scope covers the test modules of the code it names (map tests_for), so a builder editing test_hooks.py for a hooks.py task needs no ANDON and no lead answer (T-5686, 2026-11-25)
## Interpretation
Three places judge a file against a task's scope globs: c.scope_drift (core.py:10281, used by done/finish), edit.py's write check (edit.py:78, refuses) and hooks._scope_note (hooks.py:6222, a note). None counts the task's own test modules, so a builder editing test_hooks.py for a task scoped to hooks.py gets the note and writes an ANDON (T-5686, 2026-11-25), and the close lists it as drift. Reading 1 (chosen): a file is in scope when a scope glob matches it, or it is a test module a criterion's verify command names, or a test file the repo map links to a scoped file. Reading 2: widen the scope at plan time by writing those test files into it. Ruled out: it goes stale when criteria change and bloats every scope list.
## Assumptions (confidence)
## Acceptance criteria
- [x] an edit to the scoped module's own test file passes the scope gate — verify with `python3 plugin/tests/run.py test_hooks -k ScopeCoversOwnTests`
- [x] scope_drift and edit.py's write check do not count a criterion-named or map-linked test module as outside scope, and a test of an unscoped module still counts — verify with `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests`
## Non-goals
## Approach (options → choice → why)
1) One helper c.in_scope(b, rel) that all three callers use: glob match, else the module a criterion's verify command names, else a test the map links to a scoped file; the map is loaded once per process and never with a child process (hook path). Likely: no ANDON and no drift line for own tests; a test of unscoped code still counts as outside. 2) Plan-time widening (Reading 2). Fails: stale scope. 3) Do less: criteria-named modules only. Fails: a builder that adds a test in a linked module the criteria do not name still gets the note. 4) Use what exists: c.own_test_modules (T-5982) already parses every verify-command form (test_x, test_x::C, paths, -p globs, bash -c), smap.tests_for maps code to its tests (cli.py uses it at 4839 and 8783), c.glob_match does the glob part. Choice 1 built on 4 (80%): no new parser, one helper, three call sites.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ScopeCoversOwnTests red on trunk in test_hooks and test_core
2. [x] c.in_scope(b, rel) in core.py (glob_match, own_test_modules over the criteria's verify commands, smap.tests_for over the scope's files with a per-process memo, no subprocess); scope_drift, edit.py's write check and hooks._scope_note call it
3. [x] docs/map line for in_scope; fm-builder.md names no ANDON for a task's own test modules if it does today
## Resume here
<!-- auto -->
- 2026-11-25T09:02:04Z step 1/3: test-first: ScopeCoversOwnTests red on trunk in test_hooks and test_core
- git: worktree-agent-a2b753ee9b64e5182; 4 uncommitted: docs/map/files-lib-5.md, plugin/lib/sampo/core.py, plugin/tests/test_core.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/tests/test_hooks.py, plugin/tests/test_core.py, plugin/lib/sampo/core.py, docs/map/files-lib-5.md
## Docs impact
docs/map/files-lib-5.md (fmcore.in_scope entry)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k ScopeCoversOwnTests` → ✗ exit 1 · Ran 2 tests in 21.3s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 5.7 s; waited 14 s of 21 s wall for a slot (64%), 14 s summed over jobs) / FAILED (1 classes: test_hooks.ScopeCoversOwnTests) [ran] [tree 6a0f1313af45] [world c30dcdb9a4] (2026-11-25T08:09:51Z)
- (step 1) `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → ✗ exit 1 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 0s; cpu 1.2 s) / FAILED (1 classes: test_core.ScopeCoversOwnTests) [ran] [tree 6a0f1313af45] [world c30dcdb9a4] (2026-11-25T08:09:54Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k ScopeCoversOwnTests` → exit 0 · Ran 2 tests in 3.1s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 2.1 s) / OK [ran] [tree 5d2caa161001] [world c30dcdb9a4] (2026-11-25T08:10:34Z)
- (step 2) `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → ✗ exit 1 · Ran 3 tests in 2.3s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 0s; cpu 1.2 s) / FAILED (1 classes: test_core.ScopeCoversOwnTests) [ran] [tree 5d2caa161001] [world c30dcdb9a4] (2026-11-25T08:10:38Z)
- (step 2) `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 0s; cpu 1.2 s) / OK [ran] [tree 935bfe66c99b] [world c30dcdb9a4] (2026-11-25T08:10:46Z)
- (ac 2) `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 1.5 s) / OK [ran] [tree 3860f1429a76] [world c30dcdb9a4] (2026-11-25T08:11:39Z)
- (step 3) `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 1.5 s) / OK [ran] [tree 3860f1429a76] [world c30dcdb9a4] (2026-11-25T08:11:39Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScopeCoversOwnTests` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 2.0 s) / OK [ran] [tree 615c89c27369] [world c30dcdb9a4] (2026-11-25T08:13:46Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScopeCoversOwnTests` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 2.0 s) / OK [ran] [tree 615c89c27369] [world c30dcdb9a4] (2026-11-25T08:13:52Z)
- (ac 2) `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → exit 0 · Ran 4 tests in 2.8s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 1.5 s) / OK [ran] [tree 615c89c27369] [world c30dcdb9a4] (2026-11-25T08:13:56Z)
- `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → ✗ exit 1 · Ran 4 tests in 7.7s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 6.1 s) / FAILED (1 classes: test_core.ScopeCoversOwnTests) (start tree + this task's tests) [ran] [tree 615c89c27369] [world c30dcdb9a4] (2026-11-25T08:14:08Z)
- `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 1.5 s) / OK [ran] [tree 615c89c27369] [world c30dcdb9a4] (2026-11-25T08:14:08Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 27 tests in 19.7s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 17.6 s; waited 6 s of 20 s wall for a slot (28%), 23 s summed over jobs; left free slots to others: a priority run 1 s of 20 s wall); 120 more green in the cache / OK [ran] [tree 615c89c27369] [world c30dcdb9a4] (2026-11-25T08:14:31Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 762fd0f2a82f] (2026-11-25T08:25:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 762fd0f2a82f] (2026-11-25T08:25:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 762fd0f2a82f] (2026-11-25T08:25:21Z)
- (step 1) `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → ✗ exit 1 · Ran 13 tests in 6.8s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 5.3 s) / FAILED (1 classes: test_core.ScopeCoversOwnTests) [ran] [tree 5bb23884e805] [world c30dcdb9a4] (2026-11-25T08:58:06Z)
- (ac 2) `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → ✗ exit 1 · Ran 13 tests in 2.7s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 1.6 s) / FAILED (1 classes: test_core.ScopeCoversOwnTests) [ran] [tree 29d2a55d39b0] [world c30dcdb9a4] (2026-11-25T08:58:22Z)
- (ac 2) `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → exit 0 · Ran 13 tests in 2.3s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 1.7 s) / OK [ran] [tree 65fe9f207f21] [world c30dcdb9a4] (2026-11-25T08:58:52Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScopeCoversOwnTests` → exit 0 · Ran 2 tests in 2.9s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 2.1 s) / OK [ran] [tree 65fe9f207f21] [world c30dcdb9a4] (2026-11-25T08:58:58Z)
- (ac 2) `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → exit 0 · Ran 13 tests in 2.0s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 1.6 s) / OK [ran] [tree 65fe9f207f21] [world c30dcdb9a4] (2026-11-25T08:59:02Z)
- (step 2) `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → exit 0 · Ran 13 tests in 4.2s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 1.6 s) / OK [ran] [tree 65fe9f207f21] [world c30dcdb9a4] (2026-11-25T09:00:04Z)
- `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → ✗ exit 1 · Ran 13 tests in 8.3s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 6.3 s) / FAILED (1 classes: test_core.ScopeCoversOwnTests) (start tree + this task's tests) [ran] [tree 65fe9f207f21] [world c30dcdb9a4] (2026-11-25T09:00:19Z)
- `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → exit 0 · Ran 13 tests in 2.1s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 1.6 s) / OK [ran] [tree 65fe9f207f21] [world c30dcdb9a4] (2026-11-25T09:00:19Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 27 tests in 17.1s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, DocTrace 1s; cpu 17.6 s); 120 more green in the cache / OK [ran] [tree 65fe9f207f21] [world c30dcdb9a4] (2026-11-25T09:01:57Z)
- (step 3) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree 65fe9f207f21] [world c30dcdb9a4] (2026-11-25T09:02:57Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 65fe9f207f21] (2026-11-25T09:07:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 65fe9f207f21] (2026-11-25T09:07:53Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 65fe9f207f21] (2026-11-25T09:07:53Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 65fe9f207f21] (2026-11-25T09:07:54Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree aeaa45feffa1] (2026-11-25T09:12:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree aeaa45feffa1] (2026-11-25T09:12:19Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree aeaa45feffa1] (2026-11-25T09:12:20Z)
- (audit adversary) `read the two adversary MEDIUMs (criterion globs and a second .py token widen scope) after 4 rounds` → real: criteria are set by the lead, not the builder, so the widening needs a lead-written criterion; moved to T-6349 with the maintainer MEDIUM [tree aeaa45feffa1] (2026-11-25T09:12:51Z)
- (audit maintainer) `read the maintainer MEDIUM (a regression test passes with the fix reverted)` → real; moved to T-6349 [tree aeaa45feffa1] (2026-11-25T09:12:51Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ScopeCoversOwnTests` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 1.7 s) / OK [ran] [tree 6c552d24f2f7] [world c30dcdb9a4] (2026-11-25T10:07:04Z)
- (ac 2) `python3 plugin/tests/run.py test_core -k ScopeCoversOwnTests` → exit 0 · Ran 14 tests in 1.4s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 0s; cpu 1.2 s) / OK [ran] [tree 6c552d24f2f7] [world c30dcdb9a4] (2026-11-25T10:07:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e31547908)` → as recorded before the merge, after lane tip e31547908 [tree 6c552d24f2f7] (2026-11-25T10:07:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e31547908)` → as recorded before the merge, after lane tip e31547908 [tree 6c552d24f2f7] (2026-11-25T10:07:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e31547908)` → as recorded before the merge, after lane tip e31547908 [tree 6c552d24f2f7] (2026-11-25T10:07:04Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e31547908)` → as recorded before the merge, after lane tip e31547908 [tree 6c552d24f2f7] (2026-11-25T10:07:04Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e31547908)` → as recorded before the merge, after lane tip e31547908 [tree 6c552d24f2f7] (2026-11-25T10:07:04Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e31547908)` → as recorded before the merge, after lane tip e31547908 [tree 6c552d24f2f7] (2026-11-25T10:07:04Z)
## Log
- 2026-11-25T07:23:41Z created
- 2026-11-25T08:06:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6299.builder.md
- 2026-11-25T08:06:56Z focused
- 2026-11-25T08:06:56Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T08:25:22Z lane pilot: changes needed: adversary, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T08:52:07Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aaf3ecf37998d00b0 removed, work kept on worktree-agent-aaf3ecf37998d00b0 (forced: builder returned (in-process builders share the lead's session, so it reads as alive); the pilot ended changes_asked and holds nothing)
- 2026-11-25T08:52:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6299.builder.md
- 2026-11-25T08:55:19Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a2b753ee9b64e5182: its start point is now this checkout's (was 77f208e22); work done in the other is not in this diff
- 2026-11-25T08:55:19Z focused
- 2026-11-25T09:12:21Z lane pilot: changes needed: adversary, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T10:06:52Z merged worktree-agent-a2b753ee9b64e5182 in merge train
- 2026-11-25T10:07:13Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T10:07:16Z done
- 2026-11-25T10:07:16Z land: close commit pending
- 2026-11-25T10:07:24Z committed 5840ff2e6 (1 file)
- 2026-11-25T10:07:24Z land: close committed
- 2026-11-25T10:07:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2b753ee9b64e5182
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4712-review: Verdict: return to builder.** I read the code only and ran no tests. Findings 1–4 are should-fix and 5–9 are nits. I found no blocker, because th…
- T-6158 [FEATURE M, active, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)…
- T-3704 [FIX M, done, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override C…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar past tasks were M: consider --tier M
## Measurements
none: the change is a scope rule with seven new tests; no timed metric was measured.
## Why not caught
the scope tests covered only the single-criterion folder case, so folder links from the map (plugin/ naming every test under it) and the cross-criterion folder union had no test until this fix; test_a_folder_link_names_no_scoped_file and test_each_criterion_counts_its_module_only_in_the_folder_it_names now catch them.
## Lessons
- A scope rule that unions criteria, trusts folder links, or accepts a map of another version lets unrelated tests into scope; each criterion's own folder and the current map version decide what counts.
## Plan gaps
- failed first: step 1 test-first: ScopeCoversOwnTests red on trunk in test_hooks and test_core
## Files touched
- plugin/tests/test_hooks.py
- plugin/tests/test_core.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/edit.py
- plugin/lib/sampo/hooks.py
- docs/map/files-lib-5.md
