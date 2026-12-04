---
id: T-5666
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/cards]
depends_on: []
source: user
created: 2026-11-22T06:08:45Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6818
---
# A `py-sinks` read card lists dangerous-sink calls in a Python file with line, sink and…
## Raw request
> FEATURE: A `py-sinks` read card lists dangerous-sink calls in a Python file with line, sink and the argument's kind, using stdlib ast so it runs where tree-sitter is absent @plugin/cards
> CONTEXT: (C50, saving 3) sampo find's rule rung needs tree_sitter, which is not installed here (find.py:1013-1020 skips it) and ships four rules plus one regex SQL check (find.py:343, plugin/lib/ladder_rules); the sink list exists only as a trigger regex (core.py:9276); secrets are covered (secrets.py:52, :66) and injection only for web and MCP results (hooks.py:5253, :5307-5310). Tier hint: S.
> DONE-WHEN: `sampo card call py-sinks path=FILE` returns each shell=True, os.system, eval or exec, pickle.loads, yaml.load without a safe loader, verify=False and md5 or sha1 call with its line :: python3 plugin/tests/run.py test_callcards -k py_sinks
> DONE-WHEN: its own tests.json pass :: sampo card test py-sinks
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
- 2026-11-22T06:08:45Z created
- 2026-11-26T01:51:35Z batched into T-6818
## Follow-ups captured
