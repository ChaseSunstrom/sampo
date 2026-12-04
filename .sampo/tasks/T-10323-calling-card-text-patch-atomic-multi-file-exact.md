---
id: T-10323
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:09:00Z
updated: 2026-12-03T15:39:35Z
asked: derived
---
# Calling card text-patch: atomic multi-file exact replaces with a count assert and a def-aware diffstat
## Raw request
> Calling card text-patch: atomic multi-file exact replaces with a count assert and a def-aware diffstat
## Interpretation
Reading 1 (chosen): a new write card text-patch under plugin/cards/ (same shape as json-set-key and md-append-bullet) that takes edits[{file, old, new, count|all} | {file, append} | {file, after, insert}], asserts every edit first, writes nothing if any fails, and prints per-file diffstat plus the enclosing def. Reading 2 (ruled out): a change to the Edit tool guard or a new CLI verb, because the mined pattern is agents hand-writing python heredocs and the calling-card runner is where card calls are checked, secret/symlink/.git paths refused and hand runs counted by backtest.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/text-patch/ has card.json (read false, hand regexes for python heredoc replace and sed -i), gen.py, check.py (new file equals old with exactly the stated replacements, line endings kept) and tests.json; tests cover two files in one call, 0 and 2 matches failing atomically with byte-identical files, count=2, append and insert-after, CRLF preserved, stale file edited during the call keeping its edit; backtest counts at least 3000 hand runs; fm-builder.md and fm-fixer.md point at it — verify with `python3 plugin/tests/run.py test_callcards -k TextPatch && python3 plugin/tests/run.py test_edit_cards && sampo backtest --card text-patch`
## Non-goals
## Approach (options → choice → why)
Option 1: new card dir copying the json-set-key layout (card.json with read false and hand regexes, gen.py doing assert-all-then-write, check.py comparing old and new bytes, tests.json) plus TextPatch tests in test_callcards.py or test_edit_cards.py; likely outcome: fits the runner, backtest counts hand runs from history. Option 2: use-what-exists: extend md-append-bullet or json-set-key to take free text; likely outcome: those cards are format-specific (heading, key), so it bends them out of shape and the hand regexes would not match. Option 3: do-less: only add a doc line in fm-builder.md telling agents to use one heredoc per file; fails if: it removes none of the 380 blocked heredocs or the failed non-unique asserts, and nothing is counted. Option 4: a generic python-heredoc rewriter in the guard; fails if: it rewrites arbitrary agent code, which the guard must not do and which cannot be checked. Choice 1 (85%): it is the established card mechanism, deterministic, checkable and counted by backtest.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Read plugin/cards/json-set-key and md-append-bullet (card.json, gen.py, check.py, tests.json) and test_edit_cards.py; write the failing TextPatch tests first (two files, 0 and 2 matches atomic, count=2, append, insert-after, CRLF, stale file)  <- CURRENT
2. [ ] Write plugin/cards/text-patch/ (card.json with read false and hand regexes, gen.py asserting all first then writing atomically with per-file diffstat and enclosing def, check.py, tests.json)
3. [ ] Point fm-builder.md and fm-fixer.md at the card for multi-edit work; run the verify command and sampo backtest --card text-patch (3000+ hand runs)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k TextPatch && python3 plugin/tests/run.py test_edit_cards && sampo backtest --card text-patch` → ✗ exit 1 · run.py: no test matches test_callcards with -k TextPatch [ran] [world c30dcdb9a4] (2026-12-03T15:39:35Z)
## Log
- 2026-12-03T08:09:00Z created
## Follow-ups captured
