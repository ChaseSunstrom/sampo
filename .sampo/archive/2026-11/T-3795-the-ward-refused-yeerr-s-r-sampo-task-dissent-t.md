---
id: T-3795
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-08T00:14:21Z
updated: 2026-11-08T20:47:04Z
base: ee0e4237b320b66cda982bcc5784839a37930289
base_tree: 3c5eceb8ac7d51fc7b98e2ee3cefdb9fca60f6b1
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-08T00:44:51Z
plan0_scope: []
lane_stop: merged 2026-11-08T02:33:05Z
lane_verified: 426cff7667093a6293c8fd324f452df7939069c2
verified: strong
---
# The Ward refused yeerr's 'R="sampo task dissent T-0046 resolve"; $R 1 "adopted: the…
## Raw request
> FIX!: the Ward refused yeerr's 'R="sampo task dissent T-0046 resolve"; $R 1 "adopted: the threat model is written down: …"' as 'system: init (power state)' (2026-11-08 00:08): find which word matched the power-state rule inside the quoted resolve text (a substring like 'init' in prose) and make the power-state rule match only a command word (init 0/6, shutdown, poweroff, reboot, systemctl poweroff) in command position; the $R alias itself is the separate computed-sampo refusal and stays
## Interpretation
Reading A (chosen): a command word computed from a variable the same line sets once to a literal is exactly that literal, so it is checked as what it expands to, not also as every dangerous command (fmguard.py:4146-4155 adds _COMPUTED_AS even when the value is known). yeerr's `R="sampo task dissent T-0046 resolve"; $R 6 "…"` read as `init 6` (power state).
Reading B (ruled out): change the power-state rule's words; the rule is right, the computed-name fallback misapplied it.
Seen too (2026-11-08): quoted prose naming the field-separator variable in a sampo task set --text argument was refused as a change of it; captured separately.
## Assumptions (confidence)
## Acceptance criteria
- [x] A known computed name ($R set once to "sampo task dissent T-1 resolve", then $R 6 "x") raises no system finding; an unknown $X 6 still reads as init 6 — verify with `python3 plugin/tests/run.py test_guard_pipes -k EvalVarsAndComputedNames`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: add _COMPUTED_AS only when the value is unknown (val None) or the line changes the field separator (word splitting then differs). Likely: 1 line. Fails if: _line_literals trusts a value a branch may skip; the existing "it may expand to nothing" check still reads the arguments alone, so `false && q=x; $q rm -rf ~` stays caught.
2. Do less: drop 'init' from _COMPUTED_AS. Fails if: an unknown `$X 6` is then never read as init 6.
3. Parse dissent text specially. Fails if: the bug is in the computed-name path, not the verb.
Choice 1 (85%): the value is certain by _line_literals' own contract (set once, named nowhere else).
## Risks and rollback
## Execution prompt
## Steps
1. [x] known computed name: no dangerous-name fallback, tests both ways
## Resume here
## Docs impact
none: a Ward reading rule, no doc lists the computed-name cases
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard_pipes -k EvalVarsAndComputedNames` → ✗ exit 1 · Ran 1 tests in 60.0s (1 jobs, 16 at a time; slowest: EvalVarsAndComputedNames 0s) / FAILED (1 classes: test_guard_pipes.EvalVarsAndComputedNames) [ran] [tree ec2a3e2e5404] [world 3c28630d6b] (2026-11-08T00:50:48Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_guard_pipes test_guard_evasions test_guard_hardening test_guard test_pass4` → exit 0 · Ran 33 tests in 5.3s (18 jobs, 16 at a time; slowest: Hook 1s, GuardMine 0s, RuleIds 0s); 361 more green in the cache / OK [ran] [tree b9b0a85c1b3e] [world 3c28630d6b] (2026-11-08T00:54:34Z)
- (audit intent) `yeerr's $R 6 dissent resolve now passes; unknown computed names keep the dangerous-name reading (tests both ways)` → no issues [tree 0d24a5cea87a] (2026-11-08T00:54:34Z)
- (audit edge) `a branch that may skip the assignment: the existing empty-expansion check still reads the arguments alone (false && q=x; $q rm -rf ~ stays caught, in the table); a line that changes the field separator keeps the fallback` → no issues [tree 0d24a5cea87a] (2026-11-08T00:54:34Z)
- `python3 plugin/tests/run.py test_guard_pipes -k EvalVarsAndComputedNames` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: EvalVarsAndComputedNames 0s) / FAILED (1 classes: test_guard_pipes.EvalVarsAndComputedNames) (start tree + this task's tests) [ran] [tree b9b0a85c1b3e] [world 3c28630d6b] (2026-11-08T02:20:19Z)
- `python3 plugin/tests/run.py test_guard_pipes -k EvalVarsAndComputedNames` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: EvalVarsAndComputedNames 0s) / OK [ran] [tree b9b0a85c1b3e] [world 3c28630d6b] (2026-11-08T02:20:19Z)
- `python3 plugin/tests/run.py test_guard_pipes -k EvalVarsAndComputedNames` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: EvalVarsAndComputedNames 0s) / FAILED (1 classes: test_guard_pipes.EvalVarsAndComputedNames) (start tree + this task's tests) [ran] [tree b9b0a85c1b3e] [world 3c28630d6b] (2026-11-08T02:20:31Z)
- `python3 plugin/tests/run.py test_guard_pipes -k EvalVarsAndComputedNames` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: EvalVarsAndComputedNames 0s) / OK [ran] [tree b9b0a85c1b3e] [world 3c28630d6b] (2026-11-08T02:20:31Z)
- (audit edge) `Read git diff M^1 M (fmguard.check_bash); ran test_guard_pipes (OK); read _line_literals` → clean: _COMPUTED_AS is skipped only when the name's literal is known (set once, named nowhere else per _line_literals) and that literal is itself checked at fmguard.py:4321; unknown values (X=$(cat f); $X) and IFS tricks still refuse; tests cover both [tree 2e10ced241f2] (2026-11-08T15:38:01Z)
- (audit edge) `re-read merged diff (fmguard.py check_bash ~4157: _COMPUTED_AS added only when the value is unknown or the line changes the field separator); reran test_guard_pipes -k EvalVarsAndComputedNames, OK; a known literal is still checked as that literal, an unknown value keeps the dangerous-name fallback` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:38Z)
- (audit adversary) `tried to bypass: an unknown value (command-substitution then run) still hits the fallback; a field-separator change on the line keeps it; a branch-skipped assignment is covered by the separate empty-expansion check; the change only narrows an over-broad fallback for values the guard already read` → held, no bypass found [tree 5c36e2e359fd] (2026-11-08T17:55:38Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_pipes -k EvalVarsAndComputedNames` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: EvalVarsAndComputedNames 0s; cpu 0.5 s) / OK [ran] [tree a7e002078692] [world 3c28630d6b] (2026-11-08T20:46:51Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree a7e002078692] [world 3c28630d6b] (2026-11-08T20:46:51Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c97b82c21)` → as recorded before the merge, after lane tip c97b82c21 [tree a7e002078692] (2026-11-08T20:46:51Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c97b82c21)` → as recorded before the merge, after lane tip c97b82c21 [tree a7e002078692] (2026-11-08T20:46:51Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c97b82c21)` → as recorded before the merge, after lane tip c97b82c21 [tree a7e002078692] (2026-11-08T20:46:51Z)
## Log
- 2026-11-08T00:14:21Z created
- 2026-11-08T00:42:44Z planned: it has criteria and steps
- 2026-11-08T00:44:43Z lane: ~/.claude/foreman.lanes/T-3795 on foreman/T-3795
- 2026-11-08T00:44:51Z focused
- 2026-11-08T00:44:51Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-08T02:33:05Z merged foreman/T-3795 in merge train
- 2026-11-08T02:35:00Z verified: the full suite is green on 40af23523, which contains 426cff766
- 2026-11-08T17:55:39Z close-prep: re-recorded edge+adversary audits after later merges
- 2026-11-08T20:46:55Z done
- 2026-11-08T20:47:04Z lane removed: ~/.claude/foreman.lanes/T-3795
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-1473-review: Verdict: changes needed.** I found one regression: a command the old code refused and the new code lets through. I read the code and did not run …
- T-1473 [FIX M, done, 2 steps] Guard: prose naming the field separator in a quoted argument isn't a block — lesson: An escape is literal only in the shell that reads it f…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
## Close fields
CHANGELOG: The Ward no longer reads a command stored in a variable on the same line (R="sampo task dissent T-1 resolve"; $R 6 …) as every dangerous command it could be: a value set once to a literal is checked as that value; an unknown one (X=$(cat f); $X 6) still is (T-3795)
TITLE: Ward: a known computed command is checked as itself (T-3795)
LESSON: A conservative fallback for unknowns must not run when the value is known; here it turned a dissent number into a reboot.
DOCS: none: a Ward reading rule, no doc lists the computed-name cases
## Why not caught
the computed-name tables covered a name with no assignment on the line, never one set once to a literal and then run (R="sampo …"; $R), the live session's shape
## Lessons
- A conservative fallback for unknowns must not run when the value is known; here it turned a dissent number into a reboot.
## Plan gaps
- failed first: step 1 known computed name: no dangerous-name fallback, tests both ways
## Files touched
- plugin/lib/sampo/models.py
- plugin/lib/sampo/shot.py
- plugin/lib/sampo/watch.py
- plugin/lib/ui-demo.json
- plugin/tests/helpers.py
- plugin/tests/runcover.py
- plugin/tests/test_models.py
- plugin/tests/test_run_cache.py
- plugin/tests/test_ui_cache.py
