---
id: T-10328
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:16:14Z
updated: 2026-12-03T15:39:43Z
asked: derived
---
# Calling card file-outline: line count and a start/end-line outline for md, rs, sh, js and json files, and directory listings
## Raw request
> Calling card file-outline: line count and a start/end-line outline for md, rs, sh, js and json files, and directory listings
## Interpretation
Reading 1 (chosen): a new read-only calling card plugin/cards/file-outline/ (card.json with read true, files ["$path"], hand regexes; gen.py; check.py; tests.json) that prints line count and size then a start/end-line outline for md, rs, sh, js, json and directories, delegating Python to py-outline, plus pointers in fm-builder.md and fm-scout.md. Reading 2 (ruled out): extend `sampo outline` itself, because the ask is a calling card reachable through MCP card_call for Bash-less roles and counted by `sampo backtest --card`, and cards are the generator+checker pattern already used by py-outline.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/file-outline/ has card.json (read true, files ["$path"], hand regexes for wc -l plus heading/fn greps), gen.py, check.py and tests.json covering md, rs, sh, js, json, a Python file delegating to py-outline, a directory and an unknown extension; backtest counts at least 1500 hand runs; fm-builder.md and fm-scout.md point at it — verify with `python3 plugin/tests/run.py test_callcards -k FileOutline && python3 plugin/tests/run.py test_card_kinds && sampo backtest --card file-outline`
## Non-goals
## Approach (options → choice → why)
Option 1: new card modelled on py-outline (gen.py regex outliners per extension, check.py verifying each start line holds the named item and spans nest and stay in file), likely outcome: fits the card runner and backtest, about 300 lines. Option 2: use-what-exists: wrap `sampo outline` output inside a card, likely outcome: reuses the Rust/JS end-line logic from T-5626 but needs a subprocess from a card and gives uneven md/json/sh support. Option 3: do-less: only a line-count card, fails if: the heading and fn outline hand runs (about 1.1k of the 2.96k) are not covered and the 1500 hand-run backtest floor is missed. Option 4: tree-sitter based outliner, fails if: it adds a dependency and is slow under the 250 load. Choice 1 (80%): matches the existing card contract and tests, no new dependencies, Python still delegates to py-outline.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/cards/file-outline/card.json and gen.py: count and size, then start/end-line outline for md headings, rs fn/impl/struct/enum/mod/test, sh functions, js functions/classes, json top-level keys; directory entries with line counts; py delegates to py-outline; unknown extension gives only the count  <- CURRENT
2. [ ] Write check.py (each outline start line holds the named item; spans nest and stay in the file) and tests.json for md, rs, sh, js, json, py, directory, unknown extension; add FileOutline tests in test_callcards.py or a new test_card_file_outline.py
3. [ ] Point fm-builder.md and fm-scout.md at the card; run the verify command and confirm backtest counts at least 1500 hand runs
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k FileOutline && python3 plugin/tests/run.py test_card_kinds && sampo backtest --card file-outline` → ✗ exit 1 · run.py: no test matches test_callcards with -k FileOutline [ran] [world c30dcdb9a4] (2026-12-03T15:39:43Z)
## Log
- 2026-12-03T08:16:14Z created
## Follow-ups captured
