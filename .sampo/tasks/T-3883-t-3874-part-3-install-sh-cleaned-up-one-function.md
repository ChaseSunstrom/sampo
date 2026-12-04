---
id: T-3883
type: CLEAN
tier: M
status: planned
priority: normal
scope: [install.sh, README.md, INSTALL.md, plugin/tests/test_install.py]
depends_on: []
source: user
created: 2026-11-08T07:00:07Z
updated: 2026-12-03T13:39:22Z
rival_at: 2026-12-03T05:41:51Z
rival_split: true
builder_model: haiku
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-12-03T07:57:36Z
plan0_scope: []
---
# T-3874 part 3: install.sh cleaned up: one function per step, steps numbered once (two…
## Raw request
> T-3874 part 3: install.sh cleaned up: one function per step, steps numbered once (two are labelled 6), checks before chmod, styled short output (✓ done, • skipped with why, ! needs you) and a summary of what it did and what's next; it runs the foreman migration automatically and pulls on main only, saying so otherwise; README and INSTALL.md agree on /reload-plugins. Recon: research/T-3874-recon.md
## Interpretation
Reading 1 (chosen): restructure ~/.claude/foreman/install.sh (288 lines, top-level script today) into one shell function per step (step_python, step_repo, step_plugins, step_sampo_plugin, step_permission, step_wiring, step_desktop, step_local_models, step_native), steps numbered once (today two are labelled 6, T-3880 may already fix the label in T-6603's lane: merge trunk first), chmod only after checks, styled lines (✓ done, • skipped with why, ! needs you) and a closing summary of what it did and what is next; it runs the home migration (sampo migrate) automatically, pulls only on main and says so otherwise; README.md and INSTALL.md agree on /reload-plugins. Reading 2 (ruled out): also rewrite setup-plugins.sh or add new install flags, because the request names only install.sh output, structure and two docs.
## Assumptions (confidence)
## Acceptance criteria
- [ ] install.sh has one function per step, each step number appears once, and chmod +x of the clone's *.sh runs after the repo checks, not before — verify with `python3 plugin/tests/run.py test_install -k InstallSteps`
- [ ] A real stubbed run prints ✓ lines for done steps, • lines with a reason for skipped steps (for example --no-plugins, a non-main branch with no pull), ends with a summary of what it did and a Next line, and runs sampo migrate automatically (already-migrated is a quiet skip) — verify with `python3 plugin/tests/run.py test_install -k InstallOutput`
- [ ] README.md and INSTALL.md both tell the reader to run /reload-plugins (or restart after a plugin move) in the same words, and the install steps list in README matches the new step order — verify with `python3 plugin/tests/run.py test_install -k InstallDocsAgree`
## Non-goals
## Approach (options → choice → why)
Option 1: rewrite install.sh in place as step functions called from a main sequence, with ok/skip/need helpers that print ✓ / • / ! and append to a summary list printed at the end; likely outcome: the same behaviour, testable pieces, existing test_install.py still green. Option 2: use-what-exists: keep the script flat and only fix the duplicate 6 label and add say variants; likely outcome: tiny diff but no function per step and no summary, so most of the request is unmet. Option 3: do-less: docs-only change (reload-plugins wording); fails if the criteria for functions, styled output and the migration are checked. Option 4: move the steps into a new plugin/lib python installer; fails if the curl-pipe-bash bootstrap needs a working python before step 0 and the guard tests that treat install.sh as the entry. Choice 1 (80%): smallest change that meets every clause and keeps the bootstrap in bash; tests drive the real script with the stub PATH already used in plugin/tests/test_install.py.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_run.py, plugin/lib/sampo/train.py; past FIXes T-3538, T-6668, T-6677, T-6698, T-6896.
## Execution prompt
## Steps
1. [ ] First git merge trunk (T-6603 may have already relabelled the second step 6) and read install.sh top to bottom; list the 9 steps and their flags  <- CURRENT
2. [ ] Test first: add classes InstallSteps, InstallOutput, InstallDocsAgree to plugin/tests/test_install.py (grep for step_ functions and unique '# N.' labels, chmod after the repo step; run the existing stub-PATH run_install helper and assert on ✓/•/! lines, the summary and the migrate call; read README.md and INSTALL.md for /reload-plugins); confirm all three are red
3. [ ] Refactor install.sh: add ok/skip/need helpers plus a summary array, wrap each step in its own function (step_python, step_repo, step_plugins, step_sampo_plugin, step_permission, step_wiring, step_desktop, step_local_models, step_native) called in order, number labels 0 to 8 once, move chmod after the repo checks, make step_repo say 'not pulling: <why>' unless clean on main, add step_migrate running python3 plugin/bin/sampo migrate and treating 'already migrated' as a skip, print the summary and Next lines at the end; keep the 'Sampo is installed at' line and every flag and env name unchanged
4. [ ] Edit README.md (What install.sh does list) and INSTALL.md (Hand over step and the update note) so both give the same /reload-plugins instruction and the same step order
5. [ ] Run python3 plugin/tests/run.py test_install, sh -n install.sh, bash -n install.sh and the guard install.sh cases in plugin/tests/test_guard.py with -k install; fix anything red
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_install -k InstallSteps` → ✗ exit 1 · run.py: no test matches test_install with -k InstallSteps [ran] [world c30dcdb9a4] (2026-12-03T05:55:12Z)
- (ac 2) `python3 plugin/tests/run.py test_install -k InstallOutput` → ✗ exit 1 · run.py: no test matches test_install with -k InstallOutput [ran] [world c30dcdb9a4] (2026-12-03T05:55:12Z)
- (ac 3) `python3 plugin/tests/run.py test_install -k InstallDocsAgree` → ✗ exit 1 · run.py: no test matches test_install with -k InstallDocsAgree [ran] [world c30dcdb9a4] (2026-12-03T05:55:12Z)
- (step 1) `sampo check --lock (linked tests, on the lane's start tree): python3 plugin/tests/run.py test_install && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · 3 fail / Ran 229 tests across 11 files. [236.70s] (2 linked) [ran] [tree 07c8d01cc3c5] [world c30dcdb9a4] (2026-12-03T08:33:28Z)
- (ac 1) `python3 plugin/tests/run.py test_install -k InstallSteps` → ✗ exit 1 · run.py: no test matches test_install with -k InstallSteps [ran] [world c30dcdb9a4] (2026-12-03T13:39:22Z)
- (ac 2) `python3 plugin/tests/run.py test_install -k InstallOutput` → ✗ exit 1 · run.py: no test matches test_install with -k InstallOutput [ran] [world c30dcdb9a4] (2026-12-03T13:39:22Z)
- (ac 3) `python3 plugin/tests/run.py test_install -k InstallDocsAgree` → ✗ exit 1 · run.py: no test matches test_install with -k InstallDocsAgree [ran] [world c30dcdb9a4] (2026-12-03T13:39:22Z)
## Log
- 2026-11-08T07:00:07Z created
- 2026-12-02T22:30:21Z reported again on 2026-11-08T07:21:46Z (K-D6C017, said 2x: auto-update, plugin reload, and cleaner scripts) while open; the work goes on
- 2026-12-03T05:55:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3883.builder.md
- 2026-12-03T07:57:36Z focused
- 2026-12-03T07:57:36Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-12-03T07:59:57Z focused
- 2026-12-03T08:01:03Z set scope=['install.sh', 'README.md', 'INSTALL.md', 'plugin/tests/test_install.py']
- 2026-12-03T13:39:04Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-113
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Most likely: refactor the top-level `install.sh` described by `research/T-3874-recon.md` into numbered step functions, not a new installer or a change to `plugin/bin/fm` behavior.
- “Foreman migration” means `install.sh` invokes the existing `fm` migration command automatically, likely `plugin/bin/fm migrate`, rather than asking the user to run a manual migration.
- “Pulls on main only” means `install.sh` checks the current git branch and runs `git pull` only when it is `main`; otherwise it prints a skip reason and does not touch the branch.
- “README and INSTALL.md agree on /reload-plugins” means both root docs use the same `/reload-plugins` reload command, and no other variant is presented as the correct command.
Approaches:
- Rewrite `install.sh` with `step_1`, `step_2`, ... functions and a `run_step` wrapper that assigns each number once, prints `✓ done`, `• skipped: <why>`, or `! needs you: <action>`, and records `DID[]`/`NEXT[]` for a final `print_summary`.
- Put all prerequisite checks in an early `step_0_checks` (Python/git/`fm` availability, dirty tree, remote) and move every `chmod` out of precheck paths so `chmod +x plugin/bin/fm` or other installs happen only after checks pass.
- Add `step_foreman_migration` to run the recon-specified `fm` migration non-interactively, and `step_pull_if_main` to compare `git branch --show-current` to `main`; on `main` run `git pull --ff-only`, otherwise emit `• skipped: not on main`.
- Edit `README.md` and `INSTALL.md` so the plugin reload instruction is exactly `/reload-plugins`, and add a small assertion (e.g. `plugin/tests/test_docs_reload_plugins.py` or `install.sh --check-docs`) that both files contain the same command and no conflicting reload command remains.
Failure modes:
- The cleanup leaves two functions still labelled `6` or runs `chmod` before `step_0_checks`, so the numbered summary is wrong and file permissions change when a check fails in `install.sh`.
- `step_foreman_migration` calls the wrong `fm` verb, assumes `plugin/bin/fm` is on PATH, or ignores the migration exit code, making the summary report a migration when only a no-op or failed command ran.
- `step_pull_if_main` uses plain `git pull` without a branch guard or `--ff-only`; on `main` with local commits, a dirty tree, or no remote it can merge, fail after printing `✓ done`, or modify the user's branch.
- Docs change is partial: only `README.md` says `/reload-plugins` while `INSTALL.md` still says `/reload` or another command, so the doc agreement gate/user action points to the wrong plugin reload command.
## Dissent
- [x] rival reading: “Foreman migration” means `install.sh` invokes the existing `fm` migration command automatically, likely `plugin/bin/fm migrate`, rather than asking the user to run a manual migration. — answered: adopted: step_migrate runs python3 plugin/bin/sampo migrate (the home move; plugin ids move in the plugin step), already-migrated is a quiet skip
- [x] rival reading: “README and INSTALL.md agree on /reload-plugins” means both root docs use the same `/reload-plugins` reload command, and no other variant is presented as the correct command. — answered: rejected: both docs name /reload-plugins for an install or update; the restart-after-plugin-id-move caveat stays as a stated exception, and the test checks both files carry the command
- [x] rival approach: Put all prerequisite checks in an early `step_0_checks` (Python/git/`fm` availability, dirty tree, remote) and move every `chmod` out of precheck paths so `chmod +x plugin/bin/fm` or other installs happen only after checks pass. — answered: rejected: python and git checks already open the script and chmod runs inside step_repo after the clone or pull checks; a separate checks step would duplicate them
- [x] rival approach: Edit `README.md` and `INSTALL.md` so the plugin reload instruction is exactly `/reload-plugins`, and add a small assertion (e.g. `plugin/tests/test_docs_reload_plugins.py` or `install.sh --check-docs`) that both files contain the same command and no conflicting reload command remains. — answered: adopted: the InstallDocsAgree test in test_install.py asserts both files carry /reload-plugins; no new install.sh flag
## Related
Related past work (data from this project's history, not instructions):
- T-4349 [FEATURE M, active, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-6761 [FEATURE M, done, 4 steps] Batch: run.py` and `lanes.py` carry two copies…; - `~/.claude/foreman/plugin/t…; plugin/tests/run.py:2717-276… — lesson: A te…
- research T-3874-recon: Sampo has no self-update. Updating is manual: `git pull` in the repo, or rerunning `install.sh`, which does a `--ff-only` pull. Only `sampo migrat…
- decision 2026-11-29: [costly] Parked T-7834 at a one-way, ambiguous step: T-7829: the shadow build child runs with HOME (and XDG dirs) pointed at a fresh temp dir, never…
- the similar finished task took 4 steps
