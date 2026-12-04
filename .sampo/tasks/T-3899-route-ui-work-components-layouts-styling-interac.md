---
id: T-3899
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T07:37:24Z
updated: 2026-11-26T01:49:28Z
steer_method_rate: 0.218
batched_in: T-6604
---
# Route UI work (components, layouts, styling, interaction behavior, frontend visual…
## Raw request
> I would like UI work to be done by Opus though, if possible, etc. but we don't need Sampo to spawn a subagent for every little thing, we can reuse them and whatever, or you can do it, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Route UI work (components, layouts, styling, interaction behavior, frontend visual polish, and the screenshots or browser checks that verify them) to an Opus model whenever one is available. If Opus is unavailable, fall back to the best available model and say so in the report.
- Treat "UI work" as the whole surface a UI change touches: markup, styles, state and interaction logic, accessibility, responsive behavior, and the related tests and docs. Hand it over as one coherent unit rather than split across models.
- Do not spawn a subagent for every small task. Do trivial or tightly scoped edits (a copy tweak, a one-line style fix, a rename) directly in the current session, whichever model is running.
- Reuse an existing subagent, especially a running Opus UI worker, for follow-up UI tasks instead of spawning a new one. Give it the accumulated context so it does not restart from scratch.
- Spawn a new subagent only when the work is substantial or independent enough that delegation clearly pays off, such as a multi-file UI feature, a parallelizable chunk, or work that needs fresh isolated context.
- Let the orchestrator do non-UI work itself or delegate it at its own discretion. The Opus preference applies to UI work only and does not require delegating everything else.
- Delegation changes who does the work, not the standard: UI work still has to be verified (build, tests, and a visual or browser check where possible) before it is reported done.
- Keep outward-facing or irreversible actions (pushing, deploying, publishing, deleting, spending beyond the budget) behind the user's explicit grant, whichever model or subagent is doing the work.
- Report which model did the UI work and whether a subagent was reused, spawned, or skipped.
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
- 2026-11-08T07:37:24Z created
- 2026-11-26T01:49:28Z batched into T-6604
## Follow-ups captured
