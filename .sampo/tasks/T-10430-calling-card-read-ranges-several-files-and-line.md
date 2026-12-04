---
id: T-10430
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:39:30Z
updated: 2026-12-03T15:39:57Z
asked: derived
---
# Calling card read-ranges: several files and line ranges in one call, numbered, with the enclosing def named
## Raw request
> Calling card read-ranges: several files and line ranges in one call, numbered, with the enclosing def named
## Interpretation
Reading 1 (chosen): a new read-only calling card plugin/cards/read-ranges/ (card.json, gen.py, check.py, tests.json) that takes explicit ranges for many files (ranges[{file,from,to}] or file:from-to strings), prints numbered lines, merges overlaps, optionally snaps a range to its enclosing def, clips past-end ranges with a note, refuses reversed or fully out-of-range input naming the file's line count, and caps total lines; plus pointer lines in fm-builder.md, fm-fixer.md, fm-reviewer.md. Reading 2 (ruled out): fold explicit ranges into the code-slice card (T-10331) because that card finds by pattern and its AC and tests are already fixed; mixing them widens one card and blocks both on each other.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/read-ranges/ has card.json (read true, hand regexes for sed -n N,Np incl. chained ; forms), gen.py, check.py (every line equals the source at its number; ranges past the end clipped with a note) and tests.json; tests cover two files in one call, overlap merge, snap-to-def, reversed or out-of-range input refused with the file's line count, and the total cap; sampo backtest --card read-ranges counts at least 8000 hand runs; fm-builder.md, fm-fixer.md, fm-reviewer.md point at it — verify with `python3 plugin/tests/run.py test_callcards -k ReadRanges && python3 plugin/tests/run.py test_card_kinds && sampo backtest --card read-ranges`
## Non-goals
## Approach (options → choice → why)
Option 1: new standalone card modelled on py-outline with a small def-header finder for snap and an interval merge; likely outcome: matches the spec in about 150 lines of gen.py, backtest counts the hand runs of sed -n N,Np shapes. Option 2: use-what-exists: reuse the code-slice generator once T-10331 lands; likely outcome: couples to an unlanded task and its pattern-first inputs, so ranges for many files stay awkward. Option 3: do-less: add only hand regexes and pointer lines without a generator; fails if the card has nothing to call, so the pointer is dead. Option 4: a shell wrapper around sed; fails if there is no line-equals-source check and no def snapping or cap. Choice 1 (80%): smallest card that meets every done-when and stays independent of T-10331.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/cards/read-ranges/card.json (read true, ranges[{file,from,to}] or file:from-to strings, snap, cap, hand regexes for sed -n N,Np incl. chained forms) and gen.py (numbered output, overlap merge, snap to enclosing def, clip past end with a note, refuse reversed or out-of-range input naming the file's line count, total line cap)  <- CURRENT
2. [ ] Write check.py (every printed line equals the source at its number) and tests.json, plus a ReadRanges test class in test_callcards.py or a new test_card_read_ranges.py: two files, overlap merge, snap-to-def, reversed and out-of-range refusals, cap
3. [ ] Add the one-line pointer to plugin/agents/fm-builder.md, fm-fixer.md, fm-reviewer.md; run test_callcards -k ReadRanges, test_card_kinds and sampo backtest --card read-ranges (at least 8000 hand runs); tune hand regexes if under
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k ReadRanges && python3 plugin/tests/run.py test_card_kinds && sampo backtest --card read-ranges` → ✗ exit 1 · run.py: no test matches test_callcards with -k ReadRanges [ran] [world c30dcdb9a4] (2026-12-03T15:39:57Z)
## Log
- 2026-12-03T15:39:30Z created
## Follow-ups captured
