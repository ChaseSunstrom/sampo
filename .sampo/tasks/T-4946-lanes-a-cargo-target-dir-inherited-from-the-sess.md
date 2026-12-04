---
id: T-4946
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T03:22:02Z
updated: 2026-12-02T19:12:28Z
done_in: T-6761
---
# Lanes: a CARGO_TARGET_DIR inherited from the session that points inside another worktree…
## Raw request
> Lanes: a CARGO_TARGET_DIR inherited from the session that points inside another worktree of the same repo (the main checkout's target/, set by an export there) counts as the user's choice in cargo_choice (core.py:2200), so a lane's evidence runs build into the shared folder and an e2e can run another branch's binary (reported by the kith session, its T-0440). Treat a value under a different worktree of the same repo as not this lane's choice and hand the lane its own folder. Done when a test with CARGO_TARGET_DIR set to the main checkout's target gets the lane's own folder from cargo_lane_env, and one set outside every worktree is kept
> (a follow-up captured on T-3288)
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
- 2026-11-18T03:22:02Z created
- 2026-11-26T01:51:03Z batched into T-6761
- 2026-12-02T19:12:28Z done in T-6761 (batch)
## Follow-ups captured
