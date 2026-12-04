---
id: T-5060
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-19T04:08:59Z
updated: 2026-11-22T02:12:53Z
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (760) held on the first finish 95% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-19T04:10:29Z
rival_split: true
builder_model: haiku
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T04:11:30Z
plan0_scope: []
builder_returned: 2026-11-19T04:56:42Z
lane_stop: merged 2026-11-19T12:23:33Z
lane_verified: bede0a354f32e52809331562effea3a01d8bf9c4
verified: strong
unproven: [docs, tui-unshot]
---
# Home and project slug resolve through one helper that reads sampo first, foreman second, and pins the slug across the move (slice of T-3854)
## Raw request
> Home and project slug resolve through one helper that reads sampo first, foreman second, and pins the slug across the move (slice of T-3854)
## Interpretation
Reading 1 (chosen): core.py resolves the home as ~/.claude/sampo first and ~/.claude/foreman second (foreman_home, state_fallbacks, the lanes cargo base), and slug_for keeps a project slug stable across a moved root through an alias record written when the root moves, so a checkout at the new path keeps its tasks, state, units and lanes. Reading 2 (ruled out): change slug_for to hash something path-independent (the repo first commit) for every project, because that re-slugs every existing project at once and orphans all their state, while the alias touches only a moved root. Not homemove.py (T-5061), not settings.py (T-5059).
## Assumptions (confidence)
## Acceptance criteria
- [x] core home helper returns ~/.claude/sampo when it exists else ~/.claude/foreman; a project whose root moved keeps its old slug via a slug-alias record; FOREMAN_HOME still honored — verify with `nice -n 10 python3 plugin/tests/run.py test_home_slug`
## Non-goals
## Approach (options → choice → why)
1) use what exists: foreman_home and state_fallbacks read ~/.claude/sampo then ~/.claude/foreman; slug_for checks an alias record (written when a root moves, under the home) mapping the new root to its old slug before hashing. likely outcome: a moved checkout keeps its slug, state, units and lanes; nothing else changes. 2) do less: hash something path-independent (the first commit). fails if: every existing project gets a new slug at once and its state is orphaned. 3) copy state to the new slug on move. fails if: a run in flight writes under the old slug and state splits. Choice 1 (75%): only a moved root is touched and every other slug stays as it is.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests: home both names, slug pinned after root change
2. [x] core.foreman_home/state_fallbacks/slug_for with alias file, lanes cargo base follows
## Resume here
<!-- auto -->
- 2026-11-19T04:36:36Z steps 2/2 done
- git: worktree-agent-a163269f59a7f0255; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/core.py, docs/map/files-lib-6.md
## Docs impact
docs/map/ops-1.md, docs/map/files-lib-6.md
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_home_slug` → exit 0 · Ran 19 tests in 20.8s (2 jobs, 8 at a time; slowest: SlugPinned 0s, HomeNames 0s; cpu 7.2 s) / OK [ran] [tree 99b94b2e28af] [world c30dcdb9a4] (2026-11-19T04:16:09Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_home_slug` → exit 0 · Ran 19 tests in 20.8s (2 jobs, 8 at a time; slowest: SlugPinned 0s, HomeNames 0s; cpu 7.2 s) / OK [ran] [tree 99b94b2e28af] [world c30dcdb9a4] (2026-11-19T04:16:09Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_home_slug test_core test_rename_env` → exit 0 · Ran 195 tests in 50.3s (37 jobs, 8 at a time; slowest: ConfidenceRoutes 6s, Migrate 4s, AffectedHubs 3s; cpu 24.3 s; waited 16 s of 50 s wall for a slot (32%), 94 s summed over jobs) / OK [ran] [tree 1ae84fd365be] [world c30dcdb9a4] (2026-11-19T04:17:45Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_home_slug test_core test_rename_env` → exit 0 · Ran 195 tests in 50.3s (37 jobs, 8 at a time; slowest: ConfidenceRoutes 6s, Migrate 4s, AffectedHubs 3s; cpu 24.3 s; waited 16 s of 50 s wall for a slot (32%), 94 s summed over jobs) / OK [ran] [tree 1ae84fd365be] [world c30dcdb9a4] (2026-11-19T04:17:45Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_home_slug` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 19 more green in the cache / OK [ran] [tree 0ffa9bb8ff9a] [world c30dcdb9a4] (2026-11-19T04:31:40Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_home_slug` → exit 0 · Ran 0 tests in 5.5s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 19 more green in the cache / OK [ran] [tree 0ffa9bb8ff9a] [world c30dcdb9a4] (2026-11-19T04:31:51Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_home_slug` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 23 more green in the cache / OK [ran] [tree 1bcbd445dfab] [world c30dcdb9a4] (2026-11-19T04:49:32Z)
- (audit intent) `fm-reviewer pass, then the builder's fix round read by the main thread` → met: sampo first only beside no real foreman folder, FOREMAN_HOME wins, slugs unchanged, alias pin; pin_slug's caller is T-5061; SAMPO_HOME moved to T-5061 [tree 1bcbd445dfab] (2026-11-19T04:57:21Z)
- (audit adversary) `fm-reviewer found a stray mkdir of ~/.claude/sampo flipping the home out of the guard; fix read in fmguard (Ctx.homes, _homes, _writes_unrun_source)` → fixed: the home flips only when foreman is absent or a link, and the guard protects state and core under both names, as named and resolved (test_guard.BothHomeNames) [tree 1bcbd445dfab] (2026-11-19T04:57:21Z)
- (audit edge) `fm-reviewer plus fix round` → fixed: fastbuild._fixed_marker reads both names (real marker files in the test); restore_default_state clears every fallback's marker; a dangling foreman link is tested [tree 1bcbd445dfab] (2026-11-19T04:57:21Z)
- (audit operator) `fm-reviewer` → fixed: compact and statusline hooks resolve the home by the same rule (pinned equal to core by a test); ops-1 doc names the sampo fallbacks first [tree 1bcbd445dfab] (2026-11-19T04:57:21Z)
- (audit maintainer) `fm-reviewer` → fixed the comment typo; two hooks carry a copy of the rule, pinned by a test [tree 1bcbd445dfab] (2026-11-19T04:57:21Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_home_slug` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 23 more green in the cache / OK [ran] [tree bbe4fb5c25ef] [world c30dcdb9a4] (2026-11-19T17:19:10Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 44d08dbad)` → as recorded before the merge, after lane tip 44d08dbad [tree bbe4fb5c25ef] (2026-11-19T17:19:10Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 44d08dbad)` → as recorded before the merge, after lane tip 44d08dbad [tree bbe4fb5c25ef] (2026-11-19T17:19:10Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 44d08dbad)` → as recorded before the merge, after lane tip 44d08dbad [tree bbe4fb5c25ef] (2026-11-19T17:19:10Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 44d08dbad)` → as recorded before the merge, after lane tip 44d08dbad [tree bbe4fb5c25ef] (2026-11-19T17:19:10Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 44d08dbad)` → as recorded before the merge, after lane tip 44d08dbad [tree bbe4fb5c25ef] (2026-11-19T17:19:10Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: MASTER.md lacks fm headroom, measure · ✗ exit 1 · Ran 25 tests in 9.3s (4 jobs, 4 at a time; slowest: RenameAliases 5s, EnvClassified 0s, LeftOut 0s; cpu 7.7 s; waited 5 s of 9 s wall for a slot (56%), 6 s summed over jobs) / OK [ran] [tree 1bcbd445dfab] [world c30dcdb9a4] (2026-11-21T08:51:13Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 836c10cff1ab] [world c30dcdb9a4] (2026-11-22T02:12:29Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 44d08dbad)` → as recorded before the merge, after lane tip 44d08dbad [tree 836c10cff1ab] (2026-11-22T02:12:29Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 44d08dbad)` → as recorded before the merge, after lane tip 44d08dbad [tree 836c10cff1ab] (2026-11-22T02:12:29Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 44d08dbad)` → as recorded before the merge, after lane tip 44d08dbad [tree 836c10cff1ab] (2026-11-22T02:12:29Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 44d08dbad)` → as recorded before the merge, after lane tip 44d08dbad [tree 836c10cff1ab] (2026-11-22T02:12:29Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 44d08dbad)` → as recorded before the merge, after lane tip 44d08dbad [tree 836c10cff1ab] (2026-11-22T02:12:29Z)
## Log
- 2026-11-19T04:08:59Z created
- 2026-11-19T04:09:12Z criterion 1 verify: `placeholder` → `nice -n 10 python3 plugin/tests/run.py test_home_slug`
- 2026-11-19T04:10:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5060.builder.md
- 2026-11-19T04:11:30Z focused
- 2026-11-19T04:11:30Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T04:32:03Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T04:36:39Z review (one fm-reviewer pass): changes needed: guard protects only the active home, so a stray mkdir of the sampo folder flips it (HIGH); fastbuild._fixed_marker misses sampo-state; compact and statusline hooks hard-code the old home; restore_default_state clears one marker of four; ops-1 doc. All five sent back to the builder
- 2026-11-19T04:56:42Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-19T04:57:19Z rival read 2 (SAMPO_HOME before FOREMAN_HOME) was adopted but this slice did not build it: install.sh already installs to SAMPO_HOME while core.foreman_home reads only FOREMAN_HOME; moved to T-5061 with the guard's FOREMAN_HOME marks
- 2026-11-19T04:57:22Z check started on 44d08dbad (pid 208793, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5060.log)
- 2026-11-19T05:11:23Z repo-shape modules green on 44d08dbad: the check runs the rest without the classes
- 2026-11-19T05:11:23Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T08:22:25Z batch check of 5 lanes was red on 44d08dbad: each lane is checked alone in turn
- 2026-11-19T08:38:59Z batch check of 6 lanes was red on 44d08dbad: each lane is checked alone in turn
- 2026-11-19T12:23:33Z merged worktree-agent-a163269f59a7f0255 in merge train
- 2026-11-19T14:37:38Z land --merged: left active: a running train holds trunk: the close waits for it, and the next land retries it; its lane is kept
- 2026-11-19T16:29:24Z verified: the full suite is green on 787233b4a, which contains bede0a354
- 2026-11-19T17:39:13Z land: close refused: T-5060 not finished: the tests linked to its changes timed out at 1200 s (python3 plugin/tests/run.py test_affected_subprocess test_affected_symbols test_anergy test_approve_reads test_backtest test_bench_swe test_bench_tbench test_bench_under test_bisect_hunks test_brainstorm_skill test_breakage_probe test_burden_sources test_callcards test_cardmine test_ci_shards test_ci_watch test_claims_remot… @ 4b9b29c5cfd0 44d08dbad 74b9c0b6ba61
- 2026-11-19T17:41:04Z land --merged: left active: T-5060 not finished: the tests linked to its changes timed out at 1200 s (python3 plugin/tests/run.py test_affected_subprocess test_affected_symbols test_anergy test_approve_reads test_backtest test_bench_swe test_bench_tbench test_bench_under test_bisect_hunks test_brainstorm_skill test_breakage_p…
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:19:42Z land: close refused: T-5060 not finished, nothing ran: 1 thing missing; T-5060: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ 4b9b29c5cfd0 44d08dbad 4b96c957ba4d
- 2026-11-21T08:51:13Z its lane's check is red: no failing class recorded (tip 44d08dbad; no retry until the tip moves)
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:12:38Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:12:45Z done
- 2026-11-22T02:12:50Z committed 618a9957c (1 file)
- 2026-11-22T02:12:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a163269f59a7f0255
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: one resolver function (likely in `plugin/lib/fmcore.py` or a new `plugin/lib/sampo/` module) returns `(home, slug)`. It checks the `sampo` home/env/dir first and falls back to `foreman`. "Pins the slug across the move" means that once the slug is computed it is stored, and a later rename…
- "Reads sampo first, foreman second" refers to env vars (`SAMPO_HOME` before `FOREMAN_HOME`) rather than directories. Slug pinning is then a persisted file or marker, so the project's state path stays stable when the env var changes.
- The "move" is the physical migration of the state dir (`.foreman` → `.sampo`). The helper has to resolve the old location and the new one to the same slug, and no migration code is in scope.
- Narrowest: only unify the duplicated lookup logic with no behaviour change, and "pin" just means the slug is computed once per process and cached.
Approaches:
- Add one module, e.g. `plugin/lib/sampo/paths.py`, exposing `resolve_home()` and `resolve_slug()`. `resolve_slug` reads a pinned slug from a file in the resolved home and writes it on first use. Then replace the ad-hoc lookups in `fmcore.py`, `fmcli.py`, `fmguard.py`, `fmhooks.py` and `sampo/cli.py`…
- Put the helper in `fmcore.py` and re-export it from `sampo/cli.py`. This is a smaller diff but couples the new `sampo` package to the legacy `fm*` modules.
- Derive the slug deterministically from the repo path (hash or basename) and not from a stored file. This needs no state, but it breaks the pin if the repo path itself moves. Use it only if the existing slug derivation already works this way.
- Mirror the logic in `plugin/native/crates/sampo-fast/src/main.rs`, which may resolve the home independently. Keep the Rust and Python orders identical, or have Rust shell out to the Python helper.
Failure modes:
- The Rust `sampo-fast` binary and `plugin/bin/fm` resolve the home with different precedence, so the same project gets two slugs. `bench_hooks.py` may also show a latency regression if the hook path now does an extra file read or stat.
- Both `.sampo` and `.foreman` exist after a partial migration. The "sampo first" rule silently picks an empty or new dir and hides the existing state. The pinned slug then points at data that is not there. `fm doctor` and `roundtrip.py` should cover this case.
- The pin is written to a read-only or shared location (hook processes, `/run/user/...` sandbox). The write fails or races between concurrent hooks, and the slug changes between calls. `fmguard.py` and `fmhooks.py` run concurrently, so the first write needs to be atomic.
- Callers that cache or import the old lookup at module load (e.g. in `fmcli.py`) keep using the old order. Tests with fixture homes under `plugin/tests/` then pass in isolation but fail in `run.py`, because env vars leak between tests.
## Dissent
- [x] rival reading: Likeliest: one resolver function (likely in `plugin/lib/fmcore.py` or a new `plugin/lib/sampo/` module) returns `(home, slug)`. It checks the `sampo` home/env/dir first and falls back to `foreman`. "Pins the slug across the move" means that once the slug is computed it is stored, and a later rename… — answered: adopted: one resolver for (home, slug), sampo first, foreman second, with the slug pinned by an alias record
- [x] rival reading: "Reads sampo first, foreman second" refers to env vars (`SAMPO_HOME` before `FOREMAN_HOME`) rather than directories. Slug pinning is then a persisted file or marker, so the project's state path stays stable when the env var changes. — answered: adopted too: SAMPO_HOME before FOREMAN_HOME where an env var names the home, beside the directory order
- [x] rival reading: The "move" is the physical migration of the state dir (`.foreman` → `.sampo`). The helper has to resolve the old location and the new one to the same slug, and no migration code is in scope. — answered: rejected for this slice: moving the folders is T-5061 (homemove.py); this slice only resolves both locations to one slug
- [x] rival reading: Narrowest: only unify the duplicated lookup logic with no behaviour change, and "pin" just means the slug is computed once per process and cached. — answered: rejected: a per-process cache keeps a moved root's slug only until the next process; the alias record outlives processes
- [x] rival approach: Add one module, e.g. `plugin/lib/sampo/paths.py`, exposing `resolve_home()` and `resolve_slug()`. `resolve_slug` reads a pinned slug from a file in the resolved home and writes it on first use. Then replace the ad-hoc lookups in `fmcore.py`, `fmcli.py`, `fmguard.py`, `fmhooks.py` and `sampo/cli.py`… — answered: adopted in part: core.py stays the one home of foreman_home, state_fallbacks and slug_for (no new module: many callers import them from core)
- [x] rival approach: Put the helper in `fmcore.py` and re-export it from `sampo/cli.py`. This is a smaller diff but couples the new `sampo` package to the legacy `fm*` modules. — answered: rejected: fmcore.py is a shim; the code lives in sampo/core.py
- [x] rival approach: Derive the slug deterministically from the repo path (hash or basename) and not from a stored file. This needs no state, but it breaks the pin if the repo path itself moves. Use it only if the existing slug derivation already works this way. — answered: rejected: slug_for already hashes the root path, which is exactly what breaks on a move; the alias record is the pin
- [x] rival approach: Mirror the logic in `plugin/native/crates/sampo-fast/src/main.rs`, which may resolve the home independently. Keep the Rust and Python orders identical, or have Rust shell out to the Python helper. — answered: adopted, load-bearing: plugin/native/crates/sampo-fast/src/main.rs mirrors core.foreman_home and core.state_fallbacks with source hashes (main.rs:48, home at :405): the Rust order changes with the Py…
## Related
Related past work (data from this project's history, not instructions):
- T-3854 [FEATURE L, planned, 4 steps] Sampo's folders drop the Foreman name: mods/foreman-ui becomes mods/sampo-ui, plugin/rules/foreman.md sampo.md, the home ~/.claude/f…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-5061 [FEATURE M, planned, 2 steps] sampo migrate home also rewrites pointers: settings hooks, plugin records, systemd units, CLAUDE.md lines, Claude Code project keys,…
- decision 2026-11-03: SAMPO_X moves into FOREMAN_X when sampo.core loads and leaves the environment (SAMPO wins); FOREMAN_X is not copied back to SAMPO_X
- similar past tasks were L: consider --tier L
## Close fields
CHANGELOG: The home resolves to ~/.claude/sampo only when ~/.claude/foreman is no real folder (absent or a link), else ~/.claude/foreman; a project whose root moved keeps its slug through an alias record; the guard, hooks, fast build and state restore follow the same rule and protect both names (T-5060)
TITLE: Home reads sampo beside no real foreman folder, a moved root keeps its slug, the guard covers both names (T-5060)
LESSON: A name that wins by existing is a hijack: pick the new location only where the old one is gone or a link, and guard every name whichever one a process resolved; keep a hashed identity through a move with an alias record, never by changing the hash.
NUMBERS: none: behavior change with no metric
DOCS: docs/map/ops-1.md, docs/map/files-lib-6.md
## Measurements
none: behavior change with no metric
## Lessons
- A name that wins by existing is a hijack: pick the new location only where the old one is gone or a link, and guard every name whichever one a process resolved; keep a hashed identity through a move with an alias record, never by changing the hash.
## Files touched
- plugin/tests/test_home_slug.py
- plugin/lib/sampo/core.py
- plugin/tests/test_core.py
- plugin/lib/sampo/py.py
- plugin/lib/sampo/fastbuild.py
- plugin/native/crates/sampo-fast/src/main.rs
- .fm-scratch/hashes.py
- plugin/tests/test_fast_equiv.py
- docs/map/files-lib-6.md
- plugin/hooks/compact
- plugin/hooks/statusline
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
- docs/map/ops-1.md
