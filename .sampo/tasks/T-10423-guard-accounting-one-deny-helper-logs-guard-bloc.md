---
id: T-10423
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:38:34Z
updated: 2026-12-03T15:40:28Z
asked: derived
---
# Guard accounting: one deny helper logs guard_block and turn_waste for every deny site and filters the probe; stop test rows from the lead's session
## Raw request
> Guard accounting: one deny helper logs guard_block and turn_waste for every deny site and filters the probe; stop test rows from the lead's session
## Interpretation
Reading 1 (chosen): the guard's many deny sites in hooks.py each print their own deny and only some log guard_block/turn_waste, so bus.conflict, intent_conflict and others vanish from the friction digest; add one helper all sites call, filter the self-probe rows in cost.py learned() and recall.py digests, and stop test_docs running under the lead's session so its made-up-flag usage errors stop landing in the real ledger; reword the state-env text. Reading 2 (ruled out): change only the digest counting, because the missing rows are never written, so no reader can count them.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Every PreToolUse deny site logs guard_block and turn_waste through one helper, including bus.conflict and intent_conflict — verify with `python3 plugin/tests/run.py test_hooks -k DenySitesLogged`
- [ ] Probe guard_block rows are excluded from cost.py learned() and recall.py digests — verify with `python3 plugin/tests/run.py test_recall test_cost`
- [ ] test_docs writes no turn_waste row to the real ledger and the state-env text names an allowed form — verify with `python3 plugin/tests/run.py test_docs`
## Non-goals
## Approach (options → choice → why)
Option 1: one _deny helper in hooks.py that emits the JSON, stderr and logs guard_block plus turn_waste, every site routed through it; likely outcome: ledger count matches transcripts, digests rank the real top costs. Option 2: use-what-exists: reuse the existing logging branch near hooks.py 5570 by moving the lease and intent returns after it; likely outcome: works for those two but leaves the other print-and-return sites unlogged. Option 3: do-less: only filter the probe and fix test_docs; fails if the lease, state-env and pgrep denials stay unlogged, so the digest still ranks the wrong rules. Option 4: parse transcripts for refusals instead of logging; fails if it costs a transcript walk per digest (see T-7353). Choice 1 (80%): one helper is the only way every deny site is counted, and tests can enumerate the sites.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the red tests first: DenySitesLogged in test_hooks (lease and intent denies reach the ledger), probe excluded in test_cost and test_recall, test_docs isolation  <- CURRENT
2. [ ] Add the one deny helper in hooks.py (and core.py if the ledger side needs it), route every deny site through it, mark probe rows and filter them in cost.py and recall.py
3. [ ] Isolate test_docs from the real ledger, reword the state-env reason with an allowed form, run test_hooks test_docs test_cost test_recall
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k DenySitesLogged` → ✗ exit 1 · run.py: no test matches test_hooks with -k DenySitesLogged [ran] [world c30dcdb9a4] (2026-12-03T15:40:28Z)
## Log
- 2026-12-03T15:38:34Z created
## Follow-ups captured
