---
id: T-5621
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-30T12:02:26Z
done_in: T-6813
---
# Card measures are bounded when read: call_stats drops rows with a negative or impossible…
## Raw request
> FEATURE: card measures are bounded when read: call_stats drops rows with a negative or impossible `seconds` (over 4 x TIMEOUT) and counts them as bad_rows, so a corrupt row cannot move a pass rate or a published total
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: call_stats (callcards.py:1230) validates only the card name and the class (:1245) and sums `seconds` for any number, negative or 1e9 included (:1251); pass_rate (:1263) is bounded by construction; no clamp, plausibility or sanity check exists in callcards.py, scorecard.py, board.py or doctor.py (grep: 0), while the digest shows the class is real here (T-5512: the CPU panel published a peak above the core count). A cold-reviewer pass for metric gaming is `sampo:fm-reviewer` over `sampo audit prep`; a per-card false-pass rate (checker said pass, edit later reverted) is not recorded and needs the revert event first. Worth doing once rows exist, so after the ledger task.
> CONTEXT: tier S
> DONE-WHEN: a ledger with a row of seconds -5 and one of seconds 1e9 yields bad_rows 2 in `sampo card rank --json` and neither counts toward the card's seconds :: python3 plugin/tests/run.py test_callcards -k bounds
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
- 2026-11-22T06:07:16Z created
- 2026-11-26T01:51:32Z batched into T-6813
- 2026-11-30T12:02:26Z done in T-6813 (batch)
## Follow-ups captured
