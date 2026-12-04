---
id: T-10326
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:09:30Z
updated: 2026-12-03T15:40:08Z
asked: derived
---
# Calling card module-peek: signature, docstring, constant value or body of named Python names read by ast, no import
## Raw request
> Calling card module-peek: signature, docstring, constant value or body of named Python names read by ast, no import
## Interpretation
Reading 1 (chosen): a new read-only calling card plugin/cards/module-peek that parses a Python file or dotted module with ast and reports per named name its kind, signature, decorators, docstring, line range, literal constant value, optional body and callers count, replacing refused python -c import-and-print probes. Reading 2 (ruled out): loosening the guard to allow python -c module imports, because the guard refusal is deliberate (interpreter code driving Sampo's modules) and importing runs import-time side effects.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/module-peek/ holds card.json (read true, hand regexes), gen.py (ast only), check.py and tests.json covering function, method, dict constant, tuple constant, dotted module name, missing name naming the nearest and a side-effect module never executed — verify with `python3 plugin/tests/run.py test_callcards -k ModulePeek && python3 plugin/tests/run.py test_card_kinds`
- [ ] sampo backtest --card module-peek counts at least 200 hand runs and fm-builder.md and fm-reviewer.md point at the card — verify with `sampo backtest --card module-peek`
## Non-goals
## Approach (options → choice → why)
Option 1: new card in the py-outline style (card.json, gen.py, check.py, tests.json) using ast only, with a hand regex list for the backtest; likely outcome: matches the existing card contract and gets 200+ backtest hits. Option 2: use-what-exists: extend py-outline with a values mode; likely outcome: py-outline is one-file outline oriented and has no multi-name constant values or body, so it grows muddled and its tests churn. Option 3: do-less: only document sed/grep recipes in fm-builder.md; fails if: agents keep trying python -c and hit refusals, since no sanctioned read exists and the backtest count stays zero. Option 4: add a CLI verb sampo peek; fails if: harness parity needs the card route, and a verb is not reachable through card_call for every role. Choice 1 (85%): cards are the sanctioned read path, py-outline gives the exact template, and ast-only keeps it safe.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write gen.py (ast only: functions, classes, methods, constants by name or substring; signature with defaults, decorators, docstring, line range, literal_eval value else source text, optional body, callers count, nearest-name hint) and check.py (line range holds a definition of that name; literal equals ast.literal_eval of source)  <- CURRENT
2. [ ] Write card.json (read true, files, hand regexes for python3 -c import-and-print probes) and tests.json (function, method, dict constant, tuple constant, dotted module, missing name, side-effect module never executed) plus ModulePeek tests in plugin/tests/test_callcards.py
3. [ ] Point plugin/agents/fm-builder.md and fm-reviewer.md at the card; run the verify commands and confirm the backtest hand-run count
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k ModulePeek && python3 plugin/tests/run.py test_card_kinds` → ✗ exit 1 · run.py: no test matches test_callcards with -k ModulePeek [ran] [world c30dcdb9a4] (2026-12-03T15:40:08Z)
- (ac 2) `sampo backtest --card module-peek` → ✗ exit 1 · sampo: no card named 'module-peek' (fm lib list, or sampo card list for calling cards) / e.g.: sampo backtest [ran] [world c30dcdb9a4] (2026-12-03T15:40:08Z)
## Log
- 2026-12-03T08:09:30Z created
## Follow-ups captured
