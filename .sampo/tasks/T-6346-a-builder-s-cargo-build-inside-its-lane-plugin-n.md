---
id: T-6346
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T09:09:45Z
updated: 2026-11-26T01:49:35Z
asked: derived
inferred_deps: [T-6308]
inferred_why: T-6308: named in its request
batched_in: T-6613
---
# A builder's cargo build inside its lane (plugin/native/target, git-ignored) leaves hard-linked build files, and the pilot then refuses every fix round ('has several hard links'): on 2026-11-25 T-6308's round was skipped this way; lanes build Rust into a target dir outside the lane (CARGO_TARGET_DIR per lane under the cache), or the pilot removes a lane's ignored cargo target dir before its scan
## Raw request
> A builder's cargo build inside its lane (plugin/native/target, git-ignored) leaves hard-linked build files, and the pilot then refuses every fix round ('has several hard links'): on 2026-11-25 T-6308's round was skipped this way; lanes build Rust into a target dir outside the lane (CARGO_TARGET_DIR per lane under the cache), or the pilot removes a lane's ignored cargo target dir before its scan
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane whose builder ran cargo check gets its fix round; no hard-linked build file stays in the lane — verify with `python3 plugin/tests/run.py test_lanepilot -k CargoTargetOutside`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: CargoTargetOutside red on trunk  <- CURRENT
2. [ ] lane env sets CARGO_TARGET_DIR outside the worktree (lanes.lane_env), and the pilot's scan skips nothing else
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T09:09:45Z created
- 2026-11-26T01:49:35Z batched into T-6613
## Follow-ups captured
