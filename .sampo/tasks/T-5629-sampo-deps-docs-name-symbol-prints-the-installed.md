---
id: T-5629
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
# `sampo deps --docs NAME[.symbol]` prints the installed version's signature and first doc…
## Raw request
> FEATURE: `sampo deps --docs NAME[.symbol]` prints the installed version's signature and first doc paragraph read from its source, offline
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: outside.py:362 cmd_deps --calls already gives installed version and call sites (canary dependencies, call_sites, _installed found) but there is no offline docs lookup, so a library question costs a web search or a docs-server call; callcards.py:626 _system_reads shows /usr and sys.prefix readable for a jailed ast read. Lead effect: replaces the largest single tool outputs (a fetched docs page) with at most 30 local lines for the version actually installed.
> NEVER: import the package; read its source with ast only
> DONE-WHEN: `sampo deps --docs json.dumps` prints the dumps signature with its parameters and its first doc line, and `sampo deps --docs nosuchpkg.x` says the package is not installed :: python3 plugin/tests/run.py test_deps -k docs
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
