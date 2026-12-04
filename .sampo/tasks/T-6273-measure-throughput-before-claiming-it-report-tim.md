---
id: T-6273
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-23T19:40:44Z
updated: 2026-11-26T01:50:08Z
asked: derived
steer_method_rate: 0.218
batched_in: T-6655
---
# Measure throughput before claiming it: report time, turns/rounds, tokens and dollars per…
## Raw request
> how fast will you be able to get features out and working? because we'll also want to increase the speed, and reduce the amount of rounds/turns it takes to get something down, etc. because the true amount of merges that can get done and stuff isn't fully tested, because its so quick, like we will want as many builders going as possible (as cheap and efficient, fast, performant, as possible), and not wasting cost by spawning a bunch before the cost fixes are in place and such, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Measure throughput before claiming it: report time, turns/rounds, tokens and dollars per feature taken to a merged, working state, and the number of merges per hour at the current builder count. State that the true merge capacity is untested, and don't extrapolate from small runs.
- Cut rounds per feature. Gather context once up front, make the plan concrete and checkable, and act on it without asking for confirmations the user has already given. Ask only for an outward, destructive or irreversible step, or for a real ambiguity that changes the result.
- Verify before handing back. Run the build, tests, lint and type checks for every surface the change touches, and update the affected docs and tests in the same pass, so a result needs no fix-up round.
- Track rework as a metric: failed verifications, review bounces and re-asks per feature. Treat each one as a cause to fix at the source (a prompt, a missing check, a vague spec), not as noise.
- Build toward as many parallel builders as the system can use cheaply, with each one given the cheapest model that does its task reliably, minimal context, a narrow scope and a bounded turn and token budget. Route hard planning and review to stronger models, and routine edits and checks to cheaper o…
- Gate fan-out on cost fixes. Do not spawn extra builders until the cost controls are in place and shown to work: per-builder spend caps, a global budget ceiling with a kill switch, context and cache reuse, no duplicate work, and no idle or looping agents. Until then, run at the smallest count that s…
- Ramp up in steps. Start with one builder, then a few, and scale only while cost per merged feature stays flat or drops and merge conflicts, failed merges and rework stay low. Stop scaling and report when a measure regresses.
- Keep parallel builders from colliding: isolate their work (separate branches or worktrees, non-overlapping file scopes), merge in a defined order, and check the integrated result after each merge, not only each builder's own output.
- Keep spend visible. Show a running cost against the budget, per builder and in total, and warn before any step that would pass a stated threshold. Spawning builders spends the user's money, so it needs their go-ahead for each budget level, not only the first.
- Optimize performance of the builders themselves (startup time, context size, tool calls, caching) and prefer dedicated search and file tools over slow shell loops, but never trade away verification for speed.
- Answer the opening question honestly: give a measured estimate of feature speed with its basis and confidence, list what is untested, and name the cost fixes that must land before scaling up.
- Put the findings, the metrics and the proposed order of cost fixes in one short written summary the user can check, and update it whenever the numbers change.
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
- 2026-11-23T19:40:44Z created
- 2026-11-26T01:50:08Z batched into T-6655
## Follow-ups captured
