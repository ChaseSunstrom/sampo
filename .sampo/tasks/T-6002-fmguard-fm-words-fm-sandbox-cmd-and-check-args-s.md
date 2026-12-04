---
id: T-6002
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T21:54:42Z
updated: 2026-11-26T01:50:11Z
asked: derived
batched_in: T-6661
---
# Fmguard _fm_words, _fm_sandbox_cmd and check_args still hand-walk Sampo verb options…
## Raw request
> fmguard _fm_words, _fm_sandbox_cmd and check_args still hand-walk Sampo verb options (allowlisted in T-5980's ShipArgvWalks): convert each to the verb's real parser and shrink the allowlist to zero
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
- 2026-11-22T21:54:42Z created
- 2026-11-22T21:58:56Z add from T-5980 review: resolve the program path in _fm_subcommand so a renamed symlink to plugin/bin/sampo is recognised; cache _ship_parser import failure and catch BaseException; _push_main raises a typed timeout; _term_grant re-asks the remote once after a short delay and takes the remote name, not 'origin'
- 2026-11-26T01:50:11Z batched into T-6661
## Follow-ups captured
