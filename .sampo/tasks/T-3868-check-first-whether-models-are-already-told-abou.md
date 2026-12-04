---
id: T-3868
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T06:33:50Z
updated: 2026-11-26T01:49:31Z
steer_method_rate: 0.218
batched_in: T-6608
---
# Check first whether models are already told about skill routing (which skill handles…
## Raw request
> and maybe we still need to tell models or whatever about the routing (if you're not already doing this) so if something is wrong with sampos loading skills are still able to be used, not sure
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Check first whether models are already told about skill routing (which skill handles what, where it lives, how to invoke it). If so, verify it is accurate and complete rather than duplicating it. If not, add it.
- Routing info must reach models independently of Sampo's skill loader. Put a static, always-present index in the base instructions, with each skill's name, a one-line trigger and its file path.
- Include explicit fallback instructions: if a skill isn't loaded or injected, or loading errors, open the skill file at its listed path and follow it directly.
- Cover every surface that dispatches or hosts a model: each model and tier, role, subagent or child run, entrypoint and prompt template. None may rely solely on the loader.
- Generate the index from the skills' own metadata so there is one source of truth. Add a check that fails when a skill is missing from the index, a path is stale or a trigger description has drifted.
- Make loader failure visible. Sampo should report it loudly (log or surface it) instead of failing silently, and tell the model it is running in fallback mode.
- Prove it with tests. Simulate a broken, empty or erroring loader and show a model still finds and correctly applies a skill via the fallback. Also confirm the normal loading path is unchanged.
- Keep the index compact and measure its token cost, with a stated bound, so the fallback doesn't bloat context.
- Update the docs that describe skills and routing to cover the index, the fallback behavior and how to regenerate or validate the index.
- Make the local changes (prompts, config, generator, tests, docs) directly rather than only advising. Ask the user before pushing, publishing or changing any shared or external configuration.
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
- 2026-11-08T06:33:50Z created
- 2026-11-26T01:49:31Z batched into T-6608
## Follow-ups captured
