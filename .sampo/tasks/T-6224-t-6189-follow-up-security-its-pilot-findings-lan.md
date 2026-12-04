---
id: T-6224
type: SECURITY
tier: L
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T06:14:37Z
updated: 2026-11-23T06:14:43Z
asked: derived
---
# T-6189 follow-up (security, its pilot findings, landed open): the fork-server folder…
## Raw request
> T-6189 follow-up (security, its pilot findings, landed open): the fork-server folder check sees only the first folder under the temp root, but forkcli makes /tmp/fmtest-<pid>-x/fmfork-<pid>-y (any path component fmfork- counts); a hardlink from Sampo's scratch root (ln src ./f.py) is not judged as confine; name checks are case-sensitive on case-insensitive disks; the trusted roots come from the hook's own TMPDIR/FOREMAN_SCRATCH_ROOT, which can differ from the process that made the tree; tests for the default root, the fallback prefix, realpath lanes and FOREMAN_SCRATCH_ROOT=/tmp; share the root constants with core instead of literal twins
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
- 2026-11-23T06:14:37Z created
- 2026-11-23T06:14:43Z set type=SECURITY
## Follow-ups captured
