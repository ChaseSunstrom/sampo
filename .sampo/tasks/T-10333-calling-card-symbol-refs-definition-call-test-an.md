---
id: T-10333
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:30:12Z
updated: 2026-12-03T15:40:02Z
asked: derived
---
# Calling card symbol-refs: definition, call, test and doc sites of a symbol in any language, grouped with counts
## Raw request
> Calling card symbol-refs: definition, call, test and doc sites of a symbol in any language, grouped with counts
## Interpretation
Reading 1 (chosen): a new read-only, file-based calling card plugin/cards/symbol-refs/ (card.json with a hand regex list, gen.py, check.py, tests.json) taking terms[] (whole-word default, substring option), optional dirs/globs, mode refs|counts and a per-group cap, and printing sites grouped as definitions / calls / tests / docs / other with per-file counts, line numbers, enclosing function and trimmed code (counts mode prints a file x term table only); plus one-line pointers in fm-builder.md, fm-reviewer.md and the safe-rename skill. Reading 2 (ruled out): widening py-callers to other languages, because py-callers is AST-based and Python-only with a different output shape, while the target is language-generic (py, rs, md, sh, json, js) and the hand pattern is grep -rn, git grep -n, grep -rl and grep -c.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/symbol-refs/ has card.json (kind py, read true, hand regexes for grep -rn, git grep -n, grep -rl and grep -c shapes), gen.py, check.py and tests.json; tests cover py/rs/md/sh hits, whole-word versus substring, test and doc grouping, counts mode, the cap, and credential files and .git never read — verify with `python3 plugin/tests/run.py test_callcards -k SymbolRefs && python3 plugin/tests/run.py test_card_kinds`
- [ ] sampo backtest --card symbol-refs counts at least 6000 hand runs — verify with `sampo backtest --card symbol-refs`
- [ ] plugin/agents/fm-builder.md, fm-reviewer.md and plugin/skills/safe-rename/SKILL.md each point at sampo card call symbol-refs — verify with `grep -c 'sampo card call symbol-refs' plugin/agents/fm-builder.md plugin/agents/fm-reviewer.md plugin/skills/safe-rename/SKILL.md`
## Non-goals
## Approach (options → choice → why)
Option 1: new standalone card with regex word-boundary matching, a small per-language definition detector (def/class/fn/struct/function/heading/shell name()), path-based test and doc classification, and an enclosing-scope finder; likely outcome: matches the spec, about 200 lines of gen.py, backtest counts the hand runs. Option 2: use-what-exists: call py-callers for .py and grep for the rest; likely outcome: two output shapes, coupling between cards, no counts mode, little saved. Option 3: do-less: only add hand regexes and pointers without a generator; fails if: the pointer is dead because the card has nothing to call. Option 4: a shell wrapper around grep; fails if: no check that each line holds the term, no grouping, no credential or .git exclusion, and it is not a card. Choice 1 (85%): the only option that is language-generic, checkable by recount, and replaces the whole grep sequence in one call.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write tests first: SymbolRefs cases in plugin/tests/test_callcards.py (or a new test_card_symbol_refs.py) and plugin/cards/symbol-refs/tests.json for py/rs/md/sh hits, whole-word versus substring, test and doc grouping, counts mode, the cap, credential files and .git never read; run them red  <- CURRENT
2. [ ] Build card.json (kind py, read true, hand regexes), gen.py (terms, whole-word default, dirs/globs, mode refs|counts, per-group cap, groups with per-file counts, line, enclosing function, trimmed code) and check.py (every reported line contains the term; per-file counts equal a recount); add symbol-refs to CODE_CARDS in test_card_kinds.py; make the tests green
3. [ ] Add the one-line pointer to plugin/agents/fm-builder.md, fm-reviewer.md and plugin/skills/safe-rename/SKILL.md; run test_card_kinds and sampo backtest --card symbol-refs (at least 6000 hand runs) and tune the hand regexes if under
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k SymbolRefs && python3 plugin/tests/run.py test_card_kinds` → ✗ exit 1 · run.py: no test matches test_callcards with -k SymbolRefs [ran] [world c30dcdb9a4] (2026-12-03T15:40:02Z)
- (ac 2) `sampo backtest --card symbol-refs` → ✗ exit 1 · sampo: no card named 'symbol-refs' (fm lib list, or sampo card list for calling cards) / e.g.: sampo backtest [ran] [world c30dcdb9a4] (2026-12-03T15:40:02Z)
- (ac 3) `grep -c 'sampo card call symbol-refs' plugin/agents/fm-builder.md plugin/agents/fm-reviewer.md plugin/skills/safe-rename/SKILL.md` → ✗ exit 1 · plugin/agents/fm-reviewer.md:0 / plugin/skills/safe-rename/SKILL.md:0 [ran] [world c30dcdb9a4] (2026-12-03T15:40:02Z)
## Log
- 2026-12-03T08:30:12Z created
## Follow-ups captured
