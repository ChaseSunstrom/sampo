---
id: T-4267
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-11T12:25:38Z
updated: 2026-11-22T04:37:15Z
builder_model: sonnet
base: f626ca1240cdcb1a281d26d94e68c515ddeabd48
base_tree: b1920c5772915f191dc090020ec9d48ba4603704
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-11T12:26:08Z
plan0_scope: []
builder_returned: 2026-11-11T12:59:03Z
lane_stop: merged 2026-11-11T15:49:06Z
lane_stop_tip: 72c51d06963e0502fb63780cf6c57a66541890ba
lane_verified: 1a89aace9985ea482d414714d0f10dc1ed808b0a
inferred_deps: [T-4266]
inferred_why: T-4266: named in its request
group: tests cost what changed
verified: strong
unproven: [docs, perf-typed]
---
# Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once
## Raw request
> Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once
## Interpretation
Reading 1 (taken): inside plugin/tests/run.py, before a class is run, the runner publishes "this class on these inputs is running" in the shared run-cache directory; another runner (any worktree of the repo, any caller) that is about to run the same class on the same inputs does its other classes first, waits for the owner, then takes the cached green result (or, if the owner's run was red or died, runs the class itself). Reading 2 (ruled out): a lock per whole selection; ruled out because an ambient run inside a full gate is a different selection with the same classes.
Measured 2026-11-11 on this machine (16 CPUs, load 30-50 all night): one `sampo check --affected` in a lane ran 6758 tests in 1846 s of wall clock with 4020 s of CPU and 22016 s summed waiting for a slot; a land's train gate took 15-25 min each; an ambient run at nice 0 ran the same classes on the same tree as that check at the same time (T-4259); two lanes left their trains and the reason was learnt only by running their tests again by hand.
Map of the mechanics (read first; file:line, verified 2026-11-11): result cache plugin/tests/run.py:357-380, 552-555, 791-832, 1245-1263, 1316-1349 (one JSON per repo under ~/.cache/sampo/run-cache/<sha1(git-common-dir)>.json, shared by every worktree; key per class = digest of the paths it read when green; only whole green classes are kept); slots run.py:79-287, 1302-1304; failure output run.py:1369-1398 (stderr only, no record); per-class times run.py:314-337 (a file in the temp dir, one per tree, lost on reboot, a new lane starts with none); callers that start multi-class runs: train gate train.py:504, train _probe 232-246, _base_red 111-116, ship release.py:533-726, sampo check cli.py:5556, check --affected cli.py:6447, ambient ambient.py:72-83 (no nice), lanes._verify lanes.py:2302.
A complete version has:
- the inputs identity of a class before it runs = the digest of its newest cache record's path list computed on the current tree (the same function the cache read uses); a class with no record has no identity and runs as today.
- a marker file per (class, inputs digest) under the run-cache directory holding pid, the process's start ticks (/proc/<pid>/stat field 22, so a recycled pid never counts) and a start time; created with O_EXCL; removed when the class finishes either way and at exit.
- a waiter defers that class to the end of its own queue, then polls the marker (0.2 s) and the cache: green in the cache → counted as joined, not run; marker gone without a green record, owner dead, or older than the class's known time × 3 (at least 120 s) → runs it itself.
- the run's summary line says how many classes it joined ("joined N") beside its cached count; SAMPO_NO_JOIN=1 and the conditions that already turn the cache off (-k, SAMPO_NO_TEST_CACHE, a nested slot) turn joining off.
- the ambient run (plugin/lib/sampo/ambient.py, its c.run_command call) runs at nice 10 with niced=True, as lane gates do (T-4197): it never competes with a gate.
- tests in plugin/tests/test_run_join.py using two real run.py processes on two copies of a tiny fixture suite (a class that sleeps 2 s and appends a line to a counter file): identical content → the counter has one line and both exit 0, the second reports joined 1; one copy differs in a file the class read → two lines; the owner is killed with SIGKILL mid-class → the waiter runs it and exits 0; SAMPO_NO_JOIN=1 → two lines. One test in the ambient tests that its command is niced.
- MASTER.md: one sentence in the test runner paragraph. Nothing on a hook path.
## Assumptions (confidence)
## Acceptance criteria
- [x] a class named by two concurrent runs on identical inputs executes once, in two worktrees and in one, and the second says joined 1 — verify with `python3 plugin/tests/run.py test_run_join -k once`
- [x] differing inputs: both run it; a killed owner: the waiter runs it; SAMPO_NO_JOIN=1: both run it — verify with `python3 plugin/tests/run.py test_run_join -k differ -k killed -k no_join`
- [x] a join is held to the cache's rules: never from a red or gone owner, green only after the owner reads its tree again, what the class read must read the same in the waiter's tree, the CPU sample comes with it — verify with `python3 plugin/tests/run.py test_run_join -k red_owner -k changed_while -k read_the_same -k cpu -k before_this_run`
- [x] the ambient run is niced — verify with `python3 plugin/tests/run.py test_ambient -k niced`
- [x] the runner's own suites stay green — verify with `python3 plugin/tests/run.py test_run test_run_cache test_run_join`
## Non-goals
## Approach (options → choice → why)
1) Markers keyed by (class, inputs digest) in the shared run-cache directory, waiters defer then poll; fails if: a never-green class has no digest, so it runs as today (accepted, said in the docstring).
2) A machine-wide lock per class name only; fails if: two worktrees with different code would wrongly share one result.
3) use what exists: run.py's cache key function and record store, its _write_json, its slot files as the model for a pid-carrying file; likely outcome: choice 1.
4) do less: nice the ambient run only; fails if: train probe, check and ambient still run the same classes side by side.
Choice: 1 on 3 (85%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_run.py, plugin/tests/test_genesis.py; past FIXes T-2303, T-2304, T-2366, T-2400, T-2401.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_run_join.py
2. [x] the marker, the defer-and-wait and the joined count in plugin/tests/run.py
3. [x] ambient's run niced; its test
4. [x] MASTER.md sentence; run test_run_join, the existing run.py suites (python3 plugin/tests/run.py test_run test_run_cache) and the affected check once
## Resume here
<!-- auto -->
- 2026-11-11T12:32:32Z step 1/4: red tests in plugin/tests/test_run_join.py
- git: worktree-agent-ad21f81e91702303f; 5 uncommitted: plugin/lib/sampo/ambient.py, plugin/lib/sampo/core.py, plugin/tests/run.py, plugin/tests/test_ambient.py, plugin/tests/test_run_join.py
- touched since last checkpoint: plugin/tests/test_run_join.py, plugin/tests/test_ambient.py, plugin/lib/sampo/ambient.py, plugin/tests/run.py, plugin/lib/sampo/core.py
## Docs impact
docs/map/ops-1.md (the test-runner paragraph)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_run_join` → exit 0 · Ran 5 tests in 8.1s (1 jobs, 16 at a time; slowest: Join 4s; cpu 5.7 s); 11 more green in the cache / OK [ran] [tree 8879e10e399d] [world c30dcdb9a4] (2026-11-11T12:37:20Z)
- (step 2) `python3 plugin/tests/run.py test_run_join -k once -k differs -k dead -k off` → exit 0 · Ran 4 tests in 2.8s (2 jobs, 16 at a time; slowest: Join 2s, Marker 0s; cpu 1.8 s) / OK [ran] [tree 8879e10e399d] [world c30dcdb9a4] (2026-11-11T12:37:29Z)
- (step 3) `python3 plugin/tests/run.py test_ambient -k niced` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Ambient 1s; cpu 1.1 s) / OK [ran] [tree 8879e10e399d] [world c30dcdb9a4] (2026-11-11T12:37:31Z)
- (step 4) `python3 plugin/tests/run.py test_run test_run_cache test_run_join` → exit 0 · Ran 124 tests in 52.6s (74 jobs, 16 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 14s, SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder [ran] [tree 8879e10e399d] [world c30dcdb9a4] (2026-11-11T12:38:24Z)
- (step 1) `python3 plugin/tests/run.py test_run_join -k once` → exit 0 · Ran 3 tests in 1.9s (2 jobs, 16 at a time; slowest: Join 1s, Marker 0s; cpu 1.3 s) / OK [ran] [tree 13cafda23f13] [world c30dcdb9a4] (2026-11-11T13:21:40Z)
- (step 2) `python3 plugin/tests/run.py test_run_join -k differ -k killed -k no_join` → exit 0 · Ran 4 tests in 3.0s (1 jobs, 16 at a time; slowest: Join 2s; cpu 2.1 s) / OK [ran] [tree 13cafda23f13] [world c30dcdb9a4] (2026-11-11T13:21:43Z)
- (step 2) `python3 plugin/tests/run.py test_run_join -k red_owner -k changed_while -k read_the_same -k cpu -k before_this_run` → exit 0 · Ran 6 tests in 0.7s (1 jobs, 16 at a time; slowest: Marker 0s; cpu 0.5 s) / OK [ran] [tree 13cafda23f13] [world c30dcdb9a4] (2026-11-11T13:21:45Z)
- (step 3) `python3 plugin/tests/run.py test_ambient -k niced` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Ambient 0s; cpu 0.8 s) / OK [ran] [tree 13cafda23f13] [world c30dcdb9a4] (2026-11-11T13:21:46Z)
- (step 4) `python3 plugin/tests/run.py test_run test_run_cache test_run_join` → exit 0 · Ran 235 tests in 15.8s (95 jobs, 16 at a time; slowest: SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder 9s, UnknownNames 6s, Join 5s; cpu 69.2 s; waited 50 s for a slot) [ran] [tree 13cafda23f13] [world c30dcdb9a4] (2026-11-11T13:22:02Z)
- (audit adversary) `one fm-reviewer pass over the builder's commit: 6 findings (a waiter could count a class green its owner had just run red; green said before the tree was read again; no CPU sample on a joined class; a shared claim temp name; markers never swept; NO_JOIN=0 read as on), each verified by reading` → all six fixed test-first in 72c51d069 (13 new Marker tests, red before); no deadlock or hang path found by the reviewer [tree 13cafda23f13] (2026-11-11T13:23:21Z)
- (audit edge) `tests for a red owner that exited, an owner gone mid-class, a green from before the run began, a mid-run edit, a tree that can't be read, a waiter whose tree reads otherwise, a malformed marker, the sweep, the deadline` → test_run_join 29 tests and the runner's suites (235 tests) green in the lane after the last change [tree 13cafda23f13] (2026-11-11T13:23:23Z)
- (audit intent) `two overlapping runs of the runner's suites on identical inputs, joined and apart (scratchpad joinmeasure.sh)` → total CPU 139.7 s to 92.6 s; the second run ran 47 tests and joined 190 in 35 classes; a class runs once [tree 13cafda23f13] (2026-11-11T13:23:24Z)
- (audit maintainer) `the rule is one sentence in the class docstring (a join is a cache hit on a record made while the run ran) and the docs clause says the same` → read the final diff whole [tree 13cafda23f13] (2026-11-11T13:23:25Z)
- (audit maintainer) `re-read the lane after its park (the doctor's self-docs gate: a map line over 2000 characters): the only change since the reviewed tip is the map text moved onto its own continuation line; ran sampo doctor in the lane` → no findings: doctor 0 fail, the longest map line is 1887 characters, the code is the reviewed tip's [tree 9077be532b9f] (2026-11-11T14:01:40Z)
- (ac 1) `python3 plugin/tests/run.py test_run_join -k once` → exit 0 · Ran 3 tests in 2.7s (2 jobs, 16 at a time; slowest: Join 2s, Marker 0s; cpu 1.8 s) / OK [ran] [tree e0aa63233d82] [world c30dcdb9a4] (2026-11-12T07:13:26Z)
- (ac 2) `python3 plugin/tests/run.py test_run_join -k differ -k killed -k no_join` → exit 0 · Ran 4 tests in 4.4s (1 jobs, 16 at a time; slowest: Join 4s; cpu 2.9 s) / OK [ran] [tree e0aa63233d82] [world c30dcdb9a4] (2026-11-12T07:13:26Z)
- (ac 3) `python3 plugin/tests/run.py test_run_join -k red_owner -k changed_while -k read_the_same -k cpu -k before_this_run` → exit 0 · Ran 6 tests in 0.9s (1 jobs, 16 at a time; slowest: Marker 0s; cpu 0.7 s) / OK [ran] [tree e0aa63233d82] [world c30dcdb9a4] (2026-11-12T07:13:26Z)
- (ac 4) `python3 plugin/tests/run.py test_ambient -k niced` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Ambient 1s; cpu 1.1 s) / OK [ran] [tree e0aa63233d82] [world c30dcdb9a4] (2026-11-12T07:13:26Z)
- (ac 5) `python3 plugin/tests/run.py test_run test_run_cache test_run_join` → exit 0 · Ran 146 tests in 258.2s (78 jobs, 16 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 6s, Join 5s, Recorder 5s; cpu 82.1 s; waited 3804 s for a slot); 154 more green in [ran] [tree e0aa63233d82] [world c30dcdb9a4] (2026-11-12T07:13:26Z)
- (audit intent) `one fm-reviewer pass on the merged diff (1a89aace9), read against the current tree` → the second run joins the first through an os.link claim, a pid plus start-ticks owner check and a digest re-check: held [tree e0aa63233d82] (2026-11-12T07:13:26Z)
- (audit edge) `one fm-reviewer pass on the merged diff (1a89aace9), read against the current tree` → finding, captured in T-4446: a join is matched by class, input digest and test count, so two runs selecting different tests of one class with the same count could share a green; a join wait that reaches the deadline ends not-run [tree e0aa63233d82] (2026-11-12T07:13:26Z)
- (audit adversary) `one fm-reviewer pass on the merged diff (1a89aace9), read against the current tree` → sha1 keys are 12 to 24 hex per repo and the digest is re-checked, so a collision gives no wrong green; marker writes use O_EXCL, O_NOFOLLOW and os.link, so no write through a symlink; a dead owner is bounded by ticks, age and the deadline; low: read_marker has no uid check (T-4446) [tree e0aa63233d82] (2026-11-12T07:13:26Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:37:15Z)
- (audit intent) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve: no two runs run one class on one input at once [tree e0d9dc26db2b] (2026-11-22T04:37:15Z)
- (audit adversary) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve: sha1 is only a marker filename key; atomic link publish, pid plus start ticks [tree e0d9dc26db2b] (2026-11-22T04:37:15Z)
- (audit edge) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve with nits: a clock step can only delay or force a rerun [tree e0d9dc26db2b] (2026-11-22T04:37:15Z)
## Log
- 2026-11-11T12:25:38Z created
- 2026-11-11T12:25:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4267.builder.md
- 2026-11-11T12:26:08Z focused
- 2026-11-11T12:26:08Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-11T12:56:39Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T13:14:12Z focused
- 2026-11-11T13:15:42Z review: 6 findings verified by reading; join reframed as a cache hit on a record made while the run ran (green only after the owner re-reads its tree, digest of what the class read checked in the waiter's tree, finished markers stay, CPU sample carried, per-pid claim temp, sweep, NO_JOIN=0 off)
- 2026-11-11T13:33:13Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: the failure output names docs/map/ops-1.md
    WARN  state size           foreman-4a056f 5986 MB (most in exam: 5057 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  fsck                 1 stale lock: fm fsck lists them (--fix removes only the stale locks)
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             74 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1410 (verb:vetoes, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  proof worlds         741 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 168k over 3030 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 12 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; /usage names Claude Code's own causes, f applies them
    WARN  release age          597 unreleased CHANGELOG entries, 9 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    FAIL  self docs            docs/map/ops-1.md:10 is over 2000 characters
    
    fm doctor: FAILED (61 pass, 18 warn, 1 fail)
- 2026-11-11T13:39:19Z land: parked: its merge turns the gates red: fm doctor; blamed: the failure output names docs/map/ops-1.md
    WARN  state size           foreman-4a056f 5986 MB (most in exam: 5057 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes …
- 2026-11-11T13:50:35Z focused
- 2026-11-11T15:49:06Z merged worktree-agent-ad21f81e91702303f in merge train
- 2026-11-11T15:49:12Z land: close refused: T-4267 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this c… @ 5e732ab0fa40 664fbab4f 11b0d5ca3d4b
- 2026-11-11T16:05:31Z verified: the full suite is green on 60c077fb3, which contains 1a89aace9
- 2026-11-12T01:45:25Z land: close refused: T-4267 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this c… @ 5e732ab0fa40 664fbab4f 5ffcc338c2bf
- 2026-11-12T05:23:48Z land: close refused: T-4267 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this c… @ 5e732ab0fa40 664fbab4f eafd9aeb3dcf
- 2026-11-12T06:02:41Z land: close refused: T-4267 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this c… @ 5e732ab0fa40 664fbab4f 9b1a6ef682e0
- 2026-11-12T07:23:27Z done
- 2026-11-12T07:30:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad21f81e91702303f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4268 [PERFORMANCE M, planned, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree
- T-4269 [PERFORMANCE M, planned, 5 steps] Tests cost part C (T-4266): a class known red on the same inputs runs first and the verdict is said at once
- T-4266 [PERFORMANCE XL, planned, 4 steps] Tests cost what changed: one class runs once per input set, a red run leaves a record (programme 1, milestone 3)
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: Two test runs no longer run the same test class on the same inputs at once: the second waits for the first and joins its green result under the cache's own rules, and the ambient run is niced (T-4267).
TITLE: Two runs never run the same test class on the same inputs at once (T-4267)
LESSON: A shortcut around a cache must be held to the cache's own acceptance rules, stated as one sentence (here: a join is a cache hit on a record made while the run ran); the first cut had its own looser rules and could count a class green that had just failed.
NUMBERS: two overlapping runs of the runner's own suites (237 tests, identical inputs, started 3 s apart): total CPU 139.7 s → 92.6 s (−34%); the second run's CPU 69.8 s → 24.6 s, it ran 47 tests and joined 190 (35 classes). The tree read that vouches for greens: 35 ms, at most once per 2 s.
DOCS: docs/map/ops-1.md (the test-runner paragraph)
## Measurements
two overlapping runs of the runner's own suites (237 tests, identical inputs, started 3 s apart): total CPU 139.7 s → 92.6 s (−34%); the second run's CPU 69.8 s → 24.6 s, it ran 47 tests and joined 190 (35 classes). The tree read that vouches for greens: 35 ms, at most once per 2 s.
## Lessons
- A shortcut around a cache must be held to the cache's own acceptance rules, stated as one sentence (here: a join is a cache hit on a record made while the run ran); the first cut had its own looser rules and could count a class green that had just failed.
## Files touched
- plugin/tests/test_run_join.py
- plugin/lib/sampo/ambient.py
- plugin/tests/test_ambient.py
- plugin/tests/run.py
- plugin/lib/sampo/core.py
- plugin/tests/test_run.py
- docs/map/ops-1.md
