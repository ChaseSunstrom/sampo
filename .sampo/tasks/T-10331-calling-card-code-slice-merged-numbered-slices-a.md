---
id: T-10331
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:29:14Z
updated: 2026-12-03T15:39:12Z
asked: derived
---
# Calling card code-slice: merged numbered slices around grep hits or line ranges, each headed by its enclosing def
## Raw request
> Calling card code-slice: merged numbered slices around grep hits or line ranges, each headed by its enclosing def
## Interpretation
Reading 1 (chosen): a new read-only, file-based calling card plugin/cards/code-slice/ (card.json, gen.py, check.py, tests.json) that takes a file plus patterns[]/ranges[], before/after, max_hits and a per-file cap, and prints merged overlapping numbered slices each headed by its enclosing def/fn/class/heading with span; plus one-line pointers in three agent files. Reading 2 (ruled out): extending py-outline or locate-function with a slice mode, because py-outline is Python-only spans and locate-function picks one def, while the target is language-generic (py, rs, md, sh, js, json) and the hand pattern is grep-then-sed.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/code-slice/ has card.json (kind py, read true, inputs schema, examples, files, hand regexes), gen.py, check.py and tests.json, and the CodeSlice test class covers py/rs/md/sh files, overlapping hits merging, the cap, a missing pattern naming the nearest match, and no write — verify with `python3 plugin/tests/run.py test_callcards -k CodeSlice && python3 plugin/tests/run.py test_card_kinds`
- [ ] sampo backtest --card code-slice counts at least 5000 hand runs — verify with `sampo backtest --card code-slice`
- [ ] plugin/agents/fm-builder.md, fm-fixer.md and fm-reviewer.md each carry the pointer line 'grep then sed on one file: sampo card call code-slice' — verify with `grep -c 'sampo card call code-slice' plugin/agents/fm-builder.md plugin/agents/fm-fixer.md plugin/agents/fm-reviewer.md`
## Non-goals
## Approach (options → choice → why)
Option 1: new standalone card with a small per-language header finder (regex def/fn/class/heading, indentation-aware for py) and an interval merge; likely outcome: matches the spec, about 150 lines of gen.py, backtest counts the hand runs. Option 2: use-what-exists: reuse py-outline spans for py headers and a regex fallback for other languages; likely outcome: only py gets precise spans, extra coupling to another card, little saved. Option 3: do-less: only add the hand regexes and pointers without a generator; fails if: the card has nothing to call, so the pointer is dead. Option 4: ship a shell wrapper around grep and sed; fails if: no line-equals-source check, no merge and no nearest-match on a miss, and it is not a card. Choice 1 (85%): it is the only option that is language-generic, checkable by check.py, and gives the backtest a real card to count against.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write card.json (kind py, read true, inputs schema, examples, files ["$path"], hand regexes for grep-n-then-sed shapes), gen.py (patterns literal or regex, ranges, before/after, max_hits, per-file cap, merged overlapping slices with numbered lines, enclosing def/fn/class/heading header with span, nearest-match message on a missing pattern) and check.py (every printed line equals the source line at its number; hits all present or the cap reported)  <- CURRENT
2. [ ] Write tests.json and the CodeSlice test class in plugin/tests/test_callcards.py or a new test_card_code_slice.py: py/rs/md/sh fixtures, overlap merge, cap, missing pattern nearest match, no write; run test_callcards -k CodeSlice and test_card_kinds
3. [ ] Add the one-line pointer to plugin/agents/fm-builder.md, fm-fixer.md and fm-reviewer.md and run sampo backtest --card code-slice (at least 5000 hand runs); tune the hand regexes if under
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k CodeSlice && python3 plugin/tests/run.py test_card_kinds` → ✗ exit 1 · run.py: no test matches test_callcards with -k CodeSlice [ran] [world c30dcdb9a4] (2026-12-03T15:39:12Z)
- (ac 2) `sampo backtest --card code-slice` → ✗ exit 1 · sampo: no card named 'code-slice' (fm lib list, or sampo card list for calling cards) / e.g.: sampo backtest [ran] [world c30dcdb9a4] (2026-12-03T15:39:12Z)
- (ac 3) `grep -c 'sampo card call code-slice' plugin/agents/fm-builder.md plugin/agents/fm-fixer.md plugin/agents/fm-reviewer.md` → ✗ exit 1 · plugin/agents/fm-fixer.md:0 / plugin/agents/fm-reviewer.md:0 [ran] [world c30dcdb9a4] (2026-12-03T15:39:12Z)
## Log
- 2026-12-03T08:29:14Z created
## Follow-ups captured
