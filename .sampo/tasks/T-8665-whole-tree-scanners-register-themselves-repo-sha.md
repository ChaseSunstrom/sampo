---
id: T-8665
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:38:47Z
updated: 2026-11-30T06:40:26Z
asked: verbatim
batched_in: T-8672
---
# Whole-tree scanners register themselves; REPO_SHAPE and LIVE_SCANS are generated from…
## Raw request
> FEATURE: Whole-tree scanners register themselves; REPO_SHAPE and LIVE_SCANS are generated from the registry and a lane's gate runs the ones its diff touches
>   95 lane_train_red + 43 trunk_red_shape + 100 postmerge_inherited came from whole-tree classes (test_fast_equiv, test_rename_aliases, test_run, test_docs, test_map_room) that ran only after merge; 73 whole-tree scanners are missing from the hand lists.
>   Cause: REPO_SHAPE (core.py:8865) and LIVE_SCANS (train.py:7791, 7662) are hand lists, so a new scanner is invisible to the lane gate until someone adds it.
>   Fix: a marker on each whole-tree test class registers it with the paths or globs it scans; both lists are built from the registry; a test fails when a class walks the tree without the marker; the lane gate runs every registered scanner whose globs its diff touches.
>   Overlaps: T-8638 (drift lints), T-5996 (in T-6808), T-7901 (in T-8440), T-8455.
>   DONE-WHEN: an unregistered whole-tree class fails the registry test and a lane touching docs/ runs test_docs in its own gate :: python3 plugin/tests/run.py test_accept_shape test_train
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This steers brainstorm T-8623 (ideas: research/brainstorm-20261130-001228/ideas.md). The items below are the gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29). Each joins one of four batches (lead and subagent economy, review and close, lifecycle, escapes caught in the lane) built in parallel lanes and landed in one train. Fix the class, not the instance.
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
- 2026-11-30T06:38:47Z created
- 2026-11-30T06:40:26Z batched into T-8672
## Follow-ups captured
