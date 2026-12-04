---
id: T-5675
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/callcards.py]
depends_on: []
source: user
created: 2026-11-22T06:08:46Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6819
---
# Card output run from the lead session is fenced as data and injection-scanned, as web…
## Raw request
> FEATURE: Card output run from the lead session is fenced as data and injection-scanned, as web and MCP results already are @plugin/lib/sampo/hooks.py @plugin/lib/sampo/callcards.py
> CONTEXT: (C58, saving 1) fm code fences every tool result (smith.py:4479, :4497) and fences model-card inputs (callcards.py:893); in the lead session card output is Bash stdout, which the PostToolUse injection note skips (hooks.py:5307-5310 scans only WebFetch, WebSearch, mcp__), and read cards return repo text (py-outline docs, md-blockquotes, py-doc-todos). The Board run-a-card endpoint does not exist (live.py:902-919 guards live POSTs only). Tier hint: S.
> DONE-WHEN: a `sampo card call` result holding an instruction-like line gets the injection note :: python3 plugin/tests/run.py test_hooks -k injection_note_card_call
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
- 2026-11-22T06:08:46Z created
- 2026-11-26T01:51:35Z batched into T-6819
## Follow-ups captured
