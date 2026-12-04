---
id: T-6683
type: FIX
tier: M
status: dropped
priority: normal
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_cases.py, plugin/tests/test_guard_overrefusal.py, plugin/tests/fixtures/guard_allow.jsonl]
depends_on: []
source: discovered
created: 2026-11-26T01:50:24Z
updated: 2026-12-03T07:40:47Z
asked: derived
batch: [T-3743, T-3912]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_guard_cases.py plugin/tests/test_guard_overrefusal.py, python3 -m pytest -q plugin/tests/test_guard_evasions.py]
rival_at: 2026-12-02T11:15:23Z
rival_split: true
lane_branch: foreman/T-6683
base: 411e87d4ae7393ee55d0b9d3c58b2e741c69f9d2
base_tree: 5ad6a2e0d8b3b09578d1b263a20bef22cfc69166
lane_born: 2026-12-02T16:30:29Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T16:30:33Z
plan0_scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_cases.py, plugin/tests/test_guard_overrefusal.py, plugin/tests/fixtures/guard_allow.jsonl]
builder_model: haiku
paused_tree: d421bb046ade51ea22b9b61a183564adca4ea0c7
run_kept: ~/.claude/foreman.lanes/T-6683
parked_tip: 411e87d4ae7393ee55d0b9d3c58b2e741c69f9d2
parked_for: T-10114
---
# Batch: Ward refuses the common idiom IFS=: rea…; Guard: 'IFS may be changed on a line th…
## Raw request
> T-3743: FIX: Ward refuses the common idiom IFS=: read a b c <<< "$x" as 'IFS may be changed on a line that splits words on it' (a yeerr session, 2026-11-07 22:25, inside a for loop): an IFS= prefix on read (or any non-special builtin or program) lasts only for that command and never changes how the rest of the line splits; refuse only a bare IFS= assignment, an export, or a prefix on a special builtin (eval, export, readonly, set, …) followed by unquoted expansions
> T-3912: Guard: 'IFS may be changed on a line that splits words' fired 4 times on lines naming no IFS (a $S/prev/... mkdir and git line); reproduce as a FORMS row in test_guard_diff.py and narrow _ifs_unreadable's _name_computed branch (fmguard.py:954-974)
## Interpretation
Reading 1: do T-3743, T-3912 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6683. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3743: Ward refuses the common idiom IFS=: read a b c <<< "$x" as 'IFS may be changed on a line... works — verify with `python3 plugin/tests/run.py test_guard_diff -k IfsPrefixOnRead`
- [ ] T-3912: Guard: 'IFS may be changed on a line that splits words' fired 4 times on lines naming no... works — verify with `python3 plugin/tests/run.py test_guard_diff -k IfsNoNameFalsePositive`
## Non-goals
## Approach (options → choice → why)
1. use what exists: narrow the _name_computed branch of _ifs_unreadable (fmguard.py:954-974) so it fires only on a bare IFS= assignment, an export, or a prefix on a special builtin followed by unquoted expansions; fails if: the narrowed branch still matches a line that names no IFS. 2. do less: fix only the T-3912 false positives and leave the IFS= prefix on read refused; likely outcome: T-3743 stays open and the idiom IFS=: read a b c <<< "$x" keeps being refused. 3. rewrite the detector on the AST; fails if: it changes word-splitting replays beyond these two tasks and the full gate regresses. Choice 1 (65%): the existing branch is where both false positive and false refusal come from, so narrowing it fixes both with the smallest diff.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/tests/test_guard_option_inventory.py; past FIXes T-3538, T-6668, T-6689, T-8406, T-8892.
## Execution prompt
## Steps
1. [x] T-3743: Ward refuses the common idiom IFS=: read a b c <<< "$x" as 'IFS may be changed on a line…
2. [x] T-3912: Guard: 'IFS may be changed on a line that splits words' fired 4 times on lines naming no…
## Resume here
<!-- auto -->
- 2026-12-02T16:44:52Z step 1/2: T-3743: Ward refuses the common idiom IFS=: read a b c <<< "$x" as 'IFS may be changed on a line…
- git: foreman/T-6683; 1 uncommitted: plugin/tests/test_guard_overrefusal.py
- touched since last checkpoint: ~/.cache/t6683/probe6.py, ~/.cache/t6683/extract3.py, ~/.cache/t6683/probe7.py, ~/.cache/t6683/dump.py, ~/.cache/t6683/probe8.py, ~/.cache/t6683/probe9.py, plugin/tests/test_guard_overrefusal.py
- failures met: terminated timeout 0 grep -rn -o '.\{0,0\}ifs=: read a b c.\{0,0\}' bzbnab0m.txt | head -…; terminated timeout 0 grep -rhoe ".{0,0}ifs=[^ ]{0,0} ?read.{0,0}" --include=*.jsonl --inc…
## Docs impact
## Verification evidence
- (step 1) `python3 -m pytest -q plugin/tests/test_guard_overrefusal.py -k IfsPrefixOnRead` → exit 0 · ..                                                                  [100%] / 2 passed, 75 deselected, 5 subtests passed in 0.23s [ran] [tree d421bb046ade] [world c30dcdb9a4] (2026-12-02T16:47:05Z)
- (step 2) `python3 -m pytest -q plugin/tests/test_guard_evasions.py` → exit 0 · ...................                     [100%] / 34 passed, 3 skipped, 303 subtests passed in 6.54s [ran] [tree d421bb046ade] [world c30dcdb9a4] (2026-12-02T16:47:13Z)
## Log
- 2026-11-26T01:50:24Z created
- 2026-11-27T15:19:50Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T15:19:58Z planning pass: scope plugin/lib/fmguard.py, plugin/tests/test_guard_cases.py, plugin/tests/test_guard_overrefusal.py, plugin/tests/fixtures/guard_allow.jsonl
- 2026-12-02T16:30:20Z planning pass: wrote dissent from one model call
- 2026-12-02T16:30:29Z lane: ~/.claude/foreman.lanes/T-6683 on foreman/T-6683
- 2026-12-02T16:30:33Z focused
- 2026-12-02T16:30:33Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T16:30:55Z focused
- 2026-12-02T16:47:24Z blocked: T-3912 unmet: its narrowing criterion needs a reproducer that is not on trunk (mkdir/git shapes pass; only recorded S/prev refusal is IFS text inside a nested python3 -I -c body). T-3743 done: regression pin IfsPrefixOnRead in test_guard_overrefusal.py, 109 + 34 pass. Uncommitted in lane. test_guard_diff -k names in the criteria do not exist.
- 2026-12-03T07:31:09Z lane removed: ~/.claude/foreman.lanes/T-6683 (branch foreman/T-6683 kept: not merged)
- 2026-12-03T07:40:47Z dropped: T-3743 already fixed on trunk by T-3799: fmguard.py _IFS_FOR_READ (line 2680) scopes an IFS= prefix to read, and plugin/tests/test_guard_pipes.py:87 pins the exact loop line (21 passed on foreman/build); the lane's pin test passes with no code change. T-3912 has no reproducer: mkdir/git $S/prev shapes pass (lane test 2 passed), only a nested python3 -c body was ever refused, and the criteria name test_guard_diff -k tests that do not exist. WIP pin test kept on branch foreman/T-6683 and at ~/.cache/claude-ops/handclose/T-6683/wip.patch
## Follow-ups captured
- [captured T-10322] FIX: FIX: test_guard PluginChanges (fm run --service=$S expected category system, got pipe-shell) and DataPythonAfter (BASH_ENV= prefixed curl|python3 expected system) fail in the full suite; fmguard.py and test_guard.py unchanged by T-4151 (f-598678d2 discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Both tickets are one fix in `_ifs_unreadable` (`plugin/lib/fmguard.py:954-974`): the guard's "IFS may be changed on a line that splits words" check over-fires. T-3743 is a false positive on `IFS=: read a b c <<< "$x"`, where a prefix assignment on a non-special command is scoped to that command. T-…
- Alternative: two separate changes, one for the prefix-scoping rule and one for the `_name_computed` narrowing, each with its own test. The shared function makes this riskier, since the second fix could re-open what the first closes.
- Alternative: T-3912 is only a regression test (a FORMS row in `test_guard_diff.py`) because the `_name_computed` behaviour is already correct. This is less likely, since the ticket explicitly says to narrow the branch.
- Alternative: the guard's message or severity changes, for example a warn instead of a refuse for the uncertain case, without changing detection. This is unlikely, because both tickets describe the detection as wrong.
Approaches:
- Make `_ifs_unreadable` classify each command's leading assignments. A prefix `IFS=` on a non-special builtin or program is ignored. Refuse only a bare `IFS=` statement, `export IFS`, or a prefix on a special builtin (eval, export, readonly, set, `.`, `:` and the rest of the POSIX list) when unquote…
- Narrow the `_name_computed` branch so it fires only when the assignment target's name is actually computed (`$v=...`, `${x}=...`, `eval "$n=..."`) and can really resolve to IFS. A `$S/prev/...` path argument is not an assignment target and must not match. Anchor the match on the command-word and as…
- Write the FORMS rows in `plugin/tests/test_guard_diff.py` first, from the real failing lines: the `IFS=: read a b c <<< "$x"` line inside a `for` loop, the `$S/prev` mkdir line, and the git line. Add refusal rows that must stay refused (bare `IFS=:`, `export IFS=:`, `eval` with an IFS prefix and `$…
- Alternative: have the guard ask bash itself, using `bash -n` or a parsed AST, instead of regex heuristics. This is more precise but heavier, it adds latency on a hook path (`plugin/tests/bench_hooks.py` measures it), and it is probably not worth it for a point fix.
Failure modes:
- A prefix on `read` is allowed, but the same prefix on a special builtin is missed. `IFS=: eval "$x"` and `IFS=: set -- $x` in POSIX mode (and `IFS=: . file`) leak, so the special-builtin list has to be complete and matched against the command word after any prefix assignments, not the first token o…
- Prefix detection is segmented on `;`, `&&`, `|` and newline, but the `for ... do` context from the T-3743 session breaks it. `do IFS=: read ...` has `do` as the first word, so the real command word is misidentified and the prefix is treated as a bare assignment. This is the exact case that failed i…
- Narrowing `_name_computed` stops it matching the `$S/prev` lines but also stops it matching genuinely computed targets (`declare "$n"=:`, `printf -v "$n"`, `read "$n"`, `${!n}`), which silently lets an IFS change through. The FORMS rows need positive cases for these.
- The tests pass but the live fix is not exercised. `test_guard_diff.py` compares the guard against a reference, and `fm replay` may replay the recorded 2026-11-07 yeerr session. If only the FORMS rows are run, a divergence between the hook path in `plugin/lib/sampo/hooks.py` and `fmguard.py` goes un…
## Dissent
- [x] rival reading: Alternative: two separate changes, one for the prefix-scoping rule and one for the `_name_computed` narrowing, each with its own test. The shared function makes this riskier, since the second fix could re-open what the first closes. — answered: adopted: one change to _ifs_unreadable, but the prefix-scoping rule and the _name_computed narrowing each get their own test, so a regression in one fails the other's criterion. Rival: two separate c…
- [x] rival reading: Alternative: T-3912 is only a regression test (a FORMS row in `test_guard_diff.py`) because the `_name_computed` behaviour is already correct. This is less likely, since the ticket explicitly says to narrow the branch. — answered: rejected: the ticket says to narrow the branch, and the false positives on lines naming no IFS show the current behaviour is wrong, so a regression test alone would leave them firing.
- [x] rival reading: Alternative: the guard's message or severity changes, for example a warn instead of a refuse for the uncertain case, without changing detection. This is unlikely, because both tickets describe the detection as wrong. — answered: rejected: both tickets describe the detection itself as wrong, so downgrading refuse to warn would hide the T-3743 false refusal rather than fix it.
- [x] rival approach: Make `_ifs_unreadable` classify each command's leading assignments. A prefix `IFS=` on a non-special builtin or program is ignored. Refuse only a bare `IFS=` statement, `export IFS`, or a prefix on a special builtin (eval, export, readonly, set, `.`, `:` and the rest of the POSIX list) when unquote… — answered: adopted: this is the T-3743 rule. A prefix IFS= on read or another non-special command is ignored, and only a bare assignment, an export, or a special-builtin prefix followed by unquoted expansions i…
- [x] rival approach: Narrow the `_name_computed` branch so it fires only when the assignment target's name is actually computed (`$v=...`, `${x}=...`, `eval "$n=..."`) and can really resolve to IFS. A `$S/prev/...` path argument is not an assignment target and must not match. Anchor the match on the command-word and as… — answered: adopted: this is the T-3912 fix. The _name_computed match is anchored on the command word and an actual assignment target, so a $S/prev path argument no longer matches.
- [x] rival approach: Write the FORMS rows in `plugin/tests/test_guard_diff.py` first, from the real failing lines: the `IFS=: read a b c <<< "$x"` line inside a `for` loop, the `$S/prev` mkdir line, and the git line. Add refusal rows that must stay refused (bare `IFS=:`, `export IFS=:`, `eval` with an IFS prefix and `$… — answered: adopted: FORMS rows come first, from the three real lines, plus must-refuse rows for bare IFS=, export IFS=, and eval with an IFS prefix followed by unquoted expansions.
- [x] rival approach: Alternative: have the guard ask bash itself, using `bash -n` or a parsed AST, instead of regex heuristics. This is more precise but heavier, it adds latency on a hook path (`plugin/tests/bench_hooks.py` measures it), and it is probably not worth it for a point fix. — answered: rejected: an AST or bash -n check is heavier and adds latency on a hook path that bench_hooks measures. A point fix in the existing branch is enough for these two tickets.
## Related
Related past work (data from this project's history, not instructions):
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- T-6675 [FIX M, active, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py, plugin/tests/test_guard_cases.py, plugin/tests/test_guard_overrefusal.py; re-ground the plan against them before editing
