---
id: T-6542
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T21:50:50Z
updated: 2026-11-29T23:08:23Z
asked: derived
group: agent guard refusals and bypasses
done_in: T-6670
---
# Guard PowerShell bypasses after T-6018/T-6092 (adversary review, code-read): (1) HIGH…
## Raw request
> SECURITY: guard PowerShell bypasses after T-6018/T-6092 (adversary review, code-read): (1) HIGH fmguard.py:2477 env-dump check runs on raw words not comma elements: 'ls .,env:' lists env with values; (2) MED :2450 comma-then-space extra element unjudged when -Path set: 'Set-Content -Path x, ~/.bashrc -Value y'; (3) MED :2399 variable substitution only at statement start: 'if ($true) { $e = "Env:" }; Get-ChildItem $e' in a .ps1; (4) LOW :8034 _bad_flag matches o inside long words so 'sort -Property Name'/'sort -Bottom' are refused. Sweep the class: judge every comma element for every check, refuse variable paths to listing verbs in script mode, exact long-option matching. Red test per row first.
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
- 2026-11-25T21:50:50Z created
- 2026-11-26T01:50:16Z batched into T-6670
- 2026-11-29T23:08:23Z done in T-6670 (batch)
## Follow-ups captured
