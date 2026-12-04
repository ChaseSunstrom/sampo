---
id: T-10431
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:39:53Z
updated: 2026-12-03T15:40:25Z
asked: derived
---
# Calling card conflict-hunks: every merge-conflict hunk of the worktree, numbered, both sides labelled
## Raw request
> Calling card conflict-hunks: every merge-conflict hunk of the worktree, numbered, both sides labelled
## Interpretation
Reading 1 (chosen): a read-only calling card conflict-hunks that lists every merge-conflict hunk of the worktree files (default: every file in scope containing column-0 markers), numbered with line span, enclosing def, ours and theirs labels, diff3 base and numbered lines, and flags unpaired markers. Reading 2 (ruled out): a card that also resolves hunks, because resolving is the separate conflict-resolve card (T-10334) and this one stays read-only.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/conflict-hunks/ has card.json (read true, hand regexes), gen.py, check.py and tests.json covering 1 and 3 hunks, diff3, unpaired marker, clean file and a marker-like string line not counted — verify with `python3 plugin/tests/run.py test_callcards -k ConflictHunks`
- [ ] card kinds still valid with the new card — verify with `python3 plugin/tests/run.py test_card_kinds`
- [ ] sampo backtest --card conflict-hunks counts at least 600 hand runs and fm-resolver.md, fm-builder.md, fm-fixer.md point at the card — verify with `sampo backtest --card conflict-hunks`
## Non-goals
## Approach (options → choice → why)
Option 1: new card folder modelled on py-outline (card.json, gen.py, check.py, tests.json) with a column-0 marker scanner in gen.py and an independent recount in check.py; likely outcome: passes the card_kinds and callcards tests, small and self-contained. Option 2: use-what-exists: shell out to git diff --diff-filter=U and git merge-file; likely outcome: needs git state in the sandboxed copy and misses files with hand-made markers, so unreliable. Option 3: do-less: only document the grep and sed pattern in the agent files; fails if: the backtest wants a card and the turns saved (3-4 per conflict) are not realised. Option 4: extend the future conflict-resolve card with a read mode; fails if: that card is write-kind (read false) and a read card needs read true plus its own hand regexes. Choice 1 (85%): smallest, matches the existing card contract, keeps read and write cards separate.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write card.json, gen.py (hunk scan, enclosing def, labels, diff3 base, unpaired flag) and check.py (recount, marker lines at stated numbers)  <- CURRENT
2. [ ] Write tests.json and the ConflictHunks test class covering the six cases
3. [ ] Point the three agent files at the card and run the verify, reading the backtest hand-run count
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k ConflictHunks` → ✗ exit 1 · run.py: no test matches test_callcards with -k ConflictHunks [ran] [world c30dcdb9a4] (2026-12-03T15:40:25Z)
- (ac 3) `sampo backtest --card conflict-hunks` → ✗ exit 1 · sampo: no card named 'conflict-hunks' (fm lib list, or sampo card list for calling cards) / e.g.: sampo backtest [ran] [world c30dcdb9a4] (2026-12-03T15:40:25Z)
## Log
- 2026-12-03T15:39:53Z created
## Follow-ups captured
