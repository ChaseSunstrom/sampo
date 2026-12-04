---
id: T-10191
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T20:02:05Z
updated: 2026-12-02T20:02:05Z
asked: derived
inferred_deps: [T-6661]
inferred_why: T-6661: named in its request
group: T-6002 argv walk allowlist
---
# T-6002 remainder: the ShipArgvWalks allowlist (test_guard.py:7447) names nine hand walks…
## Raw request
> T-6002 remainder: the ShipArgvWalks allowlist (test_guard.py:7447) names nine hand walks of a Sampo verb's argv, not the three in the T-6661 batch (_fm_words, check_args, _fm_sandbox_cmd) — also _fm_stored, _fm_subcommand, _fm_trailing, _fm_sandbox_dirs, _real_fm, _user_only_hit. Convert each to the verb's real parser (cli._build_parser(only=verb), as _ship_parser does) and empty ALLOWED; each conversion keeps every verdict its guard tests pin.
> (a follow-up captured on T-6661)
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
- 2026-12-02T20:02:05Z created
## Follow-ups captured
