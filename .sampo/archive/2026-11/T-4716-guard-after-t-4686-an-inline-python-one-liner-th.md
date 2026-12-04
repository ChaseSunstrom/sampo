---
id: T-4716
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T13:45:25Z
updated: 2026-11-15T20:08:12Z
done_in: T-4736
---
# Guard (after T-4686): an inline python one-liner that passes a function to map with…
## Raw request
> guard (after T-4686): an inline python one-liner that passes a function to map with literal project paths is blocked with the reason 'interpreter code too large to read whole', which does not describe it: bind map and pool.map over literal iterables, and give the unbound-parameter verdict its own reason; also decide one rule for a spawn of a command taken from argv (node refuses, python subprocess.run(sys.argv[1:]) allows)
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
- 2026-11-15T13:45:25Z created
- 2026-11-15T17:37:22Z batched into T-4736
- 2026-11-15T20:08:12Z done in T-4736 (batch)
## Follow-ups captured
