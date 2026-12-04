---
id: T-3769
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T23:35:44Z
updated: 2026-11-26T01:49:44Z
steer_method_rate: 0.218
batched_in: T-6624
---
# Drive mode is on for performance and efficiency work: keep working through the backlog…
## Raw request
> can you turn drive on, so you can keep working on massive performance/effeciency fixes
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Drive mode is on for performance and efficiency work: keep working through the backlog of fixes without stopping to ask permission between steps. Stop only when the work is finished, a grant is needed, or something is blocked.
- Find the biggest costs first by measuring (profiling, benchmarks, timings, memory, query counts, bundle or build size, startup time, I/O, network calls). Rank candidates by measured impact, not by guesswork.
- Take a baseline before each change and re-measure after it with the same method. Keep a change only if the numbers improve. Revert or drop changes that don't help, and report the before and after figures.
- Cover every surface a fix touches: all call sites and duplicated code paths, related hot spots with the same pattern, config and build settings, and any docs, comments or changelog entries that describe the old behavior.
- Prove behavior is unchanged: run the existing tests, lint and type checks before and after, and add or update tests for any path you change that lacks coverage. Never trade correctness, security or readability for speed without saying so.
- Make small, separate, reversible changes (one fix per commit or step, where version control exists) so each gain can be verified or undone on its own.
- Work autonomously inside the working directory and the project's own files, tools and dependencies. Do not wait on the user for routine edits, test runs or measurements.
- Keep these behind an explicit user grant: pushing or publishing, opening PRs, deploying, touching production or shared services, spending money beyond the stated budget, deleting data or files that can't be recovered, rewriting history, and adding or upgrading dependencies that affect others.
- Before deleting or overwriting anything, inspect the target first. Don't run destructive or load-heavy benchmarks against anything outside the local environment.
- Report honestly at each milestone: what changed, the measured gain, what was skipped or failed (with output), and what remains. State verified results plainly, without hedging.
- Keep going until returns diminish: when the remaining candidates each gain little or carry real risk, stop and give a ranked list of what's left.
- This stays in force until the user turns it off or changes the goal.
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
- 2026-11-07T23:35:44Z created
- 2026-11-26T01:49:44Z batched into T-6624
## Follow-ups captured
