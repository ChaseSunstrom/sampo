---
id: T-8980
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/worksgrow.py, plugin/lib/sampo/works.py, research/ui-card-examples.md, research/ui-cards-grow.md, plugin/cards/art-abstract/card.json, plugin/cards/art-landscape/card.json, plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py, plugin/lib/sampo/night.py, plugin/tests/test_night.py, plugin/tests/test_works_grow.py]
depends_on: []
source: discovered
created: 2026-11-30T18:06:15Z
updated: 2026-11-30T18:06:15Z
asked: derived
deferred_from: T-6609
inferred_deps: [T-6609]
inferred_why: T-6609: named in its request
---
# Review findings left on T-6609 after its fix rounds
## Raw request
> The lane pilot accepted T-6609 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - edge: MEDIUM plugin/lib/sampo/cardauthor.py:459 With a call budget of 1 (grow --max-calls 1, so writer is None and max_calls=1), a local decline is no longer final: author() returns verdict "error" without recording a row, so the same request stays first in pending() on every run and uses the run's 
> - edge: LOW plugin/lib/sampo/cardauthor.py:171 A ledger row written before this change has no 'asked' key, so all([]) is True and _stands(row, retry=True) treats any old unfit or covered verdict as local-only and re-asks it, including declines a paid writer gave.
> - edge: LOW plugin/lib/sampo/cardauthor.py:459 When the local writers are down (ModelError) and sonnet declines, the decline cannot be confirmed, so author() returns 'error' and nothing is recorded; each grow run pays one sonnet call for the same request until local returns.
> - intent: MEDIUM Only the T-4927 authoring fix is in the diff. T-3112 (3,000 kept design works), T-3227 (about 4,000 UI-card fills) and T-3311 (art cards, the 20-brief A/B and research/T-3311-ab.md) have no code, no card, and no research file in this branch, and the batch block is a session decision (
> - intent: MEDIUM The T-4927 acceptance criterion's verify command names test_card_authoring, which matches no file, so the criterion cannot pass as written. The tests were added to plugin/tests/test_cardauthor.py.
> - intent: MEDIUM plugin/cards/json-set-key/card.json:4 Four card.json kinds were changed from exam:config / exam:docs to cases:config / cases:docs (git-ignore-add, json-remove-key, json-set-key, md-append-bullet). No request asks for this; it changes the yardstick coverage that cardgap reports, since 
> - intent: LOW plugin/lib/sampo/cardauthor.py:413 With --max-calls 2 and no --writer, the call order becomes local then sonnet, so an ordinary draft failure (not a decline) now spends a paid Sonnet call where the old order retried locally at no cost.
> - intent: LOW plugin/lib/sampo/cardauthor.py:171 A ledger row written before this change has no 'asked' key, so all([]) is True and, with --retry, a paid writer's unfit or covered verdict that stood before is treated as local-only and re-asked.
> - intent: LOW plugin/lib/sampo/cardauthor.py:437 The default, no-flag grow now sends every local decline (unfit or covered) to a second writer, normally a paid Sonnet call, so a plain grow pays for a verdict that used to stand at no cost. The user asked for either a retry or a second-writer confirmati
> - operator: MEDIUM plugin/lib/sampo/cardauthor.py:457 With --max-calls 1 (grow passes left=1 to author, cardauthor.py:728), the one call goes to the local writer; if it declines, the early return at 457-460 records no row and returns verdict 'error', so the request stays pending and the same most-repe
> - operator: MEDIUM plugin/lib/sampo/cardauthor.py:171 Ledger rows written before this change have no 'asked' field, so `row.get('asked') or []` is empty and `all(...)` is True; with --retry every historical unfit/covered row is re-asked, and because writer is None the re-ask now adds a paid Sonnet con
> - operator: LOW plugin/lib/sampo/cardauthor.py:437 In a default `sampo card grow` (writer None, batch 10) every local decline now triggers one paid Sonnet call, where before a local decline was final; up to 10 extra paid calls per run, and nothing in the help, docs or CHANGELOG says the default now pa
> - operator: LOW plugin/lib/sampo/cli.py:11727 The --retry help still reads 'ask again for requests an earlier run rejected', and docs/map/files-lib-5.md:12 says '--retry re-asks rejected drafts'; both are now wrong because --retry also re-asks local-only unfit and covered declines (cardauthor.py:166-1
> - operator: LOW plugin/cards/git-ignore-add/card.json:4 Four shipped cards have their kinds rewritten from 'exam:config'/'exam:docs' to 'cases:config'/'cases:docs'; 'exam:' kinds must be one of bug, vuln, none (cardgap.py:9 and 21), so the old values were invalid and the cards were left out of the cov
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T18:06:15Z created
## Follow-ups captured
