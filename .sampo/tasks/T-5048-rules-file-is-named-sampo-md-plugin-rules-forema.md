---
id: T-5048
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T21:02:04Z
updated: 2026-11-25T22:25:06Z
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T00:20:34Z
plan0_scope: []
reviewed_tip: 3b007c8dffad7d9303d3c93d87ef14db5c96d252
lane_stop: merged 2026-11-21T21:03:01Z
verified: strong
unproven: [docs]
---
# Rules file is named sampo.md: plugin/rules/foreman.md moves to sampo.md, every reader takes one name, foreman.md stays a link (slice of T-4334)
## Raw request
> Rules file is named sampo.md: plugin/rules/foreman.md moves to sampo.md, every reader takes one name, foreman.md stays a link (slice of T-4334)
## Interpretation
Reading 1 (chosen): the in-repo rules file takes its Sampo name sampo.md, with foreman.md kept as a symlink so every old reader, the user home link and the guard keep working; one helper names it. Reading 2 (ruled out): rename mods/foreman-ui too or move the home folder, because migrate home already moves the home and the mod rename touches other readers and is a separate slice.
## Assumptions (confidence)
## Acceptance criteria
- [x] plugin/rules/sampo.md is the file, plugin/rules/foreman.md is a symlink to it, fmguard core paths, doctor, setup, hooks, cost, recall, agents, rune, release, lanes read the sampo.md name and still protect both names as core, and the rename scan baseline does not rise — verify with `nice -n 10 python3 plugin/tests/run.py test_rules_name`
## Non-goals
## Approach (options → choice → why)
1) use what exists: grep-replace the string in each reader. likely outcome: 20 edits, drift again; fails if: a reader is missed and the guard stops protecting the new name. 2) do less: only add the symlink and rename nothing. fails if: the rename scan and the goal (old name gone) are not met. 3) one constant (RULES_FILE in the shared constants module) used by every reader, file moved with git mv, foreman.md left as a symlink, guard core sets list both names. likely outcome: one place to change, tested. fails if: a git checkout lacks symlinks (then doctor reports it). Choice 3 (85%): single source of the name, both names guarded.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, docs/map/files-lib-4.md, plugin/lib/sampo/core.py, docs/map/files-lib-2.md; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] failing tests: a helper returns the rules path; guard core set holds both names; doctor/setup link resolves
2. [x] git mv the file, add the symlink, switch every reader to one constant
3. [x] docs, CHANGELOG, MASTER.md, adversary lens on the guard edit
## Resume here
<!-- auto -->
- 2026-11-19T00:24:31Z step 1/3: failing tests: a helper returns the rules path; guard core set holds both names; doctor/setup link resolves
- git: worktree-wf_98e63a56-a0c-46; 27 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/agents.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/docs.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/night.py
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/setup.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/release.py, plugin/lib/sampo/night.py, plugin/lib/sampo/agents.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/docs.py
## Docs impact
MASTER.md, docs/map/files-1.md, docs/map/files-lib-4.md, plugin/README.md, plugin/skills/improve/SKILL.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_rules_name` → ✗ exit 1 · Ran 11 tests in 4.6s (5 jobs, 8 at a time; slowest: RenameScan 1s, OneName 0s, GuardCore 0s; cpu 4.7 s) / FAILED (4 classes: test_rules_name.Links, test_rules_name.OneName, test_rules_name.TheFile, test_rules_name.GuardCore) [ran] [tree 76acd348902d] [world c30dcdb9a4] (2026-11-19T00:21:57Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_rules_name` → exit 0 · Ran 6 tests in 7.5s (2 jobs, 8 at a time; slowest: RenameScan 2s, Links 0s; cpu 4.1 s); 5 more green in the cache / OK [ran] [tree 382362010415] [world c30dcdb9a4] (2026-11-19T00:26:12Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv --deadline 570` → exit 0 · Ran 450 tests in 88.5s (207 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 35s, Outward.test_schedulers_and_guarded_tools_defer 25s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 24s; cpu 373.1 s; waited 80 s of 89 s wall for a slot (90%), 193 s summed over jobs; left free slots to others: a priority run 6 s of 89 s wall); 334 more green in the cache / OK [ran] [tree f35fb32ebc04] [world c30dcdb9a4] (2026-11-19T00:49:00Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_rules_name` → exit 0 · Ran 7 tests in 3.6s (3 jobs, 8 at a time; slowest: RenameScan 1s, GuardCore 0s, Links 0s; cpu 3.5 s); 4 more green in the cache / OK [ran] [tree f35fb32ebc04] [world c30dcdb9a4] (2026-11-19T00:49:06Z)
- (step 1) `python3 plugin/tests/run.py test_rules_name test_doctor` → exit 0 · Ran 40 tests in 25.0s (31 jobs, 8 at a time; slowest: LockProbe 5s, Fits 5s, Probes 1s; cpu 21.3 s; waited 11 s of 25 s wall for a slot (42%), 68 s summed over jobs; left free slots to others: a priority run 2 s of 25 s wall); 154 more green in the cache / OK [ran] [tree ab29083a21e6] [world c30dcdb9a4] (2026-11-19T00:53:38Z)
- (audit intent) `Compared the diff against the acceptance criteria; checked sampo.md is byte-identical to the old foreman.md, foreman.md is a symlink, and each reader goes through c.rules_path or c.RULES_NAMES; read test_rules_name.py` → Met. sampo.md is the file, foreman.md stays a link, every reader takes the one name; fmguard pair held equal to core.RULES_NAMES by a test [tree 5594a56bf914] (2026-11-19T00:54:20Z)
- (audit adversary) `Traced fmguard.RULES_PATHS through _is_core, _standing_covers and _protected_roots for both names; tried bypasses via the symlink, a dangling link, realpath and cd-relative paths; checked evolve.py refuses non-plain files` → No bypass found, both names stay core; only gap is test depth (cd-relative cases cover foreman.md only), low [tree 5594a56bf914] (2026-11-19T00:54:21Z)
- (audit edge) `Walked the doctor/setup round trip, the old-base fallback in core.rules_path, core.symlinks=false text stubs and legacy user links` → Found a legacy link through a text stub gave FAIL with no hint; fixed in doctor.check_rules_symlink (WARN plus run sampo setup) with a test, commit 48fecc58c [tree 5594a56bf914] (2026-11-19T00:54:21Z)
- (audit operator) `Checked what fresh install and upgrade do to the user rules link; multiplied cost: no new hook, loop or schedule, always-on rules size unchanged (byte-identical file)` → Fine, no cost or usage change; docs lag slightly (low) [tree 5594a56bf914] (2026-11-19T00:54:22Z)
- (audit maintainer) `Read test_rules_name.py and the changed lines in cost.py and rune.py` → Good; OneName scan stops old literals returning; minor gaps (night.py mapping untested, long cost.py line) low [tree 5594a56bf914] (2026-11-19T00:54:22Z)
- (audit intent) `review MEDIUM fix cefec53e6: _link_state returns stale for a link to the plugin's text-stub foreman.md; install repoints it` → met: test_setup stub and foreign tests red before (refused), green after; 34 tests OK [tree 01a4c8db3122] (2026-11-19T07:27:06Z)
- (audit edge) `install twice; --dry-run` → ok: the second install keeps the link on sampo.md; the dry run names the repair and changes nothing [tree 01a4c8db3122] (2026-11-19T07:27:06Z)
- (audit adversary) `a link to someone else's file with the same text; a regular file at the link path; a stub that is itself a symlink` → ok: all refused and left in place; stale needs a non-symlink file inside the plugin [tree 01a4c8db3122] (2026-11-19T07:27:06Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Compared the diff against the acceptance criteria. Checked that plugin/rules/sampo.md is byte-identical to the old foreman.md (blob 814008f2b), that foreman.md is a` → Met. sampo.md is the file, foreman.md stays a link, and every reader takes the one name. fmguard keeps its own pair, held equal to core.RULES_NAMES by a test (one of the builder's flagged weak spots). Docs lag slightly, and the rename scan baseline looked unchanged but I did not run it. [tree 2fad40612800] (2026-11-19T16:51:52Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Traced fmguard.RULES_PATHS through _is_core, _standing_covers and _protected_roots for both names. Looked for bypasses through the symlink, a dangling link, realp` → No bypass found for either name, so both stay core. Only gap is test depth: the cd-relative evasion tests cover foreman.md only. [tree 2fad40612800] (2026-11-19T16:51:52Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked the doctor/setup round trip and the old-base fallback in core.rules_path (sampo.md absent and foreman.md a regular file). Reasoned about a checkout with core.sy` → Changes needed, but medium at most. A legacy user link through a stub foreman.md gets FAIL with no remedy hint, because the stub WARN fires only on a benign case. Old-name ablation ledger entries are mapped in night.py but not tested. [tree 2fad40612800] (2026-11-19T16:51:52Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Checked what a fresh install and an upgrade do to ~/.claude/rules/foreman.md (setup.py:50), and compared that to MASTER.md, files-1.md, plugin/README.md and SAMPO.` → Fine. No cost or usage change. Docs say the link goes through plugin/rules/foreman.md while a new install links directly to sampo.md, and SAMPO.md:112 is stale. Whether a CHANGELOG line is required was not verified. [tree 2fad40612800] (2026-11-19T16:51:52Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read the new test_rules_name.py (TheFile, OneName, GuardCore, Links, RenameScan) and compared the touched tests. Looked at readability of the changed lines in co` → Good overall: the OneName scan stops old literals from coming back, and the fmguard pair is held equal to core.RULES_NAMES. Minor gaps are the untested night.py mapping, no sampo.md case in test_cost.py or the cd-relative tests, a missing space in rune._lean, and the long cost.py:153 line. Not run: [tree 2fad40612800] (2026-11-19T16:51:52Z)
- `nice -n 10 python3 plugin/tests/run.py test_rules_name` → ✗ exit 1 · Ran 12 tests in 18.4s (5 jobs, 16 at a time; slowest: RenameScan 2s, OneName 0s, TheFile 0s; cpu 12.3 s) / FAILED (4 classes: test_rules_name.TheFile, test_rules_name.OneName, test_rules_name.GuardCore, test_rules_name.Links) (start tree + this task's tests) [ran] [tree c157f5a4edca] [world c30dcdb9a4] (2026-11-22T03:19:08Z)
- `nice -n 10 python3 plugin/tests/run.py test_rules_name` → exit 0 · Ran 6 tests in 9.8s (4 jobs, 16 at a time; slowest: RenameScan 2s, OneName 0s, GuardCore 0s; cpu 8.6 s); 6 more green in the cache / OK [ran] [tree c157f5a4edca] [world c30dcdb9a4] (2026-11-22T03:19:08Z)
- `nice -n 10 python3 plugin/tests/run.py test_rules_name` → ✗ exit 1 · Ran 12 tests in 18.6s (5 jobs, 16 at a time; slowest: RenameScan 2s, OneName 0s, Links 0s; cpu 12.8 s) / FAILED (4 classes: test_rules_name.OneName, test_rules_name.GuardCore, test_rules_name.TheFile, test_rules_name.Links) (start tree + this task's tests) [ran] [tree 8d6088ac117c] [world c30dcdb9a4] (2026-11-22T04:10:02Z)
- `nice -n 10 python3 plugin/tests/run.py test_rules_name` → exit 0 · Ran 12 tests in 28.3s (5 jobs, 16 at a time; slowest: RenameScan 2s, OneName 1s, GuardCore 0s; cpu 9.8 s; waited 8 s of 28 s wall for a slot (28%), 16 s summed over jobs) / OK [ran] [tree 8d6088ac117c] [world c30dcdb9a4] (2026-11-22T04:10:02Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_rules_name` → exit 0 · Ran 3 tests in 11.4s (2 jobs, 16 at a time; slowest: RenameScan 2s, OneName 1s; cpu 8.9 s); 9 more green in the cache / OK [ran] [tree d80f921d3279] [world c30dcdb9a4] (2026-11-22T05:31:12Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree d80f921d3279] [world c30dcdb9a4] (2026-11-22T05:31:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3b007c8df)` → as recorded before the merge, after lane tip 3b007c8df [tree d80f921d3279] (2026-11-22T05:31:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3b007c8df)` → as recorded before the merge, after lane tip 3b007c8df [tree d80f921d3279] (2026-11-22T05:31:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3b007c8df)` → as recorded before the merge, after lane tip 3b007c8df [tree d80f921d3279] (2026-11-22T05:31:12Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3b007c8df)` → as recorded before the merge, after lane tip 3b007c8df [tree d80f921d3279] (2026-11-22T05:31:12Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3b007c8df)` → as recorded before the merge, after lane tip 3b007c8df [tree d80f921d3279] (2026-11-22T05:31:12Z)
## Log
- 2026-11-18T21:02:04Z created
- 2026-11-18T21:02:43Z criterion 1 verify: `placeholder` → `nice -n 10 python3 plugin/tests/run.py test_rules_name`
- 2026-11-19T00:15:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5048.builder.md
- 2026-11-19T00:20:34Z focused
- 2026-11-19T00:20:34Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T00:49:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T07:07:10Z focused
- 2026-11-19T16:51:53Z check started on 3b007c8df (pid 975970, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5048.log)
- 2026-11-19T16:51:53Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T21:51:15Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:03:01Z merged worktree-wf_98e63a56-a0c-46 in merge train
- 2026-11-21T21:17:54Z land: close refused: T-5048 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/louhi.py, plugin/lib/sampo/rune.py are listed in .fmproved: no red→green proof: sampo task prove T-5048 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5048 --run "<test cmd>", both times), or say why there is none (sampo… @ 80eb0430ec1a 3b007c8df 5655358fee6c
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:10:57Z land: close refused: T-5048 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/louhi.py, plugin/lib/sampo/rune.py are listed in .fmproved: no red→green proof: sampo task prove T-5048 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5048 --run "<test cmd>", both times), or say why there is none (sampo… @ 80eb0430ec1a 3b007c8df c17377dad809
- 2026-11-22T02:47:20Z land: close refused: T-5048 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/louhi.py, plugin/lib/sampo/rune.py are listed in .fmproved: no red→green proof: sampo task prove T-5048 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5048 --run "<test cmd>", both times), or say why there is none (sampo… @ 80eb0430ec1a 3b007c8df 022bffa543a5
- 2026-11-22T05:31:36Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T05:31:55Z done
- 2026-11-22T05:32:09Z committed 54afd99ee (1 file)
- 2026-11-22T05:32:15Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_98e63a56-a0c-46
- 2026-11-25T22:24:55Z not reverted for test_run.EnvClassified: already fail on c30d55e1b's first parent (trunk-red)
- 2026-11-25T22:25:06Z settled: test_docs.PluginFiles pass on 61cb7ebf6; the revert of c30d55e1b did not apply and none is needed (fixed forward)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- T-3854 [FEATURE L, planned, 4 steps] Sampo's folders drop the Foreman name: mods/foreman-ui becomes mods/sampo-ui, plugin/rules/foreman.md sampo.md, the home ~/.claude/f…
- decision 2026-11-03: [cites: user steer: read SAMPO.md (RENAME, NOW)] [check: python3 plugin/tests/run.py test_rename_scan] Rename Foreman to Sampo per SAMPO.md: aliases…
## Close fields
CHANGELOG: The always-on rules file is now `plugin/rules/sampo.md` with `plugin/rules/foreman.md` kept as a symlink to it, every reader takes the name from one constant, and the guard protects both names as core (T-5048).
TITLE: The rules file is plugin/rules/sampo.md, foreman.md stays a symlink, one constant names it (T-5048)
LESSON: When renaming a file that installs link to, keep the old name as a symlink and route every reader through one helper. Add a test that no reader spells the old name, and keep the guard's stdlib-only copy of the names in step with a test.
NUMBERS: none: a rename; the rules text is unchanged at 6127 bytes and the rename-scan baseline stays 16 (`test_rules_name` RenameScan)
DOCS: MASTER.md, docs/map/files-1.md, docs/map/files-lib-4.md, plugin/README.md, plugin/skills/improve/SKILL.md
## Measurements
none: a rename; the rules text is unchanged at 6127 bytes and the rename-scan baseline stays 16 (`test_rules_name` RenameScan)
## Lessons
- When renaming a file that installs link to, keep the old name as a symlink and route every reader through one helper. Add a test that no reader spells the old name, and keep the guard's stdlib-only copy of the names in step with a test.
## Plan gaps
- failed first: step 1 failing tests: a helper returns the rules path; guard core set holds both names; doctor/setup link …
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_rules_name.py
- plugin/lib/fmguard.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/setup.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/recall.py
- plugin/lib/sampo/agents.py
- plugin/lib/sampo/rune.py
- plugin/lib/sampo/selfgate.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/docs.py
- plugin/tests/e2e/sync_evals.py
- plugin/tests/test_docs.py
- plugin/tests/test_docexamples.py
- plugin/tests/test_urge_is_no_task.py
- plugin/tests/test_rules_headroom.py
- plugin/tests/test_doctor.py
- plugin/tests/test_setup.py
- plugin/tests/test_guard.py
- plugin/tests/test_guard_evasions.py
- plugin/tests/test_lanes.py
- plugin/tests/test_genesis.py
- plugin/tests/test_ship.py
- plugin/tests/test_hooks.py
- plugin/tests/test_recall.py
