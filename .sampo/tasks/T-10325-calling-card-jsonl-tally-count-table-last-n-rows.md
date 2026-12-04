---
id: T-10325
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:09:01Z
updated: 2026-12-03T15:39:40Z
asked: derived
---
# Calling card jsonl-tally: count table, last N rows or field projection of a jsonl or json state file
## Raw request
> Calling card jsonl-tally: count table, last N rows or field projection of a jsonl or json state file
## Interpretation
Reading 1 (chosen): a new read-only calling card plugin/cards/jsonl-tally that tallies, tails, heads or projects fields of a jsonl or json file in the worktree, with hand regexes so backtest counts the json.loads-per-line heredoc and python -c shapes it replaces. Reading 2 (ruled out): a general sampo data verb or SQL over files, because sampo data already exists for other shapes and the spec asks for a card with check.py and tests.json like json-set-key.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/jsonl-tally has card.json, gen.py, check.py, tests.json covering group_by+filter, tail+projection, malformed line, json dotted path, cap, missing field; sampo backtest counts >=800 hand runs; fm-builder.md and sampo.md point at it — verify with `python3 plugin/tests/run.py test_callcards -k JsonlTally && python3 plugin/tests/run.py test_card_kinds && sampo backtest --card jsonl-tally`
## Non-goals
## Approach (options → choice → why)
Option 1: new card dir following json-set-key shape (card.json, gen.py, check.py, tests.json) plus tests in test_callcards.py; likely outcome: backtest counts hand runs and builders call it. Option 2: use-what-exists: extend the sampo data verb; likely outcome: not a card, so no hand-run backtest or card calling path. Option 3: do-less: add only a rule line telling builders to use a script; fails if: the script text and guard refusals persist, which is the cost being cut. Option 4: one card per mode (tally, tail, peek); fails if: three cards triple the surface and the hand regexes overlap. Choice 1 (80%): one card with modes picked by inputs matches the spec and the existing card shape.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Read plugin/cards/json-set-key and a read-only card for the card.json, gen.py, check.py, tests.json shape; write the failing JsonlTally tests first  <- CURRENT
2. [ ] Write plugin/cards/jsonl-tally (card.json with hand regexes, gen.py with filter, group_by, fields, tail, head, dotted path, cap, malformed count; check.py group sums equal matched rows)
3. [ ] Point plugin/agents/fm-builder.md and plugin/rules/sampo.md at the card; run the verify command
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k JsonlTally && python3 plugin/tests/run.py test_card_kinds && sampo backtest --card jsonl-tally` → ✗ exit 1 · run.py: no test matches test_callcards with -k JsonlTally [ran] [world c30dcdb9a4] (2026-12-03T15:39:40Z)
## Log
- 2026-12-03T08:09:01Z created
## Follow-ups captured
