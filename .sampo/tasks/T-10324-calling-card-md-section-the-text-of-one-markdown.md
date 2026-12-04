---
id: T-10324
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:09:00Z
updated: 2026-12-03T15:40:10Z
asked: derived
---
# Calling card md-section: the text of one Markdown heading section, or the heading tree with line spans
## Raw request
> Calling card md-section: the text of one Markdown heading section, or the heading tree with line spans
## Interpretation
Reading 1 (chosen): a new read-only calling card plugin/cards/md-section that returns one heading's section (numbered lines, span, parent chain) or the heading tree with spans, replacing grep '^#' plus guessed sed windows. Reading 2 (ruled out): extend md-append-bullet with a read mode, because that card writes and its contract is a single append; a separate read card keeps the backtest hand-regex group clean.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/md-section/ has card.json, gen.py, check.py, tests.json; tests cover nested section with/without children, fenced #, duplicate heading, missing heading with nearest, tree mode, cap; backtest counts >=300 hand runs; fm-builder.md and write-docs skill point at it — verify with `python3 plugin/tests/run.py test_callcards -k MdSection && python3 plugin/tests/run.py test_card_kinds && sampo backtest --card md-section`
## Non-goals
## Approach (options → choice → why)
Option 1: new card dir modelled on md-append-bullet (card.json, gen.py, check.py, tests.json), fenced-code aware heading parser; likely outcome: works, backtest matches hand greps. Option 2: use-what-exists: reuse the file-outline card with a heading flag; likely outcome: bloats a code-oriented card and blurs its hand regexes. Option 3: do-less: only add a doc hint to write-docs to use sed -n; fails if: it saves no turns and guessed ranges still overshoot. Option 4: regex-only heading scan without fence tracking; fails if: a '#' comment inside a fenced block is taken as a heading. Choice 1 (80%): smallest sharp card, matches the existing card layout.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add plugin/cards/md-section/ card.json (read true, hand regexes), gen.py with fence-aware heading parser, check.py  <- CURRENT
2. [ ] Add tests.json and MdSection tests in test_callcards.py (or test_card_md_section.py) for each case
3. [ ] Point fm-builder.md and write-docs SKILL.md at the card; run sampo backtest --card md-section
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k MdSection && python3 plugin/tests/run.py test_card_kinds && sampo backtest --card md-section` → ✗ exit 1 · run.py: no test matches test_callcards with -k MdSection [ran] [world c30dcdb9a4] (2026-12-03T15:40:10Z)
## Log
- 2026-12-03T08:09:00Z created
## Follow-ups captured
