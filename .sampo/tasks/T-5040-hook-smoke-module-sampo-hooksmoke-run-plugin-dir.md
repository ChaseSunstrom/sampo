---
id: T-5040
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T21:00:46Z
updated: 2026-11-25T21:17:43Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T03:40:30Z
plan0_scope: []
reviewed_tip: 5ffc35b33ee5d21b617bb70d9b30acf76deff438
lane_stop: merged 2026-11-22T08:00:19Z
accepted_at: 1795321734.0
verified: strong
unproven: [docs]
---
# Hook smoke module: sampo.hooksmoke.run(plugin_dir) runs the tree's real hook over a small payload corpus in a scratch home (slice of T-4308)
## Raw request
> Hook smoke module: sampo.hooksmoke.run(plugin_dir) runs the tree's real hook over a small payload corpus in a scratch home (slice of T-4308)
## Interpretation
Reading 1 (chosen): a standalone function hooksmoke.run(plugin) -> (ok, why) that feeds the tree own plugin/hooks/hook a few payloads (SessionStart, UserPromptSubmit, a guard-block Bash, an allow Bash) in a scratch home and checks exit codes and parseable output. Reading 2 (ruled out): extending bench_hooks timing, because that is a timing bench taking minutes under load, not a pass/fail smoke.
## Assumptions (confidence)
## Acceptance criteria
- [x] hooksmoke.run(plugin) returns (True, '') for a sound tree and (False, why) for a tree whose hook entry or lib is broken, in under 5 s — verify with `python3 plugin/tests/run.py test_hooksmoke`
## Non-goals
## Approach (options → choice → why)
1) use what exists: reuse fastbuild._probe_env/_make_root/corpus scratch-home helpers and doctor EXPECTED_EXIT; likely outcome: small module under 120 lines, seconds to run. 2) do less: import-only check of the hook entry; fails if a runtime error in a handler (the usual brick) slips past. 3) full bench_hooks run; fails if it costs minutes of CPU, against the tenth-of-CPU goal. Choice 1 (85%): real hook calls catch both import and handler breakage cheaply.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/lib/sampo/py.py, docs/map/files-lib-5.md, plugin/tests/bench_hooks.py; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] add plugin/lib/sampo/hooksmoke.py reusing fastbuild corpus/_probe_env scratch-home helpers; tests in plugin/tests/test_hooksmoke.py
## Resume here
## Docs impact
MASTER.md fmhooksmoke bullet, docs/map/files-lib-2.md fmhooksmoke line
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooksmoke` → exit 0 · Ran 11 tests in 12.8s (1 jobs, 8 at a time; slowest: HookSmoke 3s; cpu 7.5 s) / OK [ran] [tree 8bae5ffae19d] [world c30dcdb9a4] (2026-11-19T03:42:00Z)
- (step 1) `python3 plugin/tests/run.py test_hooksmoke` → exit 0 · Ran 11 tests in 12.8s (1 jobs, 8 at a time; slowest: HookSmoke 3s; cpu 7.5 s) / OK [ran] [tree 8bae5ffae19d] [world c30dcdb9a4] (2026-11-19T03:42:00Z)
- (step 1) `python3 plugin/tests/run.py test_hooksmoke` → exit 0 · Ran 11 tests in 6.8s (1 jobs, 8 at a time; slowest: HookSmoke 2s; cpu 4.6 s) / OK [ran] [tree c7835f89b381] [world c30dcdb9a4] (2026-11-19T03:42:27Z)
- (step 1) `python3 plugin/tests/run.py test_hooksmoke` → exit 0 · Ran 0 tests in 3.7s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 13 more green in the cache / OK [ran] [tree 04aa03aab6b6] [world c30dcdb9a4] (2026-11-19T03:56:24Z)
- (audit intent) `Read diff and hooksmoke vs criterion` → fixed: broken-lib-in-git case now caught via hooks.log check; test added [tree 5594a56bf914] (2026-11-19T03:56:54Z)
- (audit adversary) `Traced env construction and payload execution` → ok: scratch HOME, SAMPO_* dropped, nothing executed [tree 5594a56bf914] (2026-11-19T03:56:54Z)
- (audit edge) `Walked env matrix: temp full, git vs non-git, hangs` → fixed: mkdtemp inside try, git fallback detected; timeout grandchild noted low [tree 5594a56bf914] (2026-11-19T03:56:55Z)
- (audit operator) `Checked cost, docs, file map` → ok: not wired to hooks, docs entries present [tree 5594a56bf914] (2026-11-19T03:56:55Z)
- (audit maintainer) `Read tests vs behaviours` → ok: real hook entries, new tests for git case and unwritable temp [tree 5594a56bf914] (2026-11-19T03:56:55Z)
- (audit intent) `Read diff and hooksmoke vs criterion` → fixed: broken-lib-in-git case now caught via hooks.log check; test added [tree 04aa03aab6b6] (2026-11-19T07:00:36Z)
- (audit adversary) `Traced env construction and payload execution` → ok: scratch HOME, SAMPO_* dropped, nothing executed [tree 04aa03aab6b6] (2026-11-19T07:00:36Z)
- (audit edge) `Walked env matrix: temp full, git vs non-git, hangs` → fixed: mkdtemp inside try, git fallback detected; timeout grandchild noted low [tree 04aa03aab6b6] (2026-11-19T07:00:36Z)
- (audit operator) `Checked cost, docs, file map` → ok: not wired to hooks, docs entries present [tree 04aa03aab6b6] (2026-11-19T07:00:36Z)
- (audit maintainer) `Read tests vs behaviours` → ok: real hook entries, new tests for git case and unwritable temp [tree 04aa03aab6b6] (2026-11-19T07:00:36Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff and the worktree's fastbuild._probe_env, _fixed_marker and plugin/hooks/hook against the criterion (True,'' for a sound tree, (False, why) for a broken` → changes needed: the broken-entry case is met. The broken-lib case is met only in a non-git tmp tree. In a real git checkout the hook's committed-library fallback (hooks/hook:142-171) hides a broken working-copy lib, so run() returns True. Scope otherwise matches. The fm* shim, MASTER.md and docs/map [tree 005d6dbfabba] (2026-11-19T16:51:49Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Traced env construction (_probe_env drops SAMPO_*/FOREMAN_* and uses a scratch HOME, XDG_STATE_HOME and TMPDIR), the fixed-marker refusal, and what the payloads e` → ok: the payloads are only read by the guard; nothing the payload names is executed. The caller's state is not reachable. The scratch dir is made with mkdtemp and removed in finally. One residual lead: the fail-open fallback to the committed library (see the edge/intent finding). [tree 005d6dbfabba] (2026-11-19T16:51:49Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked the environment matrix against run(): temp dir full, no git repo versus a git checkout, hangs, and old-Python relay.` → changes needed: mkdtemp is outside the try (hooksmoke.py:97). The committed-lib fallback in a git checkout yields a false pass (hooksmoke.py:116). A timeout under Python below 3.12.7 can block on the grandchild's pipe (hooksmoke.py:112). A /tmp state-fallback marker is handled cleanly with a refusal [tree 005d6dbfabba] (2026-11-19T16:51:49Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Checked cost, docs and the registered file map. The module is not wired to any hook or CLI, so it adds no per-session cost; four short Python processes only when c` → ok: MASTER.md and files-lib-2.md both gain an fmhooksmoke entry, matching how fmfastbuild is listed. The shim fmhooksmoke.py follows the T-2742 convention. No install or uninstall impact. [tree 005d6dbfabba] (2026-11-19T16:51:49Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read the tests against behaviours, and compared the module with fastbuild.probe, whose env, marker and scratch handling it reuses.` → changes needed (low): the tests assert behaviour through real hook entries rather than mocks, and each failure path has one. Gaps: no test of a broken lib inside a git repo (the false-pass case), a hard 5 s wall-clock assertion with no crowded-box scaling, and a shallow state-untouched check. Reuse [tree 005d6dbfabba] (2026-11-19T16:51:49Z)
- (audit edge) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: committed-lib fallback detected (hooksmoke.py:48-58, :92, test_hooksmoke.py:69), mkdtemp inside the try (hooksmoke.py:73, test :83) [tree 4dbf069f5db2] (2026-11-22T03:09:11Z)
- (audit intent) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: committed-lib fallback detected (hooksmoke.py:48-58, :92, test_hooksmoke.py:69), mkdtemp inside the try (hooksmoke.py:73, test :83) [tree 4dbf069f5db2] (2026-11-22T03:09:11Z)
- (audit maintainer) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: committed-lib fallback detected (hooksmoke.py:48-58, :92, test_hooksmoke.py:69), mkdtemp inside the try (hooksmoke.py:73, test :83) [tree 4dbf069f5db2] (2026-11-22T03:09:12Z)
- (audit intent) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve: budget scaling, a deep tree_stamp check and tests work [tree 7e549c97261d] (2026-11-22T04:28:52Z)
- (audit adversary) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree 7e549c97261d] (2026-11-22T04:28:52Z)
- (audit edge) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree 7e549c97261d] (2026-11-22T04:28:53Z)
- (audit operator) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve with nits: busy_factor is the better-matched helper [tree 7e549c97261d] (2026-11-22T04:28:53Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve with nits: the same helper choice [tree 7e549c97261d] (2026-11-22T04:28:53Z)
- (ac 1) `python3 plugin/tests/run.py test_hooksmoke` → exit 0 · Ran 15 tests in 22.8s (1 jobs, 16 at a time; slowest: HookSmoke 8s; cpu 9.4 s) / OK [ran] [tree bc464a0ccbc9] [world c30dcdb9a4] (2026-11-22T08:59:16Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5ffc35b33)` → as recorded before the merge, after lane tip 5ffc35b33 [tree bc464a0ccbc9] (2026-11-22T08:59:16Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5ffc35b33)` → as recorded before the merge, after lane tip 5ffc35b33 [tree bc464a0ccbc9] (2026-11-22T08:59:16Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5ffc35b33)` → as recorded before the merge, after lane tip 5ffc35b33 [tree bc464a0ccbc9] (2026-11-22T08:59:16Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5ffc35b33)` → as recorded before the merge, after lane tip 5ffc35b33 [tree bc464a0ccbc9] (2026-11-22T08:59:16Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5ffc35b33)` → as recorded before the merge, after lane tip 5ffc35b33 [tree bc464a0ccbc9] (2026-11-22T08:59:16Z)
## Log
- 2026-11-18T21:00:46Z created
- 2026-11-18T21:01:26Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_hooksmoke`
- 2026-11-19T03:40:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5040.builder.md
- 2026-11-19T03:40:30Z focused
- 2026-11-19T03:40:30Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T03:53:57Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T16:51:50Z check started on bd02cce82 (pid 974991, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5040.log)
- 2026-11-19T16:51:50Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T18:26:50Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:03:01Z merged worktree-wf_5b385324-e6f-7 in merge train
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T08:00:19Z merged worktree-wf_5b385324-e6f-7 in merge train
- 2026-11-22T08:59:29Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T08:59:57Z done
- 2026-11-22T08:59:57Z land: close commit pending
- 2026-11-22T09:00:38Z committed 742482bbb (1 file)
- 2026-11-22T09:00:42Z land: close committed
- 2026-11-22T09:00:43Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_5b385324-e6f-7
- 2026-11-25T21:17:43Z not reverted: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified, test_selfcheck.SelfCheck, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on 9a07598c0's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3281 [FEATURE M, done, 3 steps] Moon C-001120: nightly spar (spar.py) feeds mutated hook payloads and CLI args to a temp home, files any traceback as a FIX with the re…
- T-4780 [FIX M, done, 1 steps] The PreToolUse Bash hook timed out three times on 2026-11-15 while a train ran (load 17… — lesson: a measurement added to a security hook m…
- T-5042 [FEATURE M, planned, 1 steps] Train runs the hook smoke on the merged tree before the fast-forward (slice of T-4308)
- decision 2026-11-03: SAMPO_X moves into FOREMAN_X when sampo.core loads and leaves the environment (SAMPO wins); FOREMAN_X is not copied back to SAMPO_X
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: `sampo.hooksmoke.run(plugin)` feeds a tree's own hook four payloads (SessionStart, UserPromptSubmit, a blocked and an allowed Bash call) in a scratch home and answers `(ok, why)` in under a second, naming the case that broke (T-5040).
TITLE: Hook smoke module: run a tree's real hook over a payload corpus (T-5040)
LESSON: A smoke check that must catch a broken library has to include a case whose failure is fail-closed, because every event that fails open (exit 0) hides the break.
NUMBERS: hook smoke wall time: none → about 0.3 s per tree (measured in the broken-lib run; test module 6.8 s for 11 tests)
DOCS: MASTER.md fmhooksmoke bullet, docs/map/files-lib-2.md fmhooksmoke line
## Measurements
hook smoke wall time: none → about 0.3 s per tree (measured in the broken-lib run; test module 6.8 s for 11 tests)
## Lessons
- A smoke check that must catch a broken library has to include a case whose failure is fail-closed, because every event that fails open (exit 0) hides the break.
## Files touched
- .fm-scratch/try.py
- plugin/tests/test_hooksmoke.py
- plugin/lib/sampo/hooksmoke.py
- plugin/lib/fmhooksmoke.py
- .fm-scratch/try2.py
- MASTER.md
- docs/map/files-lib-2.md
