---
id: T-6476
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-25T17:50:02Z
updated: 2026-11-26T01:49:30Z
asked: derived
steer_method_rate: 0.218
group: user steers on cost and automation
batched_in: T-6607
---
# Take ownership of the runner (the Sampo harness's job/test/task execution component)…
## Raw request
> So can you do the runner fixes/improvements yourself, again, if stuff like this keeps happening, keep watching it to make sure it doesnt, and fix any bottlenecks
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Take ownership of the runner (the Sampo harness's job/test/task execution component) yourself: when it misbehaves, fails, stalls or recurs a problem like the one just seen, diagnose the root cause and implement the fix or improvement directly, rather than only reporting it or asking the user to do …
- Generalize beyond the specific incident: for each runner failure, fix the underlying class of problem (e.g. flaky handling, hangs, timeouts, bad retries, resource leaks, poor error reporting), and sweep all similar code paths, configs and call sites that share the flaw, not just the one that surfac…
- Add regression protection with each fix: a test or check that reproduces the failure and passes after the fix, plus any needed updates to docs, config defaults, changelog or runbook notes describing the new behavior.
- Keep watching the runner continuously for the rest of the session and on later runs: monitor its logs, status, exit codes, durations and failure/retry rates after each fix and during normal work, confirm the problem does not recur, and report faithfully with evidence (output, counts) if it does or …
- Add durable detection where feasible, such as clear failure logging, health or stall alerts, and duration/queue metrics, so recurrences are caught automatically rather than only by manual observation.
- Proactively find and fix bottlenecks: measure where runner time goes (queueing, startup, serial steps, slow tests, redundant work, resource limits), rank by impact, and fix the biggest ones, such as through parallelism, caching, batching or removing waste, verifying with before/after measurements a…
- Make no change that weakens correctness to gain speed or stability: do not disable, skip or loosen tests, checks, timeouts or safety limits merely to make the runner look healthy; fix the cause.
- Stay within local, reversible changes on the runner and the work it covers; before anything outward-facing, destructive or irreversible (pushing or publishing, deploying, deleting data or branches, changing shared or remote infrastructure, spending beyond the budget, killing processes you did not s…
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
- 2026-11-25T17:50:02Z created
- 2026-11-26T01:49:30Z batched into T-6607
## Follow-ups captured
