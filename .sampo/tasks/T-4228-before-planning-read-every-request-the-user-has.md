---
id: T-4228
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-11T10:03:38Z
updated: 2026-11-26T01:50:08Z
steer_method_rate: 0.218
batched_in: T-6655
---
# Before planning, read every request the user has made in this session and in the inbox,…
## Raw request
> Maybe we need that AI architecture I was talking about before, you might want to read every request ive made here and actually plan them all out as bigger tasks, and maybe you can try defaulting off thinking in the model and build that architecture I was talking about and they'd be better, I don't know, but once the bigger tasks finishes, merge everything in the inbox or whatever into a few of them, and everything else, effeciently, quickly, and allowing you to still improve yourself as you make changes and not have to wait forever for things to take effect and land or whatever, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Before planning, read every request the user has made in this session and in the inbox, not only the latest. Build a ledger mapping each request to the larger task that covers it, so none are dropped.
- Group the requests into a few bigger, coherent tasks by shared goal or surface. Each task gets a plan with its scope, the code, tests and docs it touches, and a checkable done condition.
- Build the AI architecture the user described earlier. Find their description in the history and implement it end to end: a planner that decomposes work into the bigger tasks, workers that execute them, and verification of the results. If the description is missing or ambiguous, state the interpreta…
- Default model thinking to off for the worker steps in that architecture. Keep it a config switch, turn it on per step only where it measurably helps, and compare quality, time and cost against thinking-on on a sample. Report the numbers.
- When the bigger tasks finish, merge the remaining inbox items into a few consolidated tasks plus the rest. Remove overlap and keep each original request traceable to the task that absorbed it. Don't delete the originals without the user's grant.
- Work efficiently and quickly: run independent tasks in parallel, batch related changes, avoid serial waiting, and measure and report elapsed time.
- Don't block on slow landing. Start the next task while earlier ones verify and land, but still verify each change before calling it done, and report failures and skipped steps plainly.
- Let the harness improve itself as it works: refine its own prompts, config and plans. Keep each self-change small, versioned, reversible, tested and logged, and have it take effect without a restart or long wait.
- Act rather than advise: implement the work and update every test, doc and config it touches.
- Keep outward or irreversible actions behind the user's grant. That covers pushing, merging to shared branches, publishing, deleting inbox data, and spending beyond the budget. Do local, reversible work freely.
- End with a faithful report: the ledger of request → task → status, what was verified, and what was skipped or failed.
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
- 2026-11-11T10:03:38Z created
- 2026-11-26T01:50:08Z batched into T-6655
## Follow-ups captured
