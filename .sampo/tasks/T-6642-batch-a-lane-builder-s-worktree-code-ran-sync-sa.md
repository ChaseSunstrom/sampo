---
id: T-6642
type: SECURITY
tier: L
status: blocked
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/sync.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py]
depends_on: [T-5860, T-5889]
source: user
created: 2026-11-26T01:49:58Z
updated: 2026-12-03T12:49:56Z
asked: derived
batch: [T-3373, T-5564, T-5870, T-5894, T-5927, T-5942, T-6041, T-6351]
planned_by: run-plan
rival_at: 2026-11-29T16:05:02Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanes, python3 plugin/tests/run.py test_sync, python3 plugin/tests/run.py test_core]
---
# Batch: A lane builder's worktree code ran sync…; Sampo defends its own state at run time…; Sampo's own landing verbs re…
## Raw request
> T-3373: SECURITY: a lane builder's worktree code ran sync's mirror move against the MAIN checkout and committed 63f19d902 (6189 files) on foreman/build at 00:13 2026-11-06 (T-3342 lane): any git commit/mv a sampo command makes must act only on the cwd's own toplevel, and a lane worktree never writes another checkout
> T-5564: Sampo defends its own state at run time instead of the guard parsing shell text (T-5547 decision): the CLI resolves home from the passwd entry, not $HOME, and inside a Claude Code session refuses a state override (FOREMAN_HOME, FOREMAN_STATE, SAMPO_HOME) that the test runner did not mark, so no shell indirection can point a gated command at forged state
> T-5870: Sampo's own landing verbs refuse under the headless pilot: sampo task done/finish, sampo ship, sampo lane land/accept/merge and sampo pause refuse when headless_pilot() is true, so code a resolver runs through the allowed test runner can't land or close; _note_claude failing after the spawn kills the claude; the pilot kills every process in the claude's session before clearing its record; the core.py docstring stops claiming fmguard refuses setsid (T-5860 review)
> T-5894: sampo run sessions and draft runs get the headless builder confinement and the T-5889 permission mode: serve._claude_cmd and draft.py spawn claude -p with acceptEdits and no FOREMAN_PILOT_HEADLESS, so under a .claude path (every lane lives in <repo>/.claude/worktrees) they can't edit, and bypass there would be unconfined; this is what lets sampo run drain the queue with no lead turns
> T-5927: fmguard read_only: git status (and other read verbs) can run core.fsmonitor / core.hooksPath-free config programs from repo config; allow-list status only with -c core.fsmonitor=false impossible (git -c refused), so decide: refuse plain git status in untrusted repos or check .git/config for fsmonitor first (found by T-5916's builder)
> T-5942: Builder lanes and headless pilots can run lead-only sampo verbs (drive on, autonomy full, standing grants): the guard confines lanes only for sampo check; give one lane-callable allow-list of sampo verbs and refuse the rest from a lane
> T-6041: SECURITY: core.worktree_id and lanes.review_tree run unhardened git inside a lane after an untrusted session (fix session, builders): every trusted git call in a lane needs -c core.fsmonitor= -c core.hooksPath=/dev/null -c diff.external= and --no-ext-diff; sweep all git calls on lane worktrees (train._git, lanes, core) through one hardened helper with a walker test (found by T-5707's builder)
> T-6351: fmguard._plugin_runner vouches for a sampo runner in any worktree of the same repository, so a builder lane that edits its own plugin/bin or plugin/lib can run that code with the guard's trust for Sampo's own runner (state env, state writes); trust only the main checkout's runner and the installed plugin, and run a lane's code as lane code
## Interpretation
Reading 1: do T-3373, T-5564, T-5870, T-5894, T-5927, T-5942, T-6041, T-6351 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6642. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3373: A lane builder's worktree code never runs sync's mirror move or any git commit or mv against the MAIN checkout; a sampo git write acts only on the cwd's own toplevel, and a lane worktree never writes another checkout — verify with `python3 plugin/tests/run.py test_lane_mirror -k MainCheckoutUntouched`
- [ ] T-5564: Sampo defends its own state at run time instead of the guard parsing shell text (T-5547 decision): the CLI resolves home from the passwd entry, not $HOME, and inside a Claude Code session refuses a state override (FOREMAN_HOME, FOREMAN_STATE, SAMPO_HOME) that the test runner did not mark, so no shell indirection can point a gated command at forged state works — verify with `python3 plugin/tests/run.py test_state_override -k RuntimeStateDefense`
- [ ] T-5870: each listed verb refuses with headless_pilot() true and runs with it false; a failed post-spawn note kills the child; a setpgid'd descendant is killed with the session — verify with `python3 plugin/tests/run.py test_pilotsig -k HeadlessVerbs`
- [ ] T-5894: a sampo run session and a draft run in a lane under a .claude path start with FOREMAN_PILOT_HEADLESS=1 and the pilot's permission mode; one with no lane keeps acceptEdits; the guard refuses their writes outside the lane and into Sampo state — verify with `python3 plugin/tests/run.py test_serve test_draft -k HeadlessMode`
- [ ] T-5927: fmguard read_only: git status and other read verbs never run core.fsmonitor or repo-config programs; untrusted repos are refused, or .git/config is checked for fsmonitor before the read runs — verify with `python3 plugin/tests/run.py test_fmguard -k ReadOnlyGitConfig`
- [ ] T-5942: from a lane cwd or a headless pilot, sampo drive on, sampo autonomy full, sampo ship auto on and sampo standing are refused by the guard, while the verbs a builder needs (lane start, task evidence, task log, check, prove, outline, sym) pass; an allow-list, not a deny-list — verify with `python3 plugin/tests/run.py test_guard -k LaneVerbAllow`
- [ ] T-6041: SECURITY: core.worktree_id and lanes.review_tree run every trusted git call in a lane with -c core.fsmonitor= -c core.hooksPath=/dev/null, so no repo config program runs after an untrusted session works — verify with `python3 plugin/tests/run.py test_lanes -k HardenedGit`
- [ ] T-6351: a sampo runner path inside a lane worktree is not vouched for as Sampo's runner, the main checkout's and the installed plugin's still are — verify with `python3 plugin/tests/run.py test_guard_sampo -k LaneRunnerNotVouched`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: run the eight members as one batch on the existing plugin/tests/run.py runner, with each member's red tests written first and run with -k. Fails if: a shared test helper cannot isolate the lane, pilot and state cases, so the members interfere and the single gate run hides which one broke. 2. Do less: close only T-5870, T-5894 and T-5942, the members that share the guard and pilot paths, and defer T-3373, T-5564, T-5927, T-6041 and T-6351. Likely outcome: the security members stay open with known gaps, which is the worse risk. 3. Per-task branches: one plan read and one commit per member. Likely outcome: eight gate runs and eight reviews, which costs more and repeats the shared guard reads, but each failure is isolated. 4. Batch as specified, but with red tests for all members written together before any fix, then per-step -k runs and one full gate run at close (T-0670). Likely outcome: the shared guard and pilot changes land in one coherent pass, and the single review covers the interactions. Choice 4 (78%): the members touch the same guard, pilot and git-invocation code, so one plan and one review catch cross-member breakage that separate branches would miss, and the batch rule already fixes this order. Uncertainty comes from the truncated criteria text for T-3373, T-5564, T-5927 and T-6041, and from the test names used in their commands, which the red-first step must create.
## Risks and rollback
If the batch is wrong, the guard or pilot changes can block legitimate lane builds (for example a refused verb a builder needs, or a -c override that breaks git in a valid repo) or leave a bypass open; the single gate run at close makes a regression hard to trace to one member. To undo, revert the batch commit as a whole, which restores the prior guard, pilot and git invocations; the red tests written first can stay as documentation of the gaps. The criteria commands name test files and -k selectors that the red-first step creates, so until those tests exist the commands fail for the wrong reason, and the first step must confirm they fail on trunk for the stated reason before any fix lands.
## Execution prompt
## Steps
1. [ ] T-3373: A lane builder's worktree code ran sync's mirror move against the MAIN checkout and…  <- CURRENT
2. [ ] T-5564: Sampo defends its own state at run time instead of the guard parsing shell text (T-5547…
3. [ ] T-5870: red tests; one refusal helper called by the verbs; fail-closed note; session-wide kill via /proc sid scan
4. [ ] T-5894: read serve._claude_cmd, draft.py's spawn and pilotsig._permission_mode/_claude_env
5. [ ] T-5894: red tests for both spawns: env marker, mode by lane path, no-lane case, guard refusals in that mode
6. [ ] T-5894: one shared helper in pilotsig (or core) used by all three spawns
7. [ ] T-5894: docs line next to T-5889's in docs/map/files-lib-2.md
8. [ ] T-5927: Fmguard read_only: git status (and other read verbs) can run core.fsmonitor /…
9. [ ] T-5942: test-first: enumerate the verbs builder briefs and the agent contract use, make them the lane allow-list in fmguard, refuse every other sampo verb from a lane with one line naming the list
10. [ ] T-6041: SECURITY: core.worktree_id and lanes.review_tree run unhardened git inside a lane after…
11. [ ] T-6351: test-first: LaneRunnerNotVouched red on trunk (a lane-path runner setting FOREMAN_STATE is allowed today)
12. [ ] T-6351: _plugin_runner compares realpaths against the main checkout and the installed plugin root only; adversary review
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:58Z created
- 2026-11-29T16:02:47Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T16:36:37Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T17:07:27Z planning pass: wrote dissent from one model call
- 2026-11-29T17:07:34Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/sync.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py
- 2026-12-03T12:49:56Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Primary: T-3373 mirror-move containment.** `sync`'s mirror move (git mv + commit) resolved its repo from something other than the cwd's own toplevel. Likely candidates are the main-checkout path in `core.py`/`lanes.py`, `git --git-dir`, `-C <main>`, or `$FOREMAN_HOME`. Fix: every sampo-issued `gi…
- **The whole list as one "lane can't escape its worktree" hardening batch.** Related tasks are T-6041 (a single hardened git helper across `train._git`, `lanes`, `core`), T-6351 (`fmguard._plugin_runner` trusts only the main checkout's runner and the installed plugin), T-5942 (lane-callable sampo ve…
- **Narrow reading: T-3373 only, as a regression test plus a guard in `sync`.** Reproduce 63f19d902, a 6189-file commit on `foreman/build` made from a T-3342 lane. Add one check in the sync mirror-move code path and leave the git-call sweep to T-6041.
- **Forensic reading: audit or revert 63f19d902.** The request also covers deciding whether that commit on `foreman/build` must be reverted, alongside the code fix.
Approaches:
- **Toplevel assertion inside one hardened git helper.** Extend the T-6041 helper (`-c core.fsmonitor= -c core.hooksPath=/dev/null -c diff.external= --no-ext-diff`) with a `write=True` mode. That mode computes `--show-toplevel` from cwd and refuses `commit`/`mv`/`add`/`rm`/`update-ref` if `-C`, `--gi…
- **Lane-identity refusal at the CLI entry (`plugin/lib/sampo/cli.py`).** If cwd's toplevel is a `.claude/worktrees/*` lane, refuse any verb whose target checkout ≠ cwd toplevel. This sits alongside the T-5942 allow-list, where `sync` mirror moves are not lane-callable.
- **Fix only `sync`.** Replace its main-checkout path resolution (likely derived from `core.worktree_id` or the common git dir via `--git-common-dir`) with cwd toplevel. This is smallest, but leaves other writers open.
- **Guard-side (`fmguard.py`) refusal of git writes outside cwd.** This is weaker. T-5564 explicitly moved defence away from shell-text parsing, so the guard should not be the main fix.
Failure modes:
- **Wrong path API.** `--git-common-dir` or `core.worktree_id` returns the main repo for every linked worktree. Using it as "own repo" recreates the bug.
- **Untrusted toplevel resolution.** If the cwd-toplevel check itself runs unhardened `git rev-parse` inside the lane, the lane's `.git/config` (fsmonitor, hooksPath, per T-5927/T-6041) executes before the refusal.
- **Override paths that bypass the check.** `FOREMAN_HOME`/`FOREMAN_STATE`/`SAMPO_HOME` or `$HOME` can steer state, and a lane can run its own edited `plugin/bin/sampo` via `fmguard._plugin_runner` (T-6351). Either lets the lane bypass an in-process check, so the check must live in the trusted runner…
- **Breaking legitimate writes.** The main checkout's own sync legitimately commits mirror moves, and `lane land/accept/merge` intentionally writes main from a lead context. A blanket "never touch main" breaks those, so the refusal must key on caller identity (lane vs lead, `headless_pilot()`) rather…
## Dissent
- [x] rival reading: **Narrow reading: T-3373 only, as a regression test plus a guard in `sync`.** Reproduce 63f19d902, a 6189-file commit on `foreman/build` made from a T-3342 lane. Add one check in the sync mirror-move code path and leave the git-call sweep to T-6041. — answered: rejected: the narrow reading leaves the fix at sync alone, but the T-3373 criterion covers every sampo git commit or mv, not only sync's mirror move. A sync-only guard would fail that criterion. The …
- [x] rival reading: **Forensic reading: audit or revert 63f19d902.** The request also covers deciding whether that commit on `foreman/build` must be reverted, alongside the code fix. — answered: rejected: a revert or audit of 63f19d902 on foreman/build is outside every criterion, which test code behavior. Reverting a commit on a shared branch is hard to undo and outward-facing, so it needs t…
- [x] rival approach: **Toplevel assertion inside one hardened git helper.** Extend the T-6041 helper (`-c core.fsmonitor= -c core.hooksPath=/dev/null -c diff.external= --no-ext-diff`) with a `write=True` mode. That mode computes `--show-toplevel` from cwd and refuses `commit`/`mv`/`add`/`rm`/`update-ref` if `-C`, `--gi… — answered: adopted: one hardened git helper, built on the T-6041 flags (-c core.fsmonitor= -c core.hooksPath=/dev/null -c diff.external= --no-ext-diff), with a write mode that resolves the toplevel from the cwd…
- [x] rival approach: **Fix only `sync`.** Replace its main-checkout path resolution (likely derived from `core.worktree_id` or the common git dir via `--git-common-dir`) with cwd toplevel. This is smallest, but leaves other writers open. — answered: rejected: fixing only sync leaves other sampo git writers able to act on the main checkout, which the T-3373 criterion forbids. The approach also depends on deriving the main path from core.worktree_…
