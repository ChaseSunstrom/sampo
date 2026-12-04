---
id: T-5665
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/callcards.py]
depends_on: []
source: user
created: 2026-11-22T06:08:45Z
updated: 2026-11-27T07:40:47Z
done_in: T-6626
---
# `sampo card call` runs each card write through the same per-file guard fm code uses, so…
## Raw request
> FIX: `sampo card call` runs each card write through the same per-file guard fm code uses, so a card cannot write a file an Edit would be refused @plugin/lib/sampo/callcards.py
> CONTEXT: (C59, saving 3) cmd_card calls call(...) with no guard (callcards.py:1931) although call() takes guard= and _guarded refuses what the guard refuses (callcards.py:1270, :1338), and fm code passes Smith.card_guard on every write (smith.py:4147); the PreToolUse hook sees only the Bash text, never what the card writes, so credentials, state-direct, brief and self-change rules do not apply to a card's writes from the lead session. Scope pinning exists (callcards.py:775). Tier hint: M.
> DONE-WHEN: a write card aimed at a credential path or a state-folder file is refused with `refused:` and writes nothing :: python3 plugin/tests/run.py test_callcards -k cli_call_guards_writes
> DONE-WHEN: a write card inside scope on an open task still applies :: python3 plugin/tests/run.py test_callcards -k cli_call_allows_scoped_write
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
- 2026-11-26T01:49:45Z batched into T-6626
- 2026-11-27T07:40:47Z done in T-6626 (batch)
## Follow-ups captured
