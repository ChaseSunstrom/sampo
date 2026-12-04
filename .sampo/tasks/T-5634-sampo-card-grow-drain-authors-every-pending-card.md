---
id: T-5634
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-11-26T01:51:32Z
batched_in: T-6814
---
# `sampo card grow --drain` authors every pending card request in value order across…
## Raw request
> FEATURE: `sampo card grow --drain` authors every pending card request in value order across batches until a budget or error stop, and a rerun resumes
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: cardauthor.py:518 grow takes one batch per run and pending() (cardauthor.py:151) sorts by repeat count only; requests.jsonl has 92 rows and authored.jsonl 67 answers (about 25 unanswered), and the ledger already makes reruns resume; no --drain flag (canary grow, pending, outcomes found). Lead effect: indirect: callable cards arrive sooner and junk requests are closed as unfit once.
> DONE-WHEN: with a stub writer and 25 pending requests, grow(drain=True) answers all of them in value order, and a second call after a simulated crash asks no request already answered :: python3 plugin/tests/run.py test_cardauthor -k drain
> DONE-WHEN: `sampo card grow --drain --max-calls 40` prints one line per batch and a final remaining count :: sampo card grow --help | grep -c -- --drain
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
- 2026-11-22T06:07:17Z created
- 2026-11-26T01:51:32Z batched into T-6814
## Follow-ups captured
