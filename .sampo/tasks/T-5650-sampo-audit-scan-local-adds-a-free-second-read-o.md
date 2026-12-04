---
id: T-5650
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:17Z
updated: 2026-12-01T04:24:08Z
done_in: T-6817
---
# `sampo audit scan --local` adds a free second read of the diff by the user's own model,…
## Raw request
> FEATURE: `sampo audit scan --local` adds a free second read of the diff by the user's own model, function by function, as data with file:line
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: funcreview.py (T-4388: one function at a time, a quote check and a second look, flags 23 of 24 seeded functions) runs only inside `sampo code` (smith.py:7887-7895); second.py (plan, rival, debate, session) and auditrun.py (`claude -p` per lens) spend Claude usage and default to sonnet, second.py has no local path; `sampo audit scan` (cli.py:8369 _audit_scan) is mechanical and model-free; test_funcreview.py and test_audit.py exist; no checker-only card kind exists.
> CONTEXT: tier M
> DONE-WHEN: with an injected local answer each changed function gets at most one claim line with file:line, a claim whose quoted text is not in the function is dropped, and with no own or local model the scan prints "no local model" and exits as before :: python3 plugin/tests/run.py test_audit -k scan_local
> DONE-WHEN: `sampo audit scan --local` spends no Claude usage (the budget ledger is unchanged) and never runs for a sensitive project on a non-loopback profile :: python3 plugin/tests/run.py test_audit -k scan_local_free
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
- 2026-11-26T01:51:34Z batched into T-6817
- 2026-12-01T04:24:08Z done in T-6817 (batch)
## Follow-ups captured
