---
id: T-9868
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/auto_evidence.py, plugin/tests/test_routine_close.py, MASTER.md, plugin/lib/fmauto_evidence.py, plugin/lib/sampo/hooks.py, plugin/tests/test_builder_wide_check.py]
depends_on: []
source: discovered
created: 2026-12-02T02:55:35Z
updated: 2026-12-02T02:55:35Z
asked: derived
deferred_from: T-7934
---
# Review findings left on T-7934 after its fix rounds
## Raw request
> The lane pilot accepted T-7934 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM CHANGELOG.md:13 The changelog says auto finishes the task 'twice with --commit', but routine_calls builds one finish that carries --commit (auto_evidence.py:18-26; cli.py:11715 says one finish), so a reader expects a second close call that never runs.
> - intent: MEDIUM plugin/lib/sampo/cli.py:975 The builder-lane refusal now covers done, finish, audit and drop for every caller run from the main checkout or with -p SLUG, not only the new auto verb; a builder task whose lane directory still exists is now refused by a plain 'sampo task finish' where it
> - intent: MEDIUM plugin/tests/test_routine_close.py:157 The acceptance tests never check that a commit lands: every test that passes --commit (lines 157, 164, 172) stops before the close is reached, and the one passing-routine test (line 151) passes no --commit, so a finish that ignored --commit would
> - intent: LOW plugin/tests/test_routine_close.py:155 The acceptance test is named 'a_refused_finish_stops_the_routine_before_the_commit_finish' and tagged as the acceptance criterion, but the code has no second finish any more, so the name describes a call sequence that no longer exists and the AC che
> - adversary: MEDIUM plugin/lib/sampo/hooks.py:6327 The wide-check guard reads a --run value as the literal text shown, so with C="sampo check --affected"; sampo task auto T-1 --step 1 --run "$C" the judged value is $C, not the check; the shell expands it before sampo runs, the child evidence runs samp
> - adversary: LOW plugin/lib/sampo/auto_evidence.py:38 When argv[0] is a bare name other than sampo (for example fm), self_command returns ['sampo'], and the children resolve sampo through PATH, so a PATH entry of '.' or an empty entry runs a sampo file in the cwd, the cloned-repo file the earlier fix 
> - operator: MEDIUM CHANGELOG.md:13 The release note says `sampo task auto` finishes the task 'twice with --commit', but routine_calls builds one finish that carries --commit, so the shipped behaviour (one finish, one commit) does not match the documented one; the fix delta (cli.py, auto_evidence.py, t
> - operator: LOW plugin/lib/sampo/cli.py:979 Builder-task refusals for done/finish/audit/drop now fire from the main checkout and with -p SLUG whenever the builder's lane dir still exists, and hooks.py now counts `task prove --run/--same` and `-p SLUG` / `--json` before the verb as the wide check for b
> - maintainer: MEDIUM CHANGELOG.md:13 The shipped CHANGELOG entry says `sampo task auto` finishes the task 'twice with --commit', but routine_calls builds exactly one finish carrying --commit, so the release note describes a behaviour the code no longer has (the fix round corrected the help text and te
> - maintainer: LOW plugin/tests/test_routine_close.py:155 The test named test_a_refused_finish_stops_the_routine_before_the_commit_finish names a second 'commit finish' that the design no longer has, and it actually checks a missing --audit, so a future reader is misled about what it guards.
> - maintainer: LOW plugin/lib/sampo/hooks.py:6299 _task_verb_tail re-implements the leading-option skip that fmguard._fm_subcommand already does (fmguard.py:14317-14318), so the guard now has two copies of the same option-skipping rule that can drift apart.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-02T02:55:35Z created
## Follow-ups captured
