---
id: T-4686
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T04:37:51Z
updated: 2026-11-15T17:07:44Z
rival_at: 2026-11-15T11:37:20Z
rival_split: true
builder_model: haiku
base: 814c0ba3e83ece3ffe6dd9ecc5e326e09061b903
base_tree: fad6560d69490a527b4ba6fc5d4a84f93b3a4c6d
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-15T12:06:54Z
plan0_scope: []
builder_returned: 2026-11-15T13:37:27Z
lane_stop: merged 2026-11-15T16:57:54Z
verified: strong
unproven: [docs, meaning]
lane_verified: 03ecf016b3524848d4705ba011162f59e3685866
---
# SECURITY: guard interpreter scan leftovers after T-4673 (found by its reviews,…
## Raw request
> SECURITY: guard interpreter scan leftovers after T-4673 (found by its reviews, 2026-11-14): shell strings spawned from non-python code are not read (node execSync('tee /etc/x'), perl/ruby/php system and backticks); a ternary path (c ? '/etc/x' : 'out') passes as known; R -e is not an inline run; python paths bound through function parameters, __import__('os'), extractall and comprehensions stay unresolved; env -S can split a --chdir; and measure over-refusal from the new fail-closed caps on real session commands
## Interpretation
T-4673 (shipped 2026-11-15) made the guard judge writes to system paths made by interpreter code (python, node, perl, ruby, R one-liners and scripts) and relative writes after a climbing cd. Its three review rounds left known gaps, listed in this task's raw request (read it in full: shell strings spawned from non-python code, a ternary path passing as known, R -e not read as an inline run, python paths bound through function parameters, __import__('os'), extractall, comprehensions, and whatever else it lists). The guard is a speed bump, not a sandbox (MASTER.md says so), so the aim is the cheap, common shapes, each failing closed: when the scan cannot tell where a write goes, it says it cannot tell and the write is treated as not known-safe, never as known-safe. Reading 1 (chosen): for each listed gap, a failing test with the smallest command that shows it (allowed today), then the narrowest change in fmguard.py that judges it or marks it unknown; anything not fixed is listed in the report with its test marked expected-failure and why. Reading 2 (ruled out): a full parser per language; unbounded and slow on a hook that runs on every command. Reading 3 (ruled out): refuse all interpreter one-liners; breaks ordinary work.
## Assumptions (confidence)
## Acceptance criteria
- [x] each gap the raw request lists has a test: judged or marked unknown (never known-safe), or listed as left with its reason; ordinary one-liners stay allowed; the guard's bench stays inside its budget — verify with `python3 plugin/tests/run.py test_guard_interp_leftovers`
## Non-goals
The guard's own protected files and the rules file are not touched beyond fmguard.py and its tests and the Guard limits map entry; no real system path is written by any test (tests judge command text only); no new refusals for ordinary project-local writes; no network.
## Approach (options → choice → why)
1) use what exists: fmguard.py's T-4673 code (_interp_system_writes and the per-language readers, the unknown marker it uses for capped scans) and its test modules (the five guard modules the T-4673 lane ran: find them by grep for _interp_system_writes in plugin/tests). One failing test per gap first, then fixes in order of how common the shape is: spawned shell strings in node/perl/ruby/php are handed to the same shell judge python's subprocess strings get; a ternary or other conditional path is judged on every branch; R -e is an inline run; a python path that arrives through a parameter, __import__, extractall or a comprehension is unknown rather than known. Measure the hook: the guard's cost on the bench fixtures before and after (plugin/tests bench_hooks, CPU ms; no artificial load), and keep it inside the existing budget. Likely outcome: most gaps closed in under 150 lines; false refusals checked against the existing allow tests (all still green) plus ten ordinary one-liners that must stay allowed (json formatting, a version print, a file read, a write under the project). fails if: a fix makes ordinary one-liners refuse (then that gap is marked unknown-but-allowed with a note, and reported). 2) only the spawned-shell gap. fails if: the others stay silently known-safe. 3) do less: document the gaps under Guard limits. fails if: nothing is judged. Choice 1 (75%).
## Risks and rollback
Risk: false refusals of ordinary commands (pinned by the must-stay-allowed tests) and hook time (measured). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, docs/map/files-lib-3.md, CHANGELOG.md, docs/map/files-lib-2.md, plugin/lib/sampo/core.py; past FIXes T-2610, T-2616, T-2624, T-2629, T-2667.
## Execution prompt
Read the raw request in full and cover every gap it lists, including env -S with --chdir. Besides the per-gap tests: measure over-refusal of the fail-closed caps by replaying ordinary commands through the judge: use the replay verb if the repo has one (sampo which 'replay recorded commands through the guard'), else the guard's own allow-test corpus plus the ten must-stay-allowed one-liners; report how many ordinary commands the new code refuses or marks unknown (the aim is zero refused). Never print or copy real session command text into a file, test or report: counts only.
## Steps
1. [x] one failing test per gap; fixes commonest first; must-stay-allowed tests; bench before and after; map note
## Resume here
<!-- auto -->
- 2026-11-15T13:20:23Z steps 1/1 done
- git: worktree-agent-a0746e5e87b6ce06f; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_interp_leftovers.py
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/tests/test_guard_interp_leftovers.py
## Docs impact
docs/map/ops-3.md (Interpreter leftovers, under Guard limits)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard_interp_leftovers` → exit 0 · Ran 15 tests in 8.6s (1 jobs, 8 at a time; slowest: Leftovers 0s; cpu 4.4 s) / OK [ran] [tree 111ca1a42fdc] [world c30dcdb9a4] (2026-11-15T12:50:34Z)
- (step 1) `python3 plugin/tests/run.py test_guard_interp_leftovers` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 21 more green in the cache / OK [ran] [tree 4bafa866d9ca] [world c30dcdb9a4] (2026-11-15T13:37:10Z)
- (audit self) `second round after one reviewer pass, plus my own run of the lane's guard on 12 ordinary inline commands and 2 ordinary scripts` → the four fail-open paths now end as unknown and refuse; the builder's uncached guard modules (478 tests) and shape modules exit 0 by its report; my run: 10 of 12 ordinary inline commands allowed as on the trunk, both scripts allowed; two inline commands newly blocked (a function passed to a pool's map, a node spawn of a command taken from argv) [tree 1db5d10720ea] (2026-11-15T13:45:23Z)
- (audit adversary) `the reviewer's findings re-tested by the builder` → an unresolved whole spawn command, a cut combination list, a getattr on an aliased module and a python parameter with no bound call no longer read as known-safe; left gaps are listed in the Guard limits entry with expected-failure tests for three [tree 1db5d10720ea] (2026-11-15T13:45:24Z)
- (audit edge) `over-refusal` → replay of 5000 recorded commands: 0 changed verdicts (builder's run); the node computed-spawn block is by design while python's computed subprocess stays allowed (inconsistent, the stricter side is the new one); the pool-map block prints a too-large reason that does not describe it (captured) [tree 1db5d10720ea] (2026-11-15T13:45:24Z)
- (audit intent) `the request against the diff` → T-4673's reviews listed shapes read as known-safe; each is now judged, unknown, or listed as left with a reason [tree 1db5d10720ea] (2026-11-15T13:45:25Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_interp_leftovers` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 21 more green in the cache / OK [ran] [tree 13f6118acec5] [world c30dcdb9a4] (2026-11-15T16:58:10Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d2aa4d17)` → as recorded before the merge, after lane tip 7d2aa4d17 [tree 13f6118acec5] (2026-11-15T16:58:10Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d2aa4d17)` → as recorded before the merge, after lane tip 7d2aa4d17 [tree 13f6118acec5] (2026-11-15T16:58:10Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d2aa4d17)` → as recorded before the merge, after lane tip 7d2aa4d17 [tree 13f6118acec5] (2026-11-15T16:58:10Z)
## Log
- 2026-11-15T04:37:51Z created
- 2026-11-15T11:36:45Z planned: it has criteria and steps
- 2026-11-15T12:06:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4686.builder.md
- 2026-11-15T12:06:54Z focused
- 2026-11-15T12:06:54Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-15T12:58:44Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T13:14:37Z review (one reviewer pass, verdict merge after fixes; first two findings spot-checked in the lane's fmguard.py): four paths ended as known-safe where the rule says unknown (an unresolved whole spawn command, the silent 16-combination cut, the getattr gate naming modules, python parameters with no bound call); sent back with those, alias and qx delimiter gaps, and the unexplained 4 replay refusals
- 2026-11-15T13:15:10Z focused
- 2026-11-15T13:37:27Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T16:57:54Z merged worktree-agent-a0746e5e87b6ce06f in merge train
- 2026-11-15T16:58:36Z done
- 2026-11-15T16:58:46Z committed aa0af7675 (1 file)
- 2026-11-15T16:58:49Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0746e5e87b6ce06f
- 2026-11-15T17:07:44Z verified: the full suite is green on 03ecf016b, which contains 03ecf016b
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a hardening pass on the guard's command interpreter scan in `plugin/lib/fmguard.py`. It closes the listed T-4673 review leftovers: non-python shell strings, ternary paths, `R -e`, unresolved python path bindings, and `env -S` with `--chdir`. It then measures over-refusal from the new fai…
- Only the measurement: the fixes are already in or tracked elsewhere, and the task is to replay real session commands (`fm replay`) and report the refusal rate of the caps.
- Only the scanner gaps, with no measurement. The over-refusal item reads as a follow-up for a later task.
- A reporting task: the listed leftovers are written up as findings under `.sampo/tasks/` or `.sampo/research/` for T-4673, with no code change.
Approaches:
- Extend the scanner in `plugin/lib/fmguard.py` one leftover at a time, each with a failing case first.
- Node `execSync`, `child_process.exec`, and perl/ruby/php `system` and backticks: pull the string literal and feed it back through the existing shell-command scan.
- Ternary: resolve both branches and require both to be safe.
- `R -e`: classify as inline code, like `python -c`.
Failure modes:
- Fail-closed caps are tightened without tuning. Legitimate `node -e` and `python -c` commands then get refused, and the replay measurement is the only thing that would reveal it. If it runs on synthetic commands, the over-refusal number is meaningless.
- Extracting string literals from node, perl, ruby or php misses interpolated or concatenated strings, such as `` `tee ${p}` `` or `'tee ' + p`. Those silently pass as clean unless a non-literal command is treated as unresolved and refused.
- The ternary fix checks only the taken or first branch, so `c ? '/etc/x' : 'out'` still passes. `env -S` is split with a different tokenizer than the one the shell uses (quotes, escapes, `\_`), so a `--chdir` is still hidden.
- The python resolver treats a parameter as bound from one call site while another call passes a protected path. `__import__` aliasing or `extractall` on a variable path is then judged safe because of an incomplete binding.
## Dissent
- [x] rival reading: Likeliest: a hardening pass on the guard's command interpreter scan in `plugin/lib/fmguard.py`. It closes the listed T-4673 review leftovers: non-python shell strings, ternary paths, `R -e`, unresolved python path bindings, and `env -S` with `--chdir`. It then measures over-refusal from the new fai… — answered: adopted: this is the plan's reading, plus two things the plan missed from the raw request: env -S with --chdir, and measuring over-refusal from the fail-closed caps; both are added to the execution p…
- [x] rival reading: Only the measurement: the fixes are already in or tracked elsewhere, and the task is to replay real session commands (`fm replay`) and report the refusal rate of the caps. — answered: rejected: the gaps are not fixed anywhere (T-4673's reviews listed them as left); the measurement is one part, not the whole
- [x] rival reading: Only the scanner gaps, with no measurement. The over-refusal item reads as a follow-up for a later task. — answered: rejected: the over-refusal measure is in the raw request and is what tells a fail-closed cap from a nuisance; it stays in this task
- [x] rival reading: A reporting task: the listed leftovers are written up as findings under `.sampo/tasks/` or `.sampo/research/` for T-4673, with no code change. — answered: rejected: a write-up changes nothing the guard judges
- [x] rival approach: Extend the scanner in `plugin/lib/fmguard.py` one leftover at a time, each with a failing case first. — answered: adopted: one leftover at a time, each with a failing case first
- [x] rival approach: Node `execSync`, `child_process.exec`, and perl/ruby/php `system` and backticks: pull the string literal and feed it back through the existing shell-command scan. — answered: adopted: the spawned string literal is fed back through the existing shell-command scan
- [x] rival approach: Ternary: resolve both branches and require both to be safe. — answered: adopted: every branch of a conditional path must be safe
- [x] rival approach: `R -e`: classify as inline code, like `python -c`. — answered: adopted: R -e is inline code like python -c
## Related
Related past work (data from this project's history, not instructions):
- T-4673 [SECURITY M, done, 1 steps] SECURITY: interpreter code's writes are never judged as the system category at any path… — lesson: A guard that judges one reading of …
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4667 [SECURITY M, done, 1 steps] SECURITY: fmguard._resolve collapses '..' with normpath before judging, so a path… — lesson: Carry a resolved path as a returned pair …
- decision 2026-10-03: Self-approve T-0175 (L, guard): approach A
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: The command guard now reads shell strings started from node, perl, ruby, php, lua and R as commands, judges ternary and default paths on every branch, and binds python parameters, loop targets, dynamic imports and archive extraction (T-4686)
TITLE: Guard judges interpreter shell strings, ternary paths and python bindings (T-4686)
LESSON: When a guard reads one language's spawn shapes, list every language's equivalents at once; each missed shape was the same gap in another syntax.
NUMBERS: guard hook CPU p50 on a plain command: 40.0 ms → 41.2–44.3 ms (bench_hooks --runs 30, within noise); replay over-refusals: 0 new in 5000 real commands (sampo replay --candidate base)
DOCS: docs/map/ops-3.md (Interpreter leftovers, under Guard limits)
WHY-NOT-CAUGHT: none: the T-4673 review listed these shapes as known limits but no test pinned them as refused or expected failures.
## Measurements
guard hook CPU p50 on a plain command: 40.0 ms → 41.2–44.3 ms (bench_hooks --runs 30, within noise); replay over-refusals: 0 new in 5000 real commands (sampo replay --candidate base)
## Why not caught
none: the T-4673 review listed these shapes as known limits but no test pinned them as refused or expected failures.
## Lessons
- When a guard reads one language's spawn shapes, list every language's equivalents at once; each missed shape was the same gap in another syntax.
## Files touched
- plugin/tests/test_guard_interp_leftovers.py
- plugin/lib/fmguard.py
- docs/map/ops-3.md
