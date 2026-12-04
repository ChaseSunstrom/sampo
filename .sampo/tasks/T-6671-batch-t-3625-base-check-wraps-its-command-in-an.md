---
id: T-6671
type: FIX
tier: L
status: blocked
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_train_base_recheck.py, plugin/tests/test_accept_check.py]
depends_on: [T-5860]
source: user
created: 2026-11-26T01:50:17Z
updated: 2026-12-03T12:50:26Z
asked: derived
batch: [T-3630, T-3645, T-3650, T-3766, T-3976, T-4342, T-5412, T-5871]
planned_by: run-plan
rival_at: 2026-11-29T16:26:41Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_train_base_recheck, python3 plugin/tests/run.py test_accept_check, python3 plugin/tests/run.py test_train]
---
# Batch: T-3625 base check wraps its command in …; An acceptance criterion whose verify co…; A merge train's acceptance r…
## Raw request
> T-3630: FIX: T-3625 base check wraps its command in nice … bash -c before core.run_command, which hides it from normalize_verify (T-3411 rewrites only commands starting python3 -m unittest); call c.normalize_verify(wt, cmd) first as _probe does (train.py ~96)
> T-3645: FIX: an acceptance criterion whose verify command names a test module that never existed (T-2878: test_louhi_smith) is only warned about at 'sampo task ac add', then fails every merge train's acceptance re-run as 'red'; make lane brief / approval refuse a criterion whose run.py command matches no test (the 'names no test module' check already exists), and have the train say 'no such test' instead of 'red'
> T-3650: FIX: a merge train's acceptance re-run (train._verify / core.run_command) passes the caller's operator switches to a lane's own criterion commands; a lane branched before T-3625 runs its old run.py, which doesn't strip them, so FOREMAN_LOAD_GATE=0 from the merge runner made T-3583's test_lanes.LoadGates red twice (2026-11-07 05:1x). Strip run.OPERATOR_SWITCHES in the env of every criterion and probe command the train runs
> T-3766: FIX: a criterion's verify command that can't pass where the train runs it lands as 'criterion red' and leaves a good lane out: T-3693's 'python3 -m unittest plugin/tests/test_guard.py -k pathed' fails from the repo root with ModuleNotFoundError: helpers (the tests folder isn't on sys.path), though the same tests pass under run.py (2026-11-07 train). sampo task ac add/edit and the builder's evidence step should run the verify from the repo root the train uses, or normalize_verify should rewrite 'python3 -m unittest plugin/tests/X.py' to run.py; a criterion red with ImportError/ModuleNotFoundError before any test ran is a broken check, reported as such, not a red lane
> T-3976: FIX: a criterion's verify command naming a repo-relative state/ path (test -f state/projects/…) fails in every lane worktree, where state/ isn't present (T-2737's only criterion could never pass from its lane): sampo task evidence/check should run state-relative checks against the main root, or lane brief should flag such criteria
> T-4342: FIX: a criterion's -k filter that is part of the test module's name selects every test in it (python3 plugin/tests/run.py test_big_turn -k turn ran all 13 tests for each of T-4223's three criteria, 2026-11-11), so the criterion proves the module, not what it names. Done when sampo task ac add and the plan check warn 'the filter -k K matches the module name: it selects every test' and name a test-name filter, and run.py --last or the evidence line says how many tests a filter selected of how many.
> T-5412: Baseline red: `python3 plugin/tests/run.py` fails test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name. Captured by sampo check: the gates are red, so fix this before new work (it may not be this task's doing).
> T-5871: The headless resolver's allowed test command comes from the project (its check/test commands from sampo's project profile: cargo test, npm test, pytest …), not the hard-coded python3 plugin/tests/run.py, so resolvers work in every repo (T-5860 review; harness parity)
## Interpretation
Reading 1: do T-3630, T-3645, T-3650, T-3766, T-3976, T-4342, T-5412, T-5871 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6671. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3630: T-3625 base check wraps its command in nice … bash -c before core.run_command, which… works — verify with `python3 plugin/tests/run.py test_train -k BaseCheckNormalize`
- [ ] T-3645: An acceptance criterion whose verify command names a test module that never existed… works — verify with `python3 plugin/tests/run.py test_approval -k NoSuchTest`
- [ ] T-3650: A merge train's acceptance re-run (train._verify / core.run_command) passes the caller's… works — verify with `python3 plugin/tests/run.py test_train -k OperatorSwitches`
- [ ] T-3766: A criterion's verify command that can't pass where the train runs it lands as 'criterion… works — verify with `python3 -m unittest plugin/tests/test_guard.py -k pathed`
- [ ] T-3976: FIX: a criterion's verify command naming a repo-relative state/ path (test -f… works — verify with `python3 plugin/tests/run.py test_evidence -k StateRelative`
- [ ] T-4342: FIX: a criterion's -k filter that is part of the test module's name selects every test… works — verify with `python3 plugin/tests/run.py test_big_turn -k turn -v 2>&1 | grep -c '... ok' | awk '$1 > 0 && $1 < 13 {exit 0} {exit 1}'`
- [ ] T-5412: Baseline red: `python3 plugin/tests/run.py` fails… works — verify with `python3 plugin/tests/run.py`
- [ ] T-5871: a rust project's resolver argv allows Bash(cargo test:*) and a foreman project's allows the run.py pattern — verify with `python3 plugin/tests/run.py test_pilotsig -k ProjectTestPattern`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: write each member's failing test first, run only that member's new tests with run.py -k per step, and run the full gates, replays and review once at close. Fails if: the -k selectors don't match the new test names, so a criterion passes on an empty selection. 2. Do less: fix T-3630, T-3650 and T-5412 now and defer the other members to later batches. Likely outcome: five criteria stay red and the batch cannot close as one unit. 3. Batch as one plan read, one commit, and one gate run, with each member keeping its own criterion and per-member -k selectors. Likely outcome: a regression is harder to attribute to one member, but the gate runs once. Choice 3 (70%): the batch exists to share one plan read and one gate run, and per-member selectors keep feedback fast. The risk that a vacuous -k match hides a missing test is covered by the criteria, which require a nonzero, bounded match.
## Risks and rollback
If the batch change is wrong, the merge train's acceptance re-run can go red for lanes that were green, or the operator-switch strip can reach lanes that need those switches. Undo by reverting the single batch commit with git revert, or by restoring the touched files from the pre-batch copy if there is no git history, then reopening the eight tasks. Their criteria stay red until each is redone.
## Execution prompt
## Steps
1. [ ] T-3630: T-3625 base check wraps its command in nice … bash -c before core.run_command, which…  <- CURRENT
2. [ ] T-3645: An acceptance criterion whose verify command names a test module that never existed…
3. [ ] T-3650: A merge train's acceptance re-run (train._verify / core.run_command) passes the caller's…
4. [ ] T-3766: A criterion's verify command that can't pass where the train runs it lands as 'criterion…
5. [ ] T-3976: FIX: a criterion's verify command naming a repo-relative state/ path (test -f…
6. [ ] T-4342: FIX: a criterion's -k filter that is part of the test module's name selects every test…
7. [ ] T-5412: Baseline red: `python3 plugin/tests/run.py` fails…
8. [ ] T-5871: red test with two fake projects; derive patterns from the project's recorded test commands
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:17Z created
- 2026-11-29T16:24:22Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T17:03:09Z planning pass: wrote dissent from one model call
- 2026-11-29T17:03:16Z planning pass: scope plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_train_base_recheck.py, plugin/tests/test_accept_check.py
- 2026-12-03T12:50:26Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
- [ ] FIX: add_audit keeps a line break in an audit's how: the row splits, and the gate drops the lens (core.py add_audit; pre-existing) (f-66e47d26 discovered)
- [ ] FIX: a criterion's verify can be swapped to a trivially green command: swap_green accepts any replacement that ran green under the criterion (Brief.edit_ac, core.py ~6041); the vacuity lint only warns at task ac edit. Gate the swap on a non-vac… (f-106831be discovered) — whole text: audits/T-6671.finding-106831be.md
- [ ] FIX: FIX: test_core LazyPatterns red on trunk: core.py has module-level re.compile (_DRAFT_TEST, _DRAFT_OTHER) that the lazy-import test counts (f-0ca4d480 discovered)
- [ ] FIX: FIX: SAMPO_CARGO_ROOT naming an unmounted disk: cargo_mark_lane's makedirs and cargo create the folders on the root disk silently (T-6710 edge review: core.py cargo_target / cargo_lanes_home; a mount check, not a dir check, since a mount p… (f-39fdd3ff discovered) — whole text: audits/T-6671.finding-39fdd3ff.md
- [ ] FIX: T-7766 remainder: pilot, run and check spawns start in their own scope too (scope_argv only wraps spawn_land; train.py ~7193 is the one call site) (f-747787cc discovered)
- [ ] FIX: scope_argv (core.py) picks systemd-run with no check the scope started: a failed start leaves spawn_land returning a pid with no land running; check the start and fall back to the plain argv (f-686d7162 discovered)
- [ ] FIX: core._user_bus_socket accepts a closed bus socket; systemd-run then fails and spawn returns a pid with no land running (core.scope_argv; train.py and recover.py spawns). Start-check the scope and fall back to unscoped argv (f-9dd6b377 discovered)
- [ ] FIX: FIX: a covered check in _land_lock (train.py ~3962) trusts the record alone once the lock is held; a land killed after its lock check can leave a lane covered but unlanded (f-9c40c463 discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **T-5871 alone, the newest item; the rest is backlog context.** The headless resolver's allowlist hard-codes `python3 plugin/tests/run.py`. It should instead take the allowed test command from sampo's project profile (its check/test commands: `cargo test`, `npm test`, `pytest` …), so resolvers work…
- **The whole list as one "criterion verify commands run by the merge train" fix.** This would touch `train._verify` / `_probe` (train.py ~96), `core.run_command` and `c.normalize_verify`:
- call `normalize_verify` before the `nice … bash -c` wrap (T-3630)
- strip `run.OPERATOR_SWITCHES` from the env (T-3650)
Approaches:
- **Read from the profile.** Find the resolver's allowlist (likely in `plugin/lib/sampo/` near the headless resolver, or `fmguard.py` / `hooks.py`). Replace the literal `python3 plugin/tests/run.py` with the project profile's `check`/`test` commands, read through the same accessor `sampo check` uses …
- **Match on argv, not text.** Parse both the profile command and the resolver's requested command with `shlex`. Allow a request when its argv equals or extends the profile argv with test-selector args (`-k`, a module or path). Reject `;`, `&&`, pipes and env prefixes.
- **Reuse train's normalization.** Run requested commands through `c.normalize_verify(wt, cmd)` before matching, so `python3 -m unittest …` and the run.py forms compare the same way the train compares them.
- **Shared profile-to-command helper.** Put one helper in `core.py` that both `train._verify` and the resolver call, so the merge train and the resolver can't drift apart again (the "harness parity" in T-5860).
Failure modes:
- **Prefix matching is too loose.** If the resolver accepts any command that starts with `npm test`, then `npm test && curl …` or `pytest --rootdir=/` gets through. It needs argv-level matching with a forbidden-token check.
- **New env names break the EnvClassified test.** If the profile lookup reads new env names (say a `SAMPO_PROFILE` override), `test_run.EnvClassified` (T-5412's test) goes red unless each name is added to `run.OPERATOR_SWITCHES` or the named harness names.
- **Profiles without commands, or with wrapped ones.** A profile with no `test` command leaves the resolver unable to run anything. Wrapped profile commands (`nice …`, `bash -c`, `cd sub && …`) never match the requested command, the same hiding bug T-3630 describes for `normalize_verify`.
- **Wrong working directory.** If the resolver runs the allowed command from the lane worktree rather than the root the train uses, you get the same false reds as T-3766 (`ModuleNotFoundError: helpers`) and T-3976 (`state/` missing in worktrees).
## Dissent
- [x] rival reading: **T-5871 alone, the newest item; the rest is backlog context.** The headless resolver's allowlist hard-codes `python3 plugin/tests/run.py`. It should instead take the allowed test command from sampo's project profile (its check/test commands: `cargo test`, `npm test`, `pytest` …), so resolvers work… — answered: rejected: T-5871 alone as the whole scope. It is a member of this batch and its profile-derived allowlist fix stays in, but the other members are not backlog context: each has its own criterion and t…
- [x] rival reading: **The whole list as one "criterion verify commands run by the merge train" fix.** This would touch `train._verify` / `_probe` (train.py ~96), `core.run_command` and `c.normalize_verify`: — answered: rejected: one combined 'criterion verify commands run by the merge train' change across train._verify, _probe, core.run_command and normalize_verify. T-3630, T-3650 and T-3766 each keep their own edi…
- [x] rival reading: strip `run.OPERATOR_SWITCHES` from the env (T-3650) — answered: adopted: strip run.OPERATOR_SWITCHES from the env of every criterion and probe command the train runs (T-3650). This is that member's own fix, and its criterion `-k OperatorSwitches` checks it direct…
- [x] rival approach: **Read from the profile.** Find the resolver's allowlist (likely in `plugin/lib/sampo/` near the headless resolver, or `fmguard.py` / `hooks.py`). Replace the literal `python3 plugin/tests/run.py` with the project profile's `check`/`test` commands, read through the same accessor `sampo check` uses … — answered: adopted: read the resolver's allowed test commands from the project profile's check/test commands, through the same accessor sampo check uses. The T-5871 criterion requires a rust project to allow ca…
- [x] rival approach: **Match on argv, not text.** Parse both the profile command and the resolver's requested command with `shlex`. Allow a request when its argv equals or extends the profile argv with test-selector args (`-k`, a module or path). Reject `;`, `&&`, pipes and env prefixes. — answered: adopted: match requests on argv, not text. Parse with shlex, allow a request whose argv equals or extends the profile argv with test selectors (-k, a module or a path), and reject ';', '&&', pipes an…
- [x] rival approach: **Reuse train's normalization.** Run requested commands through `c.normalize_verify(wt, cmd)` before matching, so `python3 -m unittest …` and the run.py forms compare the same way the train compares them. — answered: rejected: running requested commands through c.normalize_verify before matching. normalize_verify rewrites the command, so the resolver would approve a string different from the one it runs. T-3630 u…
- [x] rival approach: **Shared profile-to-command helper.** Put one helper in `core.py` that both `train._verify` and the resolver call, so the merge train and the resolver can't drift apart again (the "harness parity" in T-5860). — answered: rejected: a shared profile-to-command helper in core.py for both train._verify and the resolver in this batch. No member criterion needs it, and it is a refactor beyond the batch. It belongs in a lat…
