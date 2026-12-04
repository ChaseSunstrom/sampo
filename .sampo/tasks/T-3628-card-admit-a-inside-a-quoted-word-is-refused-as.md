---
id: T-3628
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T06:20:17Z
updated: 2026-11-07T06:20:17Z
---
# Card admit: a ; inside a quoted word is refused as code (as the old regex did), which…
## Raw request
> Card admit: a ; inside a quoted word is refused as code (as the old regex did), which refuses CSS greps (grep -o -- '--text-dark: [^;]*' theme.css) and inline contrast checks (python3 -c "r=4.52; assert r >= 4.5"); allow ; in a grep/rg pattern, or read python3 -c / node -e code as one command (T-2994 recheck)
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
- 2026-11-07T06:20:17Z created
## Follow-ups captured
