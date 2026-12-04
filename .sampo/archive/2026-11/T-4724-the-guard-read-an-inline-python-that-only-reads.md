---
id: T-4724
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T15:36:40Z
updated: 2026-11-15T20:08:12Z
done_in: T-4736
---
# The guard read an inline python that only reads files (open(f'/proc/{p}/cwd') style…
## Raw request
> The guard read an inline python that only reads files (open(f'/proc/{p}/cwd') style reads, os.readlink, open(...).read() on computed paths) as 'a file the script writes at a computed path' and refused it with no active task; open() with no mode or mode r is a read. Wanted: a computed-path open counts as a write only with a write mode (w, a, x, +) or an unknown mode expression. Pin with the refused command of 2026-11-15.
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
- 2026-11-15T15:36:40Z created
- 2026-11-15T17:37:22Z batched into T-4736
- 2026-11-15T20:08:12Z done in T-4736 (batch)
## Follow-ups captured
