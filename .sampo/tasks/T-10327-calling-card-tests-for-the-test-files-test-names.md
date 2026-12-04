---
id: T-10327
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:09:40Z
updated: 2026-12-03T15:39:40Z
asked: derived
---
# Calling card tests-for: the test files, test names and run commands that cover a source file or symbol
## Raw request
> Calling card tests-for: the test files, test names and run commands that cover a source file or symbol
## Interpretation
Reading 1 (chosen): a read-only deterministic calling card plugin/cards/tests-for/ (card.json, gen.py, check.py, tests.json) that, given files[] and/or symbols[], lists per test file the matching lines, test classes and functions with line numbers, and the exact `python3 plugin/tests/run.py test_X -k Y` command, replacing the hand ls/grep chain. Reading 2 (ruled out): extend `sampo check --affected` to be callable from workers, because workers are refused it on purpose (a 30 to 50 minute run, T-0806) and this card is the sanctioned lightweight alternative that never runs tests.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/tests-for/ has card.json (read true, hand regexes), gen.py, check.py, tests.json; tests cover a symbol hit in two test files, a source-file input mapping to its test module, no test found (names the nearest module), unittest vs pytest layout — verify with `python3 plugin/tests/run.py test_callcards -k TestsFor`
- [ ] sampo backtest --card tests-for counts at least 1200 hand runs; fm-builder.md and fm-fixer.md point at the card for the pre-edit and run-worker moments — verify with `sampo backtest --card tests-for`
## Non-goals
## Approach (options → choice → why)
Option 1: new card folder modelled on py-callers (gen.py scans the tests dir with ast for test classes and functions mentioning the symbol or importing the module; check.py re-verifies every listed name at its line and every run command's module file) likely outcome: matches the existing card contract, backtest counts hand runs from card.json hand regexes, about 150 lines. Option 2: use-what-exists: reuse `sampo check --affected` selection logic (affected-tests) inside gen.py likely outcome: couples the card to gate internals and its worktree state, and gives file-level only, no symbol lines. Option 3: do-less: only add hand regexes and docs pointing builders at grep fails if: the backtest wants a real card and workers still guess test_<module> names by hand. Option 4: make it a sampo verb instead of a card fails if: cards are the harness-neutral route (CC plugin and headless parity) and a verb is not offered over MCP card_find. Choice 1 (85%): follows the proven card pattern, read-only, parity across harnesses.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/cards/tests-for/card.json (read true, hand regexes for ls/grep over tests dirs), gen.py (files[] and/or symbols[], tests dir default plugin/tests then tests then test; per test file the matching lines, classes and functions with line numbers, exact run command) and check.py (every listed test name exists at its line; every run command module file exists)  <- CURRENT
2. [ ] Write tests.json and a TestsFor class in plugin/tests/test_callcards.py: symbol hit in two test files, source-file input mapping to test_<module>.py and importers, no test found names nearest module, unittest vs pytest layout
3. [ ] Point fm-builder.md and fm-fixer.md at the card for the pre-edit and run-worker moments; run test_card_kinds and sampo backtest --card tests-for
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k TestsFor` → ✗ exit 1 · run.py: no test matches test_callcards with -k TestsFor [ran] [world c30dcdb9a4] (2026-12-03T15:39:40Z)
- (ac 2) `sampo backtest --card tests-for` → ✗ exit 1 · sampo: no card named 'tests-for' (fm lib list, or sampo card list for calling cards) / e.g.: sampo backtest [ran] [world c30dcdb9a4] (2026-12-03T15:39:40Z)
## Log
- 2026-12-03T08:09:40Z created
## Follow-ups captured
