---
id: T-5727
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-22T07:16:13Z
updated: 2026-12-02T22:30:45Z
steer_method_rate: 0.218
batched_in: T-6607
---
# When a command fails or a workflow keeps costing extra turns, find the root cause (wrong…
## Raw request
> And also fixing stuff like that that costs extra turns, where you just failed a command, and keep having to create scripts that waste context and time, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- When a command fails or a workflow keeps costing extra turns, find the root cause (wrong flag, missing tool, bad path, permissions, environment quirk, wrong working directory) and fix it, instead of retrying variations or working around it.
- Before running a command, check what it depends on (tool exists, correct syntax for this OS and shell, correct directory, required permissions), so a predictable failure doesn't use up a turn.
- If the same failure or workaround comes up a second time, treat it as a pattern. Make one durable fix (a small reusable helper, alias, Makefile or package script, config change, or corrected invocation), not another one-off script.
- Prefer the dedicated file and search tools and existing project scripts over writing throwaway scripts. Write a new script only when no existing tool covers the job. When one is justified, keep it small, put it in a scripts directory outside any untrusted data, and reuse it afterward.
- Keep context lean. Don't paste large outputs or repeat long scripts. Filter, limit or summarize command output, and batch independent calls in parallel.
- Look at the whole class of problem, not just the instance. Check nearby commands, scripts, docs, and test or build configs for the same flaw and fix them in the same pass.
- Verify each fix by re-running the failed step and confirming it now works. Report plainly what was fixed, what was verified, and anything left unresolved.
- Save non-obvious lessons that would otherwise cost turns again (environment quirks, correct invocations, tool gotchas) to persistent memory or the project's notes, without duplicating what the repo already records.
- Get the user's approval before any fix that is outward-facing, destructive or hard to reverse. That includes global or system installs, sudo or system config changes, deleting or overwriting files, and anything sent to an external service. Local, reversible fixes can be made directly.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Look at the real surface first (K-10F928): open the real thing the user looks at (the task list) and record what you see (sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T07:16:13Z created
- 2026-11-26T01:49:30Z batched into T-6607
- 2026-12-02T22:30:45Z reported again on 2026-11-22T22:21:55Z (K-10F928, said 6x: automating to reduce unnecessary context and turns) while open; the work goes on
## Follow-ups captured
