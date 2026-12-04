---
id: T-10330
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:21:13Z
updated: 2026-12-03T08:28:00Z
asked: derived
---
# Calling card def-body: the whole function, method, class, struct or impl by name, found by indentation or brace matching
## Raw request
> Calling card def-body: the whole function, method, class, struct or impl by name, found by indentation or brace matching
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/def-body has card.json (read true, hand regexes), gen.py, check.py, tests.json; tests cover py/rs/js/sh items, ambiguous name, missing name, cap — verify with `python3 plugin/tests/run.py test_callcards -k DefBody && python3 plugin/tests/run.py test_card_kinds`
- [ ] sampo backtest --card def-body counts at least 5000 hand runs — verify with `sampo backtest --card def-body`
- [ ] fm-builder.md and fm-fixer.md point at the def-body card — verify with `grep -c def-body plugin/agents/fm-builder.md plugin/agents/fm-fixer.md`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests (DefBody in test_callcards) for py function, method, class, decorated item; rs fn, impl, struct; js function; sh function; ambiguous name, missing name with nearest, cap  <- CURRENT
2. [ ] Write plugin/cards/def-body card.json, gen.py (ast for Python, brace matching skipping strings and comments for Rust/JS/shell), check.py, tests.json; module-level constants returned too
3. [ ] Point fm-builder.md and fm-fixer.md at the card; run backtest and card_kinds, confirm 5000+ hand runs
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T08:21:13Z created
## Follow-ups captured
