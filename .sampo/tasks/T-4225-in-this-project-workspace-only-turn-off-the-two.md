---
id: T-4225
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-11T09:52:15Z
updated: 2026-11-26T01:49:25Z
steer_method_rate: 0.218
batched_in: T-6599
---
# In this project/workspace only, turn off the two named add-ons, "ponytail" and "jqrvis"…
## Raw request
> Also please turn off ponytail here, if it makes your output worse, same with on jqrvis
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- In this project/workspace only, turn off the two named add-ons, "ponytail" and "jqrvis" (spelling as typed; match the closest real name if a config uses a variant), whenever they make output worse. Don't disable either one on a hunch.
- Judge "worse" by observable evidence from the work: lower quality, noise, wrong or bloated output, broken formatting, extra steps, or slowdowns. Compare with and without the add-on, and name the specific degradation.
- Look for each add-on in every place it can attach: project config, settings, hooks, plugins, skills, MCP servers, env vars, shell or editor integration, and instruction files. Disable it at the narrowest project-local scope that works, such as a project-level override or toggle, instead of removing…
- Make each change reversible. Prefer a toggle or override over deleting files, uninstalling, or editing the add-on's own code. Record what was changed and how to turn it back on.
- Do not touch global or user-level config, shared team settings, or other projects without the user's explicit grant. Do not uninstall, delete, or publish anything. Ask first if the only way to disable an add-on reaches beyond this workspace.
- If an add-on is not present or not active here, say so and change nothing. If the name matches nothing or several things, state the best match and ask only if the choice would change the outcome.
- Decide each add-on independently. If one helps and the other hurts, disable only the one that hurts and say why the other stays.
- After disabling, verify the change took effect (for example, that the hook or plugin no longer runs) and that output is no worse than before. If it did not help, restore the add-on.
- Apply this as a standing way of working: if either add-on later degrades output in this workspace, turn it off and report it, without asking again.
- Report what was found, what was disabled, the evidence, and any add-on left on, plainly and without hedging.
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
- 2026-11-11T09:52:15Z created
- 2026-11-26T01:49:25Z batched into T-6599
## Follow-ups captured
