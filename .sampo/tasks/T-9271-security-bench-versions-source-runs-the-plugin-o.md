---
id: T-9271
type: SECURITY
tier: S
status: planned
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-01T05:59:01Z
updated: 2026-12-03T07:49:17Z
asked: derived
rival_at: 2026-12-03T07:15:59Z
rival_split: true
builder: 2026-12-03T07:49:17Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# SECURITY: bench versions --source runs the plugin of any git folder at REV with no guard…
## Raw request
> SECURITY: bench versions --source runs the plugin of any git folder at REV with no guard check (plugin/lib/sampo/bench.py ~1366-1373, run_arm with --plugin-dir and bypassPermissions); restrict --source to the repo this plugin runs from, or refuse other paths, and drop the NOT_RUN_DEST 'source' exemption in plugin/tests/test_guard_option_inventory.py
## Interpretation
Reading 1 (chosen): `sampo bench versions REV --source DIR` must only accept a DIR that is the same git repo the running plugin comes from (same git common dir as c.PLUGIN_ROOT's toplevel, so worktrees of it pass); any other folder is refused with a UsageError before a worktree is made or run_arm starts with --plugin-dir and bypassPermissions; and the NOT_RUN_DEST 'source' exemption in plugin/tests/test_guard_option_inventory.py is dropped. Reading 2 (ruled out): remove --source altogether, because the existing Versions test and night.py evolve replays rely on the flag naming a lane worktree of this repo.
## Assumptions (confidence)
## Acceptance criteria
- [ ] bench versions with --source pointing at a git repo other than the plugin's own is refused with a usage error and starts no Claude session — verify with `python3 plugin/tests/run.py test_bench_family -k Versions`
- [ ] the 'source' entry is gone from NOT_RUN_DEST and the guard option inventory stays green — verify with `python3 plugin/tests/run.py test_guard_option_inventory`
## Non-goals
## Approach (options → choice → why)
Option 1: in bench.py (versions branch ~1366) compare `git rev-parse --git-common-dir` (realpath) of source against that of top via _safe_git and raise cli.UsageError when they differ; likely outcome: foreign repos refused, this repo's worktrees still work. Option 2: use-what-exists: reuse an existing path-containment helper if bench.py or common has one; likely outcome: same refusal with less new code, only if such a helper handles worktrees. Option 3: do-less: only document the risk in the help text; fails if: a foreign repo's plugin still runs in bypass mode, so the security hole stays. Option 4: drop --source and always use the toplevel; fails if: tests and night evolve replays that pass a lane worktree break. Choice 1 (80%): smallest change that closes the hole and keeps legitimate callers; the existing Versions test builds a foreign temp repo, so it is rewritten to make the temp repo the plugin's own repo or a worktree of it, and a new test asserts the foreign repo refusal.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: in plugin/tests/test_bench_family.py class Versions add test_a_source_in_another_repo_is_refused (temp repo copy as now, run `bench versions HEAD --source src`, expect nonzero exit, no stub sessions, no worktree) and see it red; adapt test_an_earlier_foreman_and_this_one so the source is the plugin's own repo or a worktree of it  <- CURRENT
2. [ ] In plugin/lib/sampo/bench.py versions branch (~1366-1373) after computing top and source, compare realpath of `git rev-parse --git-common-dir` for each via _safe_git and raise cli.UsageError(f"{source}: not the repo this plugin runs from") on mismatch, before _worktree; update the --source help in cli.py ~13401 if it says any repo
3. [ ] Delete the 'source' entry from NOT_RUN_DEST in plugin/tests/test_guard_option_inventory.py; if the walk then reads the option as a command, route it through the validated value so the inventory is green without any exemption, then run both criteria commands and `sampo check --affected`
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-01T05:59:01Z created
- 2026-12-03T07:49:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9271.builder.md
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The issue is in `plugin/lib/sampo/bench.py` around `bench versions --source` (~1366-1373): it builds `run_arm` with `--plugin-dir <source>` and `bypassPermissions`, allowing an arbitrary git checkout to run as the plugin at `REV`.
- “Restrict `--source` to the repo this plugin runs from” most likely means `--source` must resolve to the same repository root as the loaded `sampo` plugin (`plugin/lib/sampo/bench.py`), not a user-supplied directory; otherwise `bench versions` should fail before `run_arm` is invoked.
- “Drop the `NOT_RUN_DEST 'source'` exemption” means `plugin/tests/test_guard_option_inventory.py` currently exempts `source` from being treated as a guarded run destination; remove that exemption so `source` is counted and checked by the guard option inventory.
- A less likely reading is that `--source` may be a git ref/URL rather than a local path, or that the current repo should also get an explicit guard check; this needs confirmation from the `bench versions` parser and `run_arm` call before choosing path-only validation.
Approaches:
- Add a current-repo root resolver in `plugin/lib/sampo/bench.py` (prefer an existing helper in `plugin/lib/sampo/core.py`; otherwise `Path(__file__).resolve().parents[3]` or `git -C <dir> rev-parse --show-toplevel`) and, in the `bench versions --source` branch, require `os.path.realpath(args.source)…
- Remove or condition the `bypassPermissions` flag on the `run_arm` call for `--source`, and mark `source` as a guarded run destination in the guard option metadata, likely touching `plugin/lib/fmguard.py` or the inventory source used by `plugin/tests/test_guard_option_inventory.py`.
- If `--source` can accept `.` or relative paths, normalize with `Path(args.source).expanduser().resolve()` and allow only the exact repo root; if `REV` is used with `--source`, validate it locally in that root via `git -C <root> rev-parse --verify <REV>^{commit}` before arming.
- Edit `plugin/tests/test_guard_option_inventory.py` to delete `'source'` from `NOT_RUN_DEST` or the equivalent exemption mapping, and add a focused test (e.g. `plugin/tests/test_bench_source_guard.py` or an extension of `plugin/tests/bench_hooks.py`) that monkeypatches `bench.run_arm` and asserts ex…
Failure modes:
- `Path(__file__).resolve().parents[3]` can be wrong when `sampo` is invoked through symlinks, a copied `plugin/` tree, or an installed wrapper; compare `os.path.realpath` on both sides and detect the root with `git rev-parse --show-toplevel` so self-symlinks pass but external symlinks fail.
- Checking only `--source` may miss that `run_arm` still receives `--plugin-dir` with `bypassPermissions`; the guard inventory may pass while the actual command still skips guard, so the bypass must be removed or conditioned at the `run_arm` call.
- Removing `NOT_RUN_DEST 'source'` may fail if the guard inventory keys on `--plugin-dir`, `bypassPermissions`, or an internal option name rather than `source`; the option metadata/inventory source must be updated, not only the test set.
- If `--source` can be a git URL, `REV`, or a subdirectory, strict root equality may either block legitimate `--source .`/symlink cases or allow a non-root plugin path; require the exact top-level repo root and validate `REV` separately.
## Dissent
- [x] rival reading: “Restrict `--source` to the repo this plugin runs from” most likely means `--source` must resolve to the same repository root as the loaded `sampo` plugin (`plugin/lib/sampo/bench.py`), not a user-supplied directory; otherwise `bench versions` should fail before `run_arm` is invoked. — answered: adopted: plan restricts source to the plugin's own repo (same git common dir, worktrees pass) and drops the exemption, refusing before any worktree or run_arm
- [x] rival reading: “Drop the `NOT_RUN_DEST 'source'` exemption” means `plugin/tests/test_guard_option_inventory.py` currently exempts `source` from being treated as a guarded run destination; remove that exemption so `source` is counted and checked by the guard option inventory. — answered: adopted: plan restricts source to the plugin's own repo (same git common dir, worktrees pass) and drops the exemption, refusing before any worktree or run_arm
- [x] rival reading: A less likely reading is that `--source` may be a git ref/URL rather than a local path, or that the current repo should also get an explicit guard check; this needs confirmation from the `bench versions` parser and `run_arm` call before choosing path-only validation. — answered: rejected: source is a local git folder (the code runs git -C source); the guard-flag route does not close the hole and the plan adds its refusal test in test_bench_family Versions
- [x] rival approach: Add a current-repo root resolver in `plugin/lib/sampo/bench.py` (prefer an existing helper in `plugin/lib/sampo/core.py`; otherwise `Path(__file__).resolve().parents[3]` or `git -C <dir> rev-parse --show-toplevel`) and, in the `bench versions --source` branch, require `os.path.realpath(args.source)… — answered: adopted: plan restricts source to the plugin's own repo (same git common dir, worktrees pass) and drops the exemption, refusing before any worktree or run_arm
- [x] rival approach: Remove or condition the `bypassPermissions` flag on the `run_arm` call for `--source`, and mark `source` as a guarded run destination in the guard option metadata, likely touching `plugin/lib/fmguard.py` or the inventory source used by `plugin/tests/test_guard_option_inventory.py`. — answered: rejected: source is a local git folder (the code runs git -C source); the guard-flag route does not close the hole and the plan adds its refusal test in test_bench_family Versions
- [x] rival approach: If `--source` can accept `.` or relative paths, normalize with `Path(args.source).expanduser().resolve()` and allow only the exact repo root; if `REV` is used with `--source`, validate it locally in that root via `git -C <root> rev-parse --verify <REV>^{commit}` before arming. — answered: adopted: plan restricts source to the plugin's own repo (same git common dir, worktrees pass) and drops the exemption, refusing before any worktree or run_arm
- [x] rival approach: Edit `plugin/tests/test_guard_option_inventory.py` to delete `'source'` from `NOT_RUN_DEST` or the equivalent exemption mapping, and add a focused test (e.g. `plugin/tests/test_bench_source_guard.py` or an extension of `plugin/tests/bench_hooks.py`) that monkeypatches `bench.run_arm` and asserts ex… — answered: rejected: source is a local git folder (the code runs git -C source); the guard-flag route does not close the hole and the plan adds its refusal test in test_bench_family Versions
