---
id: T-4835
type: FEATURE
tier: S
status: captured
priority: normal
scope: [plugin/lib/fmguard.py]
depends_on: []
source: followup
created: 2026-11-17T00:44:41Z
updated: 2026-11-17T00:44:41Z
---
# Installer guard: let plain words (filesystem, systemd, executable) through: drop…
## Raw request
> Installer guard: let plain words (filesystem, systemd, executable) through: drop _RUNS_IT_WORDS from _runs_it_installer in fmguard.py once T-4827 has landed, flip the seven plain-word rows in test_installer_call_shape to None and re-add the three allow corpus rows dropped in 3608a38f7. It makes the guard block less, so the land's self-change check needs the user's core yes on this task's commit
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
- 2026-11-17T00:44:41Z created
## Follow-ups captured
