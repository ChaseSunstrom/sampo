---
id: T-3738
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T22:17:08Z
updated: 2026-11-26T01:49:21Z
steer_method_rate: 0.218
batched_in: T-6592
---
# For any user-facing UI element or feature I build or change in Sampo (panels, views,…
## Raw request
> and maybe allow customizing/resizing in projects/globally too? etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- For any user-facing UI element or feature I build or change in Sampo (panels, views, widgets, layouts), make its size, layout and appearance user-adjustable rather than hard-coded: resizable by the user where that makes sense, and customizable through settings.
- Support two scopes: a global (user-level) setting and a per-project override. A project value overrides the global one, which overrides the built-in default. Document this precedence and keep it the same for every setting.
- Pick the nearby conventions for where settings live (config file format, location, schema, settings UI or commands) from the existing code and reuse them. Don't create a parallel config mechanism.
- Persist resized or customized values across sessions at the scope the user changed them in. Reset to default must be possible per setting and per scope.
- Validate setting values (min/max bounds, types, unknown keys). Invalid or missing values fall back to defaults with a clear warning, never a crash. Existing users with no config see unchanged behavior.
- Go through the whole set of related options, not just the one named: width, height, position, visibility, density, theme or colors, and similar. Say which I included and which I left out and why.
- Cover every surface the feature touches: the code path, config schema, defaults, CLI flags or commands, UI controls, and any other place that reads the setting, so no spot ignores it.
- Add tests for default, global-only, project-only and project-over-global resolution, plus invalid values and persistence. Run them and report real results.
- Update the docs, README, config reference, examples and changelog to describe the new options, scopes and precedence.
- Implement this directly instead of only suggesting it. Where the request is ambiguous (such as the exact set of options), choose a sensible default, state it, and proceed.
- Writing config files inside the project or the user's global config dir is in scope. Do not overwrite or delete a user's existing settings without looking at them first. Anything outward-facing or irreversible (publishing, migrating or deleting existing user config) needs the user's explicit go-ahe…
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
- 2026-11-07T22:17:08Z created
- 2026-11-26T01:49:21Z batched into T-6592
## Follow-ups captured
