---
id: T-10578
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-10577]
source: discovered
created: 2026-12-03T19:11:00Z
updated: 2026-12-03T19:11:27Z
asked: derived
---
# Playbook steps and lessons pruned from the score: step follow rates, retire-flagged and a weekly record (part 2 of T-8640, after T-10577)
## Raw request
> Playbook steps and lessons pruned from the score: step follow rates, retire-flagged and a weekly record (part 2 of T-8640, after T-10577)
## Interpretation
Reading 1 (chosen): on top of T-10577's score, add per-step follow rates for playbooks (playbook_use events gain the followed step numbers), flag steps followed in under a fifth of at least 20 loads as candidates for a mechanical check or removal, add sampo lessons score --retire-flagged that retires only flagged lessons through the existing retire list, and write a weekly lesson_score record from the weekly digest. Reading 2 (ruled out): retire automatically on a timer, because a retire on a noisy rate needs an explicit flag and a views floor first; the weekly job only records.
## Assumptions (confidence)
## Acceptance criteria
- [ ] playbook_use events carry the followed step numbers and sampo lessons score lists each step's follow rate, flagging steps followed in under a fifth of at least 20 loads — verify with `python3 plugin/tests/run.py test_lesson_score -k Steps`
- [ ] sampo lessons score --retire-flagged retires only flagged lessons through the existing retire list with a why naming the rates, never a too-few-to-judge one — verify with `python3 plugin/tests/run.py test_lesson_score -k Prune`
- [ ] a weekly lesson_score record event is written from the weekly digest so a trend is readable — verify with `python3 plugin/tests/run.py test_lesson_score -k Weekly`
## Non-goals
## Approach (options → choice → why)
Option 1: extend playbooks.record_use to store followed step numbers, add step rates to lessonscore, --retire-flagged calling recall's retire path, and one record call in the weekly digest; likely outcome: additive, reversible through the retired list. Option 2: use-what-exists: derive step rates by re-running playbooks.score over each past task at report time; likely outcome: no stored data, but slow over 300 tasks and drifts when a playbook text changes. Option 3: do-less: print step rates only, no retire or record; fails if the bottom items are never acted on. Option 4: holdout (withhold a matched item from a share of tasks by hash); fails if it changes what sessions see without being asked and accumulates slowly: propose it in the report, never turn it on. Choice 1 (75%): stored at close time so the rate is stable, with propose-first pruning.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red tests for Steps, Prune and Weekly in plugin/tests/test_lesson_score.py  <- CURRENT
2. [ ] Extend playbooks.record_use to store followed step numbers and add per-step rates to lessonscore.py
3. [ ] Add --retire-flagged and --record to the verb; call the record from the weekly digest in cost.py
4. [ ] Run the criteria and the playbook tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:11:00Z created
- 2026-12-03T19:11:02Z set depends_on=['T-10577']
## Follow-ups captured
