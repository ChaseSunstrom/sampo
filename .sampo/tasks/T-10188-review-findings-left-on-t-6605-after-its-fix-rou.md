---
id: T-10188
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/rules/sampo.md, plugin/skills/library/cards/claude-code/cc-skills.md, plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py, plugin/lib/sampo/core.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/board.py, plugin/tests/test_provenance_filter.py, plugin/lib/sampo/skillroute.py, plugin/tests/test_project_skill_routing.py, plugin/lib/sampo/new.py, plugin/lib/sampo/cli.py]
depends_on: []
source: discovered
created: 2026-12-02T19:57:32Z
updated: 2026-12-02T19:57:32Z
asked: derived
deferred_from: T-6605
---
# Review findings left on T-6605 after its fix rounds
## Raw request
> The lane pilot accepted T-6605 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM The request says 'then work the 244 user-words rows (gen-4 critique, verifying-anything)', but no file in the 13-file diff changes any stored row or its triage, and the only record of the deferral is an untrusted session decision the user never confirmed; the fix delta does not touch 
> - intent: MEDIUM plugin/lib/sampo/board.py:488 The T-3039 acceptance command `pytest -q -k 'T_3039 or provenance_filter'` runs no test that reaches part_asks (the user's asks drawer) or selfcheck.open_asks; the only coverage of that path is test_board.py:374 and test_asked_first.py, neither of which t
> - intent: LOW plugin/lib/sampo/doctor.py:1197 A skill scaffolded by `fm new skill` has an empty routing row, so the project has zero rows and doctor prints PASS 'no project skill has routing rows', although Sampo's own corpus gate (test_docs.py:190-193) requires three or more requests for every ranked
> - intent: LOW plugin/lib/sampo/skillroute.py:98 measure() returns a 'clashes' list whose docstring says it names a project skill that shares a name with a Sampo skill, but no caller reads it, so the user is never told about the clash.
> - intent: LOW plugin/lib/sampo/core.py:11790 strip_provenance removes any line-start '(noticed by an agent …)' or 'Captured by fm check…' line even when the user typed it, so their own ask is silently cut from Raw request, marked noted, and dropped from user-asked and user-words results.
> - maintainer: MEDIUM plugin/lib/sampo/cli.py:8197 The fix round did not close the earlier finding: the T-3039 baseline test calls the helper cli._baseline_text directly, so reverting the call site at cli.py:8197 to the old inline 'Captured by sampo check: the gates are red…' wording leaves every T-303
> - maintainer: LOW plugin/lib/sampo/skillroute.py:14 The ranking rule is copied, not shared: _STOP and _words (skillroute.py:14-19) repeat test_docs.py:173-177 word for word, and _skill_descriptions (skillroute.py:27-39) repeats the SKILL.md listing and disable-model-invocation filter at doctor.py:437-
> - maintainer: LOW plugin/lib/sampo/core.py:6905 The new early return for meta 'noted' in is_asked changes behaviour on the stub path (b._fml is None), but no test fails without it: test_asked_first.py tests only full briefs, where is_noted already returns True through the meta mark, so removing the li
> - maintainer: LOW plugin/lib/sampo/doctor.py:1192 check_skill_routing calls the underscore-private skillroute._read_routing from another module and reads the routing file a second time (here, then again inside measure through project_rows), so the strict-read contract is reached through a private name
> - maintainer: LOW plugin/lib/sampo/new.py:316 The new failure branch in _scaffold, which raises UsageError after the skill file is already written when skillroute.seed fails, has no test: T3877Seed covers seed() and a successful 'fm new skill', but nothing makes seed raise inside _scaffold, so removin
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
- 2026-12-02T19:57:32Z created
## Follow-ups captured
