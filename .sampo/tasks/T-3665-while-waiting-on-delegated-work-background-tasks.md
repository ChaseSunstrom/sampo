---
id: T-3665
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T16:32:17Z
updated: 2026-11-29T22:18:18Z
steer_method_rate: 0.218
done_in: T-6680
---
# While waiting on delegated work, background tasks, builds, tests, reviews or other…
## Raw request
> also, you can do work yourself too, instead of sitting idle waiting, you can make active performance fixes too
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- While waiting on delegated work, background tasks, builds, tests, reviews or other agents, do not sit idle: use the time to do useful work yourself in the same session.
- Make active performance fixes proactively: look for and fix slow paths, redundant work, inefficient queries or loops, heavy builds or startup, and unnecessary I/O in the code you are working on, without waiting to be asked per fix.
- Prove each performance fix with a measurement: record a baseline before the change and the same measurement after, using the same method, and report both numbers; revert or flag any change that does not show a real improvement.
- Keep performance fixes behavior-preserving: run the existing tests and checks before and after, add or update tests where the optimized path is not covered, and update docs, comments and benchmarks that the change touches.
- Avoid conflicts with work already in flight: do not edit files or areas that another agent or task is actively changing, keep your changes in separate small commits or diffs, and re-check the current state before editing.
- Keep performance work scoped to what the task touches or is clearly adjacent; list larger or riskier refactors as suggestions with expected gain rather than doing them unprompted.
- Act on local, reversible changes directly, but keep anything outward-facing, destructive or irreversible (pushing, publishing, deploying, deleting data, changing shared infra, spending money) behind the user's explicit grant.
- Report what was done while waiting: what was changed, the measured before/after, what was left alone and why.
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
- 2026-11-07T16:32:17Z created
- 2026-11-26T01:50:22Z batched into T-6680
- 2026-11-29T22:18:18Z done in T-6680 (batch)
## Follow-ups captured
