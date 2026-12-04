---
id: T-10433
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:40:09Z
updated: 2026-12-03T15:40:34Z
asked: derived
---
# Calling card json-peek: structure, a dotted-path value or a key search of a JSON file, size-capped
## Raw request
> Calling card json-peek: structure, a dotted-path value or a key search of a JSON file, size-capped
## Interpretation
Reading 1 (chosen): a new read-only calling card plugin/cards/json-peek that shows a JSON file's key tree with types, sizes and list lengths, one dotted-path or [index] value, or a key or value substring search, all size-capped, replacing python -c json.load and jq peeks that flood the context or are refused by the guard. Reading 2 (ruled out): extending json-set-key or json-remove-key with a read mode, because those are write cards with a keep-the-order contract and a read card needs its own read true flag and check.py re-walk.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/json-peek/ holds card.json (read true, files ["$path"], hand regexes for python3 -c json.load and jq over a file), gen.py, check.py (every reported path resolves to the shown value by a re-walk) and tests.json covering the tree at depth 1 and 3, a list-index path, find by key and by value, a missing path naming the nearest keys, invalid JSON reporting line and column, and the cap — verify with `python3 plugin/tests/run.py test_callcards -k JsonPeek && python3 plugin/tests/run.py test_card_kinds`
- [ ] sampo backtest --card json-peek counts at least 300 hand runs and fm-builder.md points at the card next to jsonl-tally — verify with `sampo backtest --card json-peek`
## Non-goals
## Approach (options → choice → why)
Option 1: new card in the py-outline and json-set-key style (card.json, gen.py, check.py, tests.json) using the json module only, with hand regexes for the backtest; likely outcome: matches the existing card contract and reaches 300+ backtest hand runs. Option 2: use-what-exists: tell agents to use sampo data FILE or jq in fm-builder.md; likely outcome: jq peeks stay uncapped and python -c json.load stays refused, so the token waste continues. Option 3: do-less: document a jq recipe only; fails if: agents keep writing python -c probes that the guard refuses and the backtest count stays zero. Option 4: add a CLI verb sampo peek; fails if: harness parity needs the card route reachable through card_call for every role and a verb is not. Choice 1 (85%): cards are the sanctioned read path, json-set-key and py-outline give the exact template, and json-only parsing is safe.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write gen.py (json only, no writes: key tree with types, sizes and list lengths to depth; dotted or [index] path value trimmed with a cut note; find by key or value substring returning paths; max chars cap; invalid JSON line and column; missing path names nearest keys) and check.py (each reported path resolves to the shown value by a re-walk)  <- CURRENT
2. [ ] Write card.json (read true, files, hand regexes) and tests.json for the cases named, add the JsonPeek test hook in plugin/tests/test_callcards.py
3. [ ] Point plugin/agents/fm-builder.md at the card, run the verify commands and the backtest
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k JsonPeek && python3 plugin/tests/run.py test_card_kinds` → ✗ exit 1 · run.py: no test matches test_callcards with -k JsonPeek [ran] [world c30dcdb9a4] (2026-12-03T15:40:34Z)
- (ac 2) `sampo backtest --card json-peek` → ✗ exit 1 · sampo: no card named 'json-peek' (fm lib list, or sampo card list for calling cards) / e.g.: sampo backtest [ran] [world c30dcdb9a4] (2026-12-03T15:40:34Z)
## Log
- 2026-12-03T15:40:09Z created
## Follow-ups captured
