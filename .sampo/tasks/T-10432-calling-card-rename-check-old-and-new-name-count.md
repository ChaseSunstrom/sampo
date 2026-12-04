---
id: T-10432
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:40:03Z
updated: 2026-12-03T15:40:27Z
asked: derived
---
# Calling card rename-check: old and new name counts per file and every leftover occurrence, before and after a rename
## Raw request
> Calling card rename-check: old and new name counts per file and every leftover occurrence, before and after a rename
## Interpretation
Reading 1 (chosen): a new read-only calling card plugin/cards/rename-check/ taking old, new, forms[] (default bare, UPPER, snake, kebab, quoted, in paths) and dirs/globs, printing a file x (old, new) count table with totals, leftover old occurrences (line, enclosing def, code, capped), file names still containing the old name, and a verdict line (clean / N left); with pointers in safe-rename SKILL.md and fm-builder.md. Reading 2 (ruled out): fold it into the planned symbol-refs card (T-10333), because symbol-refs groups definition/call/test/doc sites of one term, while this is a before/after verification with variant forms and path names and a verdict, a different output shape and purpose.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/rename-check/ has card.json (read true, hand regexes), gen.py, check.py and tests.json; tests cover a clean rename, a leftover in a doc and in a file name, case variants, a new name already present beforehand, and a cap — verify with `python3 plugin/tests/run.py test_card_rename_check && python3 plugin/tests/run.py test_card_kinds`
- [ ] sampo backtest --card rename-check counts at least 1500 hand runs — verify with `sampo backtest --card rename-check`
- [ ] plugin/skills/safe-rename/SKILL.md and plugin/agents/fm-builder.md each point at sampo card call rename-check — verify with `grep -c 'sampo card call rename-check' plugin/skills/safe-rename/SKILL.md plugin/agents/fm-builder.md`
## Non-goals
## Approach (options → choice → why)
Option 1: new standalone card modelled on py-callers (card.json, gen.py, check.py, tests.json) with a form expander, a file walk that skips .git and credential files, per-form counts, enclosing-def finder and a verdict; likely outcome: matches the spec, about 150 lines of gen.py, check.py recounts each form and compares the verdict. Option 2: use-what-exists: call symbol-refs once it lands; likely outcome: blocked on T-10333, no variant forms, no path-name check, no verdict. Option 3: do-less: only add hand regexes and skill pointers; fails if: the pointer is dead because there is nothing to call. Option 4: shell wrapper around grep -c and grep -rln; fails if: no recount check, no variant forms, no credential or .git exclusion, and it is not a card. Choice 1 (85%): only option that is checkable by recount and replaces the whole grep sequence in one call.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write tests first: plugin/tests/test_card_rename_check.py and plugin/cards/rename-check/tests.json (clean rename, leftover in a doc and in a file name, case variants, new name already present, cap); run red  <- CURRENT
2. [ ] Build card.json, gen.py (old, new, forms, dirs/globs; file x count table, leftovers with line and enclosing def, file names containing the old name, verdict line) and check.py; add to CODE_CARDS in test_card_kinds.py; make green
3. [ ] Add the pointers in safe-rename SKILL.md and fm-builder.md; run sampo backtest --card rename-check (at least 1500 hand runs) and tune the hand regexes
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_card_rename_check && python3 plugin/tests/run.py test_card_kinds` → ✗ exit 1 · run.py: no test matches test_card_rename_check [ran] [world c30dcdb9a4] (2026-12-03T15:40:27Z)
- (ac 2) `sampo backtest --card rename-check` → ✗ exit 1 · sampo: no card named 'rename-check' (fm lib list, or sampo card list for calling cards) / e.g.: sampo backtest [ran] [world c30dcdb9a4] (2026-12-03T15:40:27Z)
- (ac 3) `grep -c 'sampo card call rename-check' plugin/skills/safe-rename/SKILL.md plugin/agents/fm-builder.md` → ✗ exit 1 · plugin/skills/safe-rename/SKILL.md:0 / plugin/agents/fm-builder.md:0 [ran] [world c30dcdb9a4] (2026-12-03T15:40:27Z)
## Log
- 2026-12-03T15:40:03Z created
## Follow-ups captured
