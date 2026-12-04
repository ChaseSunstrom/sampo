---
id: T-3749
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T22:27:29Z
updated: 2026-11-30T08:29:42Z
steer_method_rate: 0.218
done_in: T-6634
---
# Before choosing any tool, command, skill, subagent, model, API, config option or…
## Raw request
> use them for what theyre made for, not just whatever, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Before choosing any tool, command, skill, subagent, model, API, config option or library, work out what it was designed for, and use it only for that. Check its docs, `--help`, schema, README or source when the purpose isn't obvious.
- Prefer the purpose-built option over a generic one. Use dedicated file read, search and edit tools over shell one-liners. Use a project's own test, build, lint and migration commands over ad hoc substitutes. Use a specialized subagent or skill for the work it exists for, and a model sized to the ta…
- Don't repurpose something as a workaround just because it happens to work, such as using a config flag as a hack, abusing a field for unrelated data, or running a general-purpose agent where a specific one exists. If no fit-for-purpose option exists, say so, name the closest option and its tradeoff…
- Apply this to everything Sampo touches: code abstractions (functions, types, modules, fields), tests (unit tests for logic, integration tests for wiring), docs (each doc type holds what it is for), and measures and checks (each metric or gate verifies what it was built to verify).
- Don't count a check as proof when it wasn't built to establish that claim. A passing lint run doesn't show behavior is correct, and a type check doesn't replace a test.
- When code already contains something misused for a purpose it wasn't made for, and it falls within the task, fix it or flag it. Don't copy the pattern.
- Act on this by choosing correctly the first time. Don't ask the user to confirm the obvious fit. Ask only when two options fit the purpose equally well and the choice is consequential.
- Keep outward-facing, destructive or irreversible uses behind the user's grant, even when the tool is the right one for the job. That covers publishing, deleting, force-pushing, deploying, sending messages and spending money.
- In the final report, when a non-obvious tool or approach was chosen, state what was used and why it fits. Also state any case where the best-fit tool was unavailable and a substitute was used.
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
- 2026-11-07T22:27:29Z created
- 2026-11-26T01:49:52Z batched into T-6634
- 2026-11-30T08:29:42Z done in T-6634 (batch)
## Follow-ups captured
