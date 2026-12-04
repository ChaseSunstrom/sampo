---
id: T-8745
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T09:13:41Z
updated: 2026-12-03T17:38:34Z
asked: derived
---
# Cpu when: the app match looks at argv[:6] substrings, so a non-Sampo process with…
## Raw request
> FIX: cpu when: the app match looks at argv[:6] substrings, so a non-Sampo process with foreman/sampo in its arguments (vim on a foreman path) gets its scope capped; match argv[0] basename or exact comm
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
- 2026-11-30T09:13:41Z created
- 2026-12-03T17:38:34Z dropped: done on trunk: plugin/lib/sampo/cpu.py:472-479 _is_sampo reads argv[0] basename and first words only, and the rule match (cpu.py:509-510) uses comm or argv[0] basename, so vim on a foreman path is not capped
## Follow-ups captured
