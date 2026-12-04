---
id: T-5619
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
# `sampo export agents|gemini|cursor` gains a `## Calling cards` section: the repo-fit top…
## Raw request
> FEATURE: `sampo export agents|gemini|cursor` gains a `## Calling cards` section: the repo-fit top 8 read cards, one line each with its `sampo card call NAME key=value` form, inside the 32 KiB cap
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: cost.py:1793 agents_md builds rules, corrections, fixes, map, lessons, decisions and the playbook index under AGENTS_CAP 32 KiB (cost.py:1780) with no card section; `sampo export` is cli.py:10056; plugin/integrations/opencode/foreman.ts names no card; `sampo mcp` is stdio only (mcp.py:1), so a token-gated remote MCP is new infrastructure with its own security review and stays out. Emitting every card as a SKILL.md would add 74 skill listings against a listing cap already at its edge (T-5545: Foreman's skill listing 2699 chars against 2600), so emit one index section, not per-card skills. Little for the Claude lead itself.
> CONTEXT: tier S
> DONE-WHEN: `sampo export agents` output holds a `## Calling cards` section of at most 8 lines and the file stays under 32 KiB :: python3 plugin/tests/run.py test_export -k cards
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
