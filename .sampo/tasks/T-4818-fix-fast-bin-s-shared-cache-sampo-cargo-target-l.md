---
id: T-4818
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T16:59:40Z
updated: 2026-11-16T21:58:13Z
---
# FIX: fast_bin()'s shared ~/.cache/sampo/cargo-target/lane/sampo-fast is overwritten by…
## Raw request
> FIX: fast_bin()'s shared ~/.cache/sampo/cargo-target/lane/sampo-fast is overwritten by other checkouts' builds (a lane's build replaces the binary another checkout's hooks run; found by T-3608's builder): give each checkout its own target or record which tree built it and refuse a mismatch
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
- 2026-11-16T16:59:40Z created
- 2026-11-16T21:58:13Z dropped: premise false: no hook runs the shared target's binary (grep of plugin/hooks, hooks.py and fastbuild.py finds no cargo-target or FAST_BIN; the installer builds in a fresh empty target each time, fastbuild.py:777-802), and test_fast_equiv.fast_bin builds and copies target/lane/sampo-fast into its own temp folder under one flock (test_fast_equiv.py:45-57, T-3571), so another checkout's build can't replace a binary already copied
## Follow-ups captured
