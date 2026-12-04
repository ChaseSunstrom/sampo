---
id: T-5688
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-22T06:19:20Z
updated: 2026-11-29T22:18:18Z
steer_method_rate: 0.218
done_in: T-6680
---
# Pause work on kith (the other project/workstream) for now: do not start new kith tasks,…
## Raw request
> You can pause kith for now until all fixes are in place, etc. And go quicker here, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Pause work on kith (the other project/workstream) for now: do not start new kith tasks, commits, or releases until the current fixes are all in place; leave kith's existing state untouched and non-destructive (no deleting, no reverting).
- Treat "all fixes are in place" as the resume condition: keep a concrete list of the outstanding fixes, mark each as done only when it is applied and verified (tests/build/checks pass), and resume kith only once every item is closed.
- Put the full effort on the fixes in the current project first: find every surface each fix touches (code paths, callers, tests, docs, config, changelog) and update all of them, not just the first instance.
- Verify each fix with a concrete check (run the relevant tests, build, lint or reproduction) and report plainly what passed, what failed and what was skipped.
- Work quicker: cut deliberation and narration, act on what is already established, batch independent tool calls in parallel, and give a recommendation instead of surveying options.
- Speed must not skip verification or completeness; do not trade correctness for pace.
- Keep outward-facing or irreversible actions (pushing, publishing, deleting, sending to external services) behind explicit user approval, even while moving faster.
- When all fixes are verified, say so, then ask or note that kith can be resumed, rather than silently restarting it.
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
- 2026-11-22T06:19:20Z created
- 2026-11-26T01:50:22Z batched into T-6680
- 2026-11-29T22:18:18Z done in T-6680 (batch)
## Follow-ups captured
