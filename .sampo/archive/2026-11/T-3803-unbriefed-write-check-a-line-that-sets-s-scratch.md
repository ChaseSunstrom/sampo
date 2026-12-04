---
id: T-3803
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: [T-3799]
source: discovered
created: 2026-11-08T01:37:53Z
updated: 2026-11-08T04:45:28Z
base: 6d6084fffef12015fde69607cdced54cdfe414dc
base_tree: 281b9f00f686f147f55b9b5686c3a7921a29d74c
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-08T03:11:14Z
plan0_scope: []
lane_stop: merged 2026-11-08T04:44:06Z
lane_verified: 9b21736a01c8f1dee4ba26a972d6fc0baf15287c
verified: strong
unproven: [meaning]
---
# Ward: a value spelled like a variable's name (tier=S) no longer makes $S unknown, so a scratch write through it isn't refused as a project edit
## Raw request
> Unbriefed write check: a line that sets S=<scratch dir>; then writes four quoted heredocs to $S/… (bodies holding apostrophes, backticks and parentheses) and ends in cd <repo> && sampo task set … --file $S/… was refused: $S read as not known before it runs (guessed <repo>/cat/…), while sampo guard try allows the same shape since it has no unbriefed context; find which body text loses S (repro: the session's 2026-11-08 00:4x refusal, guard mine), and make sampo guard try run the unbriefed check too so it can reproduce these
## Interpretation
A variable the line sets once (S=<scratch>) stays known when a later word only spells its name as a value (tier=S, --kind=S), so a write to $S/… isn't guessed onto the project and refused while no task is active. Names a builtin can really set (read S, for S in, printf -v S) still make it unknown.
## Assumptions (confidence)
## Acceptance criteria
- [x] S=/tmp/x; echo > $S/a; sampo task set T-1 tier=S | tail -1 (and a --kind=S after a heredoc) is allowed with no active task; read S and for S in still make $S unknown — verify with `nice -n 10 python3 plugin/tests/run.py test_guard -k prefix_var_survives`
- [x] The guard suites stay green — verify with `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_evasions test_guard_hardening`
## Non-goals
- An argument spelled S=1 to a command (echo S=1 | cat) still counts as a bare S: harmless over-caution, and rare.
## Approach (options → choice → why)
1. Exclude a word right after = from _prefix_vars' bare-name counts (one lookbehind character).
2. Count only words in positions that can set a name (after read, for, printf -v, getopts, mapfile …): precise, but a list to keep in step with bash's builtins, and the counts rule exists because such a list is easy to get wrong.
3. Leave the counts and have the unbriefed check skip scratch-looking guesses: hides the cause, and a guess onto the project is the guard's whole point.

Choice 1 (90%): the smallest change at the cause; a value after = can't set a name (a nameref's declare -n is already the caller's refusal), and every other bare word still counts.
## Risks and rollback
## Execution prompt
## Steps
1. [x] counts skip values after = and quoted text; tests both ways
## Resume here
## Docs impact
none: a guard rule
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k prefix_var_survives` → ✗ exit 1 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: KnownVars 0s) / FAILED (1 classes: test_guard.KnownVars) [ran] [tree d62d39a92dce] [world 3c28630d6b] (2026-11-08T03:11:28Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k prefix_var_survives` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: KnownVars 0s) / OK [ran] [tree 7ff20a6a1d36] [world 3c28630d6b] (2026-11-08T03:11:36Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k prefix_var_survives` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: KnownVars 0s) / OK [ran] [tree 7ff20a6a1d36] [world 3c28630d6b] (2026-11-08T03:12:12Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_evasions test_guard_hardening` → exit 0 · Ran 49 tests in 16.1s (18 jobs, 16 at a time; slowest: Mutation 12s, SnapshotForms 3s, Hook 2s); 343 more green in the cache / OK [ran] [tree 7ff20a6a1d36] [world 3c28630d6b] (2026-11-08T03:12:29Z)
- `python3 plugin/tests/run.py test_guard -k prefix_var_survives` → ✗ exit 1 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: KnownVars 0s) / FAILED (1 classes: test_guard.KnownVars) (start tree + this task's tests) [ran] [tree 7ff20a6a1d36] [world 3c28630d6b] (2026-11-08T03:12:33Z)
- `python3 plugin/tests/run.py test_guard -k prefix_var_survives` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: KnownVars 0s) / OK [ran] [tree 7ff20a6a1d36] [world 3c28630d6b] (2026-11-08T03:12:33Z)
- (audit adversary) `tried six quoted second settings of S (eval, declare "S=…", export 'S'=, printf -v 'S', read -r "S", source <(…)): all still refused on the lane; only values after = and quoted data stop counting` → no issues [tree 7ff20a6a1d36] (2026-11-08T03:13:13Z)
- (audit intent) `the session's refused heredoc-and-tier=S line passes on the lane (refused on main), guard suites green` → no issues [tree 7ff20a6a1d36] (2026-11-08T03:13:13Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_guard -k prefix_var_survives` → exit 0 · Ran 1 tests in 15.8s (1 jobs, 16 at a time; slowest: KnownVars 0s) / OK [ran] [tree 7ebd9b967f98] [world 3c28630d6b] (2026-11-08T04:45:17Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_guard test_guard_pipes test_guard_evasions test_guard_hardening` → exit 0 · Ran 95 tests in 33.7s (23 jobs, 16 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 16s, Mutation 16s, GuardAgainstBash.test_every_form_that_runs_a_dangerous [ran] [tree 7ebd9b967f98] [world 3c28630d6b] (2026-11-08T04:45:17Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d40644b)` → as recorded before the merge, after lane tip 67d40644b [tree 7ebd9b967f98] (2026-11-08T04:45:17Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d40644b)` → as recorded before the merge, after lane tip 67d40644b [tree 7ebd9b967f98] (2026-11-08T04:45:17Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 67d40644b)` → as recorded before the merge, after lane tip 67d40644b [tree 7ebd9b967f98] (2026-11-08T04:45:17Z)
## Log
- 2026-11-08T01:37:53Z created
- 2026-11-08T01:45:05Z cause found: fmguard._prefix_vars keeps a NAME=literal only when NAME is written bare once in the whole line (counts[k] == 1); a later value spelled like the name (tier=S, --x=S) counts as a second bare S, so S is dropped and $S/... reads as unknown. Minimal repro (sampo guard try reproduces it; the guard-try clause of this brief is wrong): S=/tmp/x; echo > $S/a; echo tier=S | cat. Fix: a word right after = is a value and sets no name: the counts lookbehind gains = ((?<![\w/.=-])); declare -n's nameref is the caller's check
- 2026-11-08T01:46:06Z set title=Ward: a value spelled like a variable's name (tier=S) no longer makes $S unknown, so a scratch write through it isn't refused as a project edit
- 2026-11-08T02:32:52Z set depends_on=['T-3799']
- 2026-11-08T03:04:18Z lane: ~/.claude/foreman.lanes/T-3803 on foreman/T-3803
- 2026-11-08T03:11:12Z planned: it has criteria and steps
- 2026-11-08T03:11:14Z focused
- 2026-11-08T03:11:14Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T03:26:48Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 2 probe(s) of the whole red gate
    WARN  footprint            descriptions chars 4237 -> 4345 (+2%) over the last ship (past 2% for chars, 15% for a hook's ms): cut as much elsewhere in the same unit; only a cut pays for growth
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×9; reword the description or retire it
    WARN  state size           foreman-4a056f 5736 MB (most in exam: 5015 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 376k over 7652 replies → sessions compact late: your settings set a 1.0M compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 20 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 40% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 112 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          407 unreleased CHANGELOG entries, 5 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  hook latency         SessionStart p95 155.6ms > 150ms
    
    fm doctor: FAILED (59 pass, 16 warn, 1 fail)
- 2026-11-08T04:44:06Z merged foreman/T-3803 in merge train
- 2026-11-08T04:45:18Z verified: the full suite is green on dc198871b, which contains 9b21736a0
- 2026-11-08T04:45:24Z done
- 2026-11-08T04:45:27Z committed 765a22b77 (1 file)
- 2026-11-08T04:45:28Z lane removed: ~/.claude/foreman.lanes/T-3803
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-1480-review: Verdict: changes needed.** This was a read-only review: I could not run anything, so neither finding has been executed against the guard. Both co…
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-3795 [FIX M, active, 1 steps] The Ward refused yeerr's 'R="sampo task dissent T-0046 resolve"; $R 1 "adopted: the…
- decision 2026-11-02: [costly] T-2663's credential-name exemption reverted; the bare-name refusal stays fail-closed
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The Ward keeps a variable set once on the line (S=<scratch folder>) known when a later word only spells its name as a value (tier=S, --kind=S) or inside quoted text (a sed script's 'S = 2'), so a scratch write through $S/… is no longer refused as a project edit; a quoted name a builtin really sets (read "S", declare "S=…") still makes it unknown (T-3803)
TITLE: Ward: a value or quoted text spelled like a variable no longer hides it (T-3803)
LESSON: A conservative "name appears twice" rule must count only places that can set the name: values after = and quoted data never do, and counting them turns caution into false refusals.
NUMBERS: none: no metric moves
DOCS: none: a guard rule
## Measurements
none: no metric moves
## Lessons
- A conservative "name appears twice" rule must count only places that can set the name: values after = and quoted data never do, and counting them turns caution into false refusals.
## Plan gaps
- failed first: step 1 counts skip values after = and quoted text; tests both ways
## Files touched
- CHANGELOG.md
- plugin/tests/test_guard.py
