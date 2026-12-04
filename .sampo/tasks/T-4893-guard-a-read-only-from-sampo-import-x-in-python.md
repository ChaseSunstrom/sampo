---
id: T-4893
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-17T11:05:48Z
updated: 2026-11-18T08:39:30Z
base: d5c2e077c2ffd46d5307e67ce2be425d37b07975
base_tree: f4d4b37a566f120cc716ae1ee9852b3a8da06638
lane_stop: merged 2026-11-17T17:46:57Z
verified: strong
lane_verified: b0a77602230099961b2aadf068967af8ee657fc2
---
# Guard: a read-only 'from sampo import X' in python -c is refused as core (_drives_fm,…
## Raw request
> Guard: a read-only 'from sampo import X' in python -c is refused as core (_drives_fm, fmguard.py ~2611) while plain import needs _FM_MUTATORS; apply the same mutator condition to from-imports (8 fires in the digest, read-only probes). Done when python3 -c 'from sampo import landlock; print(landlock.available())' passes a FORMS case and a writer call is still refused.
## Interpretation
Reading 1: a read-only python -c probe that from-imports a Sampo module (landlock, then landlock.available()) should pass the Ward the way a plain dotted import of the same module already does, while any listed writer call stays refused. Reading 2: from-imports should be judged by exactly the plain-import rule, gaps included. Reading 1 is taken: both forms get one rule, and the listed-writer gaps that loosening would hand to from-imports (a writer referenced without a call, f=c.write_meta then f(p, 1); a writer or entry module in a (…) list, after import( or behind a comment; a fullwidth letter in a writer's name) are closed for both forms. Writers outside the hand list (set_panic, lift_project_pauses) were reachable through a plain import before and stay so for both forms: T-4906 derives the writer set from the code.
## Assumptions (confidence)
## Acceptance criteria
- [x] A read-only python -c from-import of landlock passes the Ward in the bare and wrapped FORMS cases; writer calls and writer references (attribute, from-import list, parenthesized list, star, entry leaf) are still refused for both import forms — verify with `python3 plugin/tests/run.py test_guard_sampo`
- [x] The guard suites stay green — verify with `python3 plugin/tests/run.py test_guard_sampo test_guard_cases test_guard_evasions test_guard_diff test_guard_hardening`
## Non-goals
- Not the PYTHONPATH= refusal (T-1204's python settings rule stays).
- Not full alias tracking through assignments or containers beyond names and attributes in the code text.
- The 8 digest fires are the evidence; they are not replayed one by one.
## Approach (options → choice → why)
1. Do less: drop the unconditional from-import rule in the ast stage only. Likely outcome: no change for the reported case. Failure mode: a bare-package from-import still trips the outer gate, because it reads as an entry-module import.
2. Use what exists: narrow the bare-package from-import entry clause to the entry leaves (cli, hooks, setup, tidy, ideas, serve, plugins, main, star) and judge from-imports by the plain-import rule (_FM_MUTATORS in the unit). Likely outcome: read-only probes pass; writer calls stay refused. Failure mode: from-imports inherit the writer-referenced-without-a-call gap plain imports have today.
3. Option 2, plus close that gap for both forms: a writer name counts when referenced as an attribute (c.write_meta) or named in a from-import list (parenthesized lists too), and a star import of a Sampo module counts as unknown names. Likely outcome: reads pass, every writer form refused, including ones allowed today. Failure mode: a read that names a writer attribute without calling it is refused (fail-closed, rare).
4. Track names through assignments in the ast. Likely outcome: precise. Failure mode: a large new guard surface for a rare case.
Choice 3 (85%): the loosening must not widen any writer path; option 3 is a few regex clauses and one condition, tested both ways.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing tests for the read probe and the writer forms
2. [x] Narrow the entry clause, add writer-reference clauses, judge from-imports like plain imports
## Resume here
## Docs impact
none: the fmguard map line for this reading lands with T-4906, which carries these commits and describes the import judging as a whole
## Verification evidence
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 14 tests in 8.9s (3 jobs, 8 at a time; slowest: RenameAliases 5s, LeftOut 0s, EnvClassified 0s; cpu 8.4 s); 10 more green in the cache / OK [ran] [tree 5fadf5f63791] [world c30dcdb9a4] (2026-11-17T15:36:42Z)
- `python3 plugin/tests/run.py test_guard_sampo` → ✗ exit 1 · Ran 10 tests in 6.3s (1 jobs, 8 at a time; slowest: SameAsFm 2s; cpu 5.5 s) / FAILED (1 classes: test_guard_sampo.SameAsFm) (start tree + this task's tests) [ran] [tree f4fd2d7d0ef7] [world c30dcdb9a4] (2026-11-17T18:16:25Z)
- `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 10 tests in 5.3s (1 jobs, 8 at a time; slowest: SameAsFm 2s; cpu 4.8 s) / OK [ran] [tree f4fd2d7d0ef7] [world c30dcdb9a4] (2026-11-17T18:16:25Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 133 tests in 39.3s (27 jobs, 8 at a time; slowest: Mutation 11s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 4s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 4s; cpu 37.9 s; waited 30 s of 39 s wall for a slot (76%), 159 s summed over jobs); 506 more green in the cache / OK [ran] [tree f4fd2d7d0ef7] [world c30dcdb9a4] (2026-11-17T18:17:05Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard_latency` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 12 more green in the cache / OK [ran] [tree f4fd2d7d0ef7] [world c30dcdb9a4] (2026-11-17T18:17:08Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · reused: the same command passed on this tree and world at 2026-11-17T18:16:25Z [ran] [tree f4fd2d7d0ef7] [world c30dcdb9a4] (2026-11-17T18:17:36Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_sampo test_guard_cases test_guard_evasions test_guard_diff test_guard_hardening` → exit 0 · Ran 12 tests in 21.3s (5 jobs, 8 at a time; slowest: Mutation 9s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 4s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 3s; cpu 20.9 s; waited 13 s of 21 s wall for a slot (63%), 31 s summed over jobs); 108 more green in the cache / OK [ran] [tree f4fd2d7d0ef7] [world c30dcdb9a4] (2026-11-17T18:17:36Z)
- (audit intent) `read the merged diff (546f14d7e, e00b17906) and its independent review's findings, each fixed with a test in e00b17906` → a read-only 'from sampo import X' in python -c is judged like a plain import (allowed when X is read-only), while a from-import of a writer, an entry module, main or * is still core [tree f4fd2d7d0ef7] (2026-11-17T18:17:36Z)
- (audit adversary) `read the merged diff (546f14d7e, e00b17906) and its independent review's findings, each fixed with a test in e00b17906` → the review's evasions are pinned by tests: an import list opened with no space (import(cli)), a ')' inside a comment ending the list early, a fullwidth letter hiding a writer (names NFKC-normalized, both import forms); parsed code is judged by the names the ast reads, and code that won't parse falls to the text gate, which refuses more, never less; the gate reads each from-import's window once (3000 open lists: 6.9 s -> 0.14 s) [tree f4fd2d7d0ef7] (2026-11-17T18:17:36Z)
- (audit maintainer) `read the merged diff (546f14d7e, e00b17906) and its independent review's findings, each fixed with a test in e00b17906` → one text gate (_fm_gate) and one ast reader, each with the T-4893 reason in its docstring; writers outside the hand list are T-4906's [tree f4fd2d7d0ef7] (2026-11-17T18:17:36Z)
## Log
- 2026-11-17T11:05:48Z created
- 2026-11-17T11:42:39Z set tier=M
- 2026-11-17T11:42:46Z set status=planned
- 2026-11-17T11:42:57Z lane: ~/.claude/foreman.lanes/T-4893 on foreman/T-4893
- 2026-11-17T17:46:57Z merged foreman/T-4893 in merge train
- 2026-11-17T18:17:46Z done
- 2026-11-17T18:17:51Z committed e99697f64 (1 file)
- 2026-11-17T18:55:13Z verified: the full suite is green on b1920397d, which contains b0a776022
- 2026-11-18T08:39:30Z lane removed: ~/.claude/foreman.lanes/T-4893
## Follow-ups captured
## Close fields
CHANGELOG: The Ward judges a read-only from-import of a Sampo module like a plain import: parsed code by the names the ast reads, a writer named without a call counts, the text gate is linear, and a fullwidth letter hides no name (T-4893).
DOCS: none: the fmguard map line for this reading lands with T-4906, which carries these commits and describes the import judging as a whole
LESSON: A guard that reads code as text is evadable by any spelling python accepts (no space before a paren, a comment, a fullwidth letter); judge parsed code by the parser's own reading and keep the text gate only for code that does not parse.
WHY-NOT-CAUGHT: the guard tests listed the spellings the author thought of; none fed python's own normalisation (NFKC) or a paren with no space, so the regex list passed them all.
## Why not caught
the guard tests listed the spellings the author thought of; none fed python's own normalisation (NFKC) or a paren with no space, so the regex list passed them all.
## Lessons
- A guard that reads code as text is evadable by any spelling python accepts (no space before a paren, a comment, a fullwidth letter); judge parsed code by the parser's own reading and keep the text gate only for code that does not parse.
## Files touched
- plugin/lib/fmguard.py
- plugin/tests/test_guard.py
- plugin/tests/test_guard_latency.py
- plugin/tests/test_guard_sampo.py
