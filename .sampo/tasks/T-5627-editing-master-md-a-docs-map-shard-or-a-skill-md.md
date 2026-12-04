---
id: T-5627
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-26T01:51:34Z
batched_in: T-6816
---
# Editing MASTER.md, a docs/map shard or a SKILL.md runs the size caps at the edit, not in…
## Raw request
> FEATURE: Editing MASTER.md, a docs/map shard or a SKILL.md runs the size caps at the edit, not in the full suite
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: hooks.py:2877 _onwrite checks syntax, frontmatter presence and stack-card lint only; the byte, line and description caps live in doctor.py:616 map_shape, selfcheck.py:321 map_room and new.py:387, run by doctor, test_docs and a train gate (canary _onwrite, map_shape, map_room found); MASTER.md holds 74,209 of 90,000 bytes. Lead effect: one hook line at the Edit replaces a red `sampo check` run, its log read and a re-edit.
> DONE-WHEN: writing a docs/map shard past 90000 bytes or a line past 2000 characters, or a SKILL.md description over 125 characters, returns the onwrite problem naming file, cap and excess :: python3 plugin/tests/run.py test_onwrite -k cap
> DONE-WHEN: the check adds no measurable time to a hook call that writes any other file :: python3 plugin/tests/run.py test_bench_hooks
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
- 2026-11-26T01:51:34Z batched into T-6816
## Follow-ups captured
