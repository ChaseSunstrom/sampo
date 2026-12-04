---
id: T-10334
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:30:13Z
updated: 2026-12-03T15:40:07Z
asked: derived
---
# Calling card conflict-resolve: apply ours, theirs, both or a replacement per hunk and prove no marker is left
## Raw request
> Calling card conflict-resolve: apply ours, theirs, both or a replacement per hunk and prove no marker is left
## Interpretation
Reading 1 (chosen): a write calling card conflict-resolve under plugin/cards/ in the same shape as json-set-key (card.json, gen.py, check.py, tests.json) that splices ours, theirs, both, both_reversed or replacement text per conflict hunk, or one policy for all hunks, and proves no column-0 marker is left. Reading 2 (ruled out): a general merge tool that computes resolutions itself, because the spec only replaces the hand-built L.index splice heredoc and the choice per hunk stays with the caller. Note: the conflict-hunks card the spec pairs with does not exist on the trunk, so the fm-resolver pointer names conflict-resolve alone and says to read the hunks with grep -n for the markers.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/conflict-resolve/ has card.json (read false, hand patterns for the L.index heredoc shape), gen.py, check.py and tests.json covering ours, theirs, both, both_reversed, replacement text, partial resolution leaving a hunk, CRLF kept, unpaired markers refused with the file unchanged; fm-resolver.md and fm-builder.md point at it — verify with `python3 plugin/tests/run.py test_callcards -k ConflictResolve && python3 plugin/tests/run.py test_edit_cards && sampo backtest --card conflict-resolve`
## Non-goals
## Approach (options → choice → why)
Option 1: new card dir modelled on json-set-key and md-append-bullet, gen.py emits the splice script, check.py compares output with input plus exactly the chosen sides; likely outcome: backtest counts the heredoc runs and the card drops them. Option 2: use-what-exists: git checkout --ours/--theirs or git merge-file; likely outcome: whole-file only, no per-hunk choice or replacement text, and the guard forbids checkout over files, so it cannot cover the pattern. Option 3: do-less: only add the hand regexes to an existing card; fails if: nothing applies a resolution, so no turns are saved. Option 4: ship the card without the CRLF and unpaired-marker refusal tests; fails if: a silent bad splice drops a side, which is the exact harm named. Choice 1 (85%): it matches the established card layout and the loader and backtest contracts.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Reconcile the card.json hand key (loader wants {calls,tokens}, backtest wants a regex list) so one card carries both, then write card.json, gen.py and check.py  <- CURRENT
2. [ ] Write tests.json and the ConflictResolve test class (ours, theirs, both, both_reversed, text, partial, CRLF, unpaired markers refused unchanged)
3. [ ] Point fm-resolver.md and fm-builder.md at the card; run the verify and read sampo backtest --card conflict-resolve (at least 150 hand runs)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k ConflictResolve && python3 plugin/tests/run.py test_edit_cards && sampo backtest --card conflict-resolve` → ✗ exit 1 · run.py: no test matches test_callcards with -k ConflictResolve [ran] [world c30dcdb9a4] (2026-12-03T15:40:07Z)
## Log
- 2026-12-03T08:30:13Z created
## Follow-ups captured
