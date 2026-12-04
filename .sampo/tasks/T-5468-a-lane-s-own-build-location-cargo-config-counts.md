---
id: T-5468
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T21:04:57Z
updated: 2026-11-21T21:05:13Z
---
# A lane's own build-location cargo config counts as a cache, so its closed worktree is removed
## Raw request
> A lane's own build-location cargo config counts as a cache, so its closed worktree is removed
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] an ignored, unmarked .cargo/config.toml whose only table is [build] with keys from target-dir, jobs, incremental counts as the lane's own cache in lanes._own_cargo_config, and the closed lane's worktree is removed — verify with `python3 plugin/tests/run.py test_lanes -k cargo`
- [ ] a config with any other key or table (a registry, a linker, env) still keeps the lane — verify with `python3 plugin/tests/run.py test_lanes -k cargo`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test: closed lane with an ignored [build] target-dir-only config is removed; one with [target.x] linker stays  <- CURRENT
2. [ ] lanes._own_cargo_config: parse with tomllib, accept {build: {target-dir, jobs, incremental}} only
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-21T21:04:57Z created
- 2026-11-21T21:05:13Z dropped: duplicate of T-5466 (same fix, made twice)
## Follow-ups captured
