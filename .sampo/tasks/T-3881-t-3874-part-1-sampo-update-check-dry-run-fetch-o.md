---
id: T-3881
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T07:00:05Z
updated: 2026-11-23T08:57:11Z
inferred_deps: [T-3874]
inferred_why: T-3874: named in its request
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T21:02:12Z
plan0_scope: []
reviewed_tip: dcec487c98403ceff64e7a02794c2cf4b6645f89
lane_stop: merged 2026-11-21T21:02:59Z
verified: strong
unproven: [docs]
---
# T-3874 part 1: sampo update [--check] [--dry-run]: fetch origin, refuse a dirty tree or…
## Raw request
> T-3874 part 1: sampo update [--check] [--dry-run]: fetch origin, refuse a dirty tree or a non-release branch with one line saying why (a dev checkout like foreman/build updates by its own merges), fast-forward, run every migration the new version needs (sampo migrate plugins and home, each with its backups and --undo, automatic from a foreman install), rebuild or verify plugin/native/sampo-fast with its sha256 so the fast path never silently drops out, and report in a few styled lines what changed (version, migrations, what a running session must do). Recon: research/T-3874-recon.md
## Interpretation
Reading 1 (chosen): new module plugin/lib/sampo/update.py plus verb sampo update [--check|--dry-run|--undo]: git fetch, refuse dirty tree / non-release branch / diverged history / no network with one line each, fast-forward, run pluginmove.migrate and homemove.migrate only when their dry runs find work, verify fastbuild.status (sampo-fast sum matches, else say the Python fallback stays), print a few styled lines, undo restores the old commit. Reading 2 (ruled out): updating Claude Code or other publishers plugins, because the request scopes it to Sampo own install; auto-run (T-3882) and install.sh rework (T-3883) are separate tasks.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo update --check names the commits and migrations it would apply and refuses a dirty tree, a non-release branch or a diverged history with one line each — verify with `nice -n 10 python3 plugin/tests/run.py test_update`
- [x] sampo update fast-forwards a fixture clone, runs the plugin and home migrations only when their dry runs find work, keeps sampo-fast's sum matching, and sampo update --undo restores the old commit — verify with `nice -n 10 python3 plugin/tests/run.py test_update`
## Non-goals
## Approach (options → choice → why)
1) use what exists: call migrate modules from a new update.py with git via subprocess. likely outcome: one tested path reused by T-3882/T-3883; fails if cargo is missing (then only verify the sum and say fallback stays). 2) do less: document git pull in README. likely outcome: nothing automatic; fails if user wants self-update. 3) run install.sh as the updater. likely outcome: one path; fails if install.sh is interactive and T-3883 reworks it. Choice 1 (85%): tested module on fixture origin and clone, no guard edits.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, docs/map/files-lib-4.md, docs/map/files-lib-2.md, plugin/lib/sampo/core.py; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] failing tests on a fixture origin and clone
2. [x] the update module and verb, styled output, ledger event
3. [x] docs (README update section, INSTALL.md, MASTER.md), gates, audits
## Resume here
<!-- auto -->
- 2026-11-18T21:29:14Z step 1/3: failing tests on a fixture origin and clone
- git: worktree-wf_98e63a56-a0c-7; 4 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/fmupdate.py, plugin/lib/sampo/update.py, plugin/tests/test_update.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/tests/test_update.py
## Docs impact
MASTER.md, docs/map/files-lib-4.md, README.md (Update bullet), INSTALL.md (update paragraph)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_update --deadline 500` → exit 0 · Ran 11 tests in 10.5s (4 jobs, 8 at a time; slowest: Check 1s, LibSources 1s, Undo 1s; cpu 6.6 s); 16 more green in the cache / OK [ran] [tree 4d0ab7e7e343] [world c30dcdb9a4] (2026-11-18T21:30:39Z)
- (step 2) `python3 plugin/tests/run.py test_update --deadline 500` → exit 0 · Ran 3 tests in 3.9s (2 jobs, 8 at a time; slowest: LibSources 1s, Extract 0s; cpu 2.9 s); 24 more green in the cache / OK [ran] [tree 4d0ab7e7e343] [world c30dcdb9a4] (2026-11-18T21:30:45Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_update` → exit 0 · Ran 3 tests in 22.5s (2 jobs, 8 at a time; slowest: LibSources 5s, Extract 1s; cpu 4.6 s; waited 6 s of 23 s wall for a slot (25%), 6 s summed over jobs); 24 more green in the cache / OK [ran] [tree 9f2fe1f21ab4] [world c30dcdb9a4] (2026-11-18T22:08:31Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_update` → exit 0 · Ran 3 tests in 16.7s (3 jobs, 8 at a time; slowest: LibSources.test_update_reports_changes_and_rm_and_failed_adds_leave_nothing 2s, LibSources.test_update_names_a_licence_class_change_and_failed_defaults_exit_nonzero 1s, Extract 1s; cpu 4.5 s); 24 more green in the cache / OK [ran] [tree 9f2fe1f21ab4] [world c30dcdb9a4] (2026-11-18T22:08:50Z)
- (step 3) `python3 plugin/tests/run.py test_docs.ReadmeShape test_docs.MasterShape test_docs.MapShards` → exit 0 · Ran 4 tests in 11.9s (1 jobs, 8 at a time; slowest: MapShards 0s; cpu 5.6 s); 4 more green in the cache / OK [ran] [tree 9f2fe1f21ab4] [world c30dcdb9a4] (2026-11-18T22:09:06Z)
- (step 2) `python3 plugin/tests/run.py test_update` → exit 0 · Ran 10 tests in 25.7s (3 jobs, 8 at a time; slowest: Apply 2s, LibSources 1s, Extract 0s; cpu 7.5 s); 22 more green in the cache / OK [ran] [tree 988427eb2a80] [world c30dcdb9a4] (2026-11-18T22:34:55Z)
- (audit intent) `Read request and both criteria against update.py, the diff, and the homemove/pluginmove/fastbuild APIs` → fixed: half-applied update retried on current, --repo restricted to a Sampo repo; core asks built (fetch, refusals, ff, probes, repair, undo, report) [tree 5594a56bf914] (2026-11-18T22:35:54Z)
- (audit adversary) `Traced origin-controlled text (commit subjects, version, git stderr) to the terminal sink; checked env, refspec and merge path for injection` → held: ff merge uses a sha, GIT_* env filtered, no shell; fixed: origin text now passes c.plain(), non-Sampo repo refused (tests for ESC/OSC bytes and enclosing repos) [tree 5594a56bf914] (2026-11-18T22:35:54Z)
- (audit edge) `Walked no-TTY, missing git, detached HEAD, non-main, lock, killed-mid-update, corrupt record, failed ff` → fixed: current retries pending migrations, failed ff keeps earlier record, migration ImportError reported as skipped; rest handled and tested [tree 5594a56bf914] (2026-11-18T22:35:55Z)
- (audit operator) `Compared install.sh, README, INSTALL.md, MASTER.md and docs/map against the code; checked sampo-fast is gitignored` → ok: docs and code agree; note first update renames the home to sampo, shown by --check [tree 5594a56bf914] (2026-11-18T22:35:56Z)
- (audit maintainer) `Read test_update.py against behaviours; compared to homemove/pluginmove style` → fixed: tests added for ImportError, failed-ff record, ESC subjects, non-Sampo repo; low: no real sha-mismatch test [tree 5594a56bf914] (2026-11-18T22:35:56Z)
- (audit intent) `the task's criteria, unchanged by the repair` → met: the repair touches only what train 5's gate named; the lane's own change is as accepted before [tree c1012aa9a4b7] (2026-11-19T07:22:14Z)
- (audit edge) `train 5 left-out repair: trunk merged, the train's failing classes rerun in the lane` → trial merge: LeftOut red on update.py:49's silent 300-char cut; now c.fit with a visible mark, test first; 477 tests OK [tree c1012aa9a4b7] (2026-11-19T07:22:15Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane), not the trunk merge` → the cut still strips control and escape bytes from origin's text (c.plain) before fitting it [tree c1012aa9a4b7] (2026-11-19T07:22:15Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the request and both criteria against update.py in the lane worktree, the diff, and the homemove/pluginmove/fastbuild APIs the update ca` → changes needed. The core asks are built (fetch, refusals, ff, probes, repair, undo, styled report). Gaps: a half-applied update is reported 'up to date' and its migrations are never retried (finding 1). The --check migration list comes from the old code (finding 8). --repo is unrequested and is not [tree a3a97b7324d9] (2026-11-19T16:53:13Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Traced origin-controlled data (commit subjects, plugin.json version, git stderr) to the terminal sink, and the env, refspec and merge path` → changes needed. Origin text reaches the terminal raw (finding 3). The ff merge uses a sha, so there is no ref TOCTOU, and the GIT_* env is filtered. The git subprocess has no shell. --repo and the default root can point at a non-Sampo repo (finding 5). [tree a3a97b7324d9] (2026-11-19T16:53:14Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked the no-TTY, missing-git, detached HEAD, non-main branch, lock, killed-mid-update, corrupt-record and failed-ff cases through _local, _pl` → changes needed. A kill or Ctrl-C after the merge leaves record 'updating' and later runs say 'current' (finding 1). A failed ff clobbers the earlier record (finding 4). An import-time failure of a migration is a raw traceback (finding 2). Detached HEAD, a dirty tree, a diverged history, a lock held, [tree a3a97b7324d9] (2026-11-19T16:53:14Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Compared install.sh, README, INSTALL.md, MASTER.md and docs/map against the code. Checked that sampo-fast is gitignored (.gitignore:18-22)` → ok with notes. Docs and code agree: install.sh also pulls --ff-only on main, the file map entry matches the code, and the fmupdate shim follows the T-2742 convention. Notes: the first `sampo update` on any ~/.claude/foreman install renames the home to sampo. That is what the request asks for ('autom [tree a3a97b7324d9] (2026-11-19T16:53:14Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read test_update.py (40+ tests) against behaviours. Compared to neighbours homemove/pluginmove for style and helpers.` → changes needed (low). Tests use a real fixture origin and clone, and the home move test is real. Untested: ImportError or stale-core migration, failed-ff record handling, the fetch timeout, a real sha mismatch (finding 7). Public functions have no type hints (matching homemove, but against the stack [tree a3a97b7324d9] (2026-11-19T16:53:14Z)
- (audit adversary) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: stuck updating record, import failure, origin text, failed-ff record and non-Sampo repo fixed with tests (update.py, test_update.py); open LOW: no fetch-timeout or sha-mismatch test [tree 3616760119c3] (2026-11-22T03:11:46Z)
- (audit edge) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: stuck updating record, import failure, origin text, failed-ff record and non-Sampo repo fixed with tests (update.py, test_update.py); open LOW: no fetch-timeout or sha-mismatch test [tree 3616760119c3] (2026-11-22T03:11:46Z)
- (audit intent) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: stuck updating record, import failure, origin text, failed-ff record and non-Sampo repo fixed with tests (update.py, test_update.py); open LOW: no fetch-timeout or sha-mismatch test [tree 3616760119c3] (2026-11-22T03:11:47Z)
- (audit maintainer) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: stuck updating record, import failure, origin text, failed-ff record and non-Sampo repo fixed with tests (update.py, test_update.py); open LOW: no fetch-timeout or sha-mismatch test [tree 3616760119c3] (2026-11-22T03:11:48Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_update` → exit 0 · Ran 33 tests in 21.3s (9 jobs, 16 at a time; slowest: Apply 3s, ReviewFixes 2s, Refusals 2s; cpu 13.7 s; waited 11 s of 21 s wall for a slot (50%), 50 s summed over jobs) / OK [ran] [tree 8d6088ac117c] [world c30dcdb9a4] (2026-11-22T04:09:54Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_update` → exit 0 · Ran 33 tests in 21.3s (9 jobs, 16 at a time; slowest: Apply 3s, ReviewFixes 2s, Refusals 2s; cpu 13.7 s; waited 11 s of 21 s wall for a slot (50%), 50 s summed over jobs) / OK [ran] [tree 8d6088ac117c] [world c30dcdb9a4] (2026-11-22T04:09:54Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 8d6088ac117c] [world c30dcdb9a4] (2026-11-22T04:09:54Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dcec487c9)` → as recorded before the merge, after lane tip dcec487c9 [tree 8d6088ac117c] (2026-11-22T04:09:54Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dcec487c9)` → as recorded before the merge, after lane tip dcec487c9 [tree 8d6088ac117c] (2026-11-22T04:09:54Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dcec487c9)` → as recorded before the merge, after lane tip dcec487c9 [tree 8d6088ac117c] (2026-11-22T04:09:54Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dcec487c9)` → as recorded before the merge, after lane tip dcec487c9 [tree 8d6088ac117c] (2026-11-22T04:09:54Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dcec487c9)` → as recorded before the merge, after lane tip dcec487c9 [tree 8d6088ac117c] (2026-11-22T04:09:54Z)
## Log
- 2026-11-08T07:00:05Z created
- 2026-11-08T07:00:46Z planned: it has criteria and steps
- 2026-11-18T21:01:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3881.builder.md
- 2026-11-18T21:02:12Z focused
- 2026-11-18T21:02:12Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T22:19:15Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T07:16:56Z focused
- 2026-11-19T16:53:15Z check started on dcec487c9 (pid 1023245, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3881.log)
- 2026-11-19T16:53:17Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T22:35:04Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:02:59Z merged worktree-wf_98e63a56-a0c-7 in merge train
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T04:10:03Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T04:10:29Z done
- 2026-11-22T04:10:39Z committed 082fe86fe (1 file)
- 2026-11-22T04:10:45Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_98e63a56-a0c-7
- 2026-11-23T08:57:11Z not reverted: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified, test_suite_hygiene.SuiteHygiene already fail on 92aa42e7d's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-3874-recon: Sampo has no self-update. Updating is manual: `git pull` in the repo, or rerunning `install.sh`, which does a `--ff-only` pull. Only `sampo migrat…
- T-3608 [SECURITY M, done, 1 steps] SECURITY: sampo-fast installer for slice 2 of T-3571: scrubbed env (no… — lesson: A probe that compares a fast path with the reference…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-11-13: [confidence: 90%] Snapshot before a one-way step: failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading…
## Close fields
CHANGELOG: `sampo update [--check] [--dry-run] [--undo]` fetches origin, refuses a dirty tree, a non-release branch or diverged history with one line each, fast-forwards, runs the plugin and home migrations only when their dry runs find work, re-checks sampo-fast's sum, and `--undo` puts the old commit and its migrations back (T-3881).
TITLE: sampo update: fetch, fast-forward, migrate only when needed, undo (T-3881)
LESSON: A fixture helper that makes its own `tmp/app` collides with a base test class that already made one, so name fixture dirs distinctively and surface git's stderr in setUp.
NUMBERS: none: a new verb, with no metric to move.
DOCS: MASTER.md, docs/map/files-lib-4.md, README.md (Update bullet), INSTALL.md (update paragraph)
## Measurements
none: a new verb, with no metric to move.
## Lessons
- A fixture helper that makes its own `tmp/app` collides with a base test class that already made one, so name fixture dirs distinctively and surface git's stderr in setUp.
## Files touched
- plugin/tests/test_update.py
- plugin/lib/sampo/update.py
- plugin/lib/fmupdate.py
- plugin/lib/sampo/cli.py
- README.md
- MASTER.md
- docs/map/files-lib-4.md
- INSTALL.md
