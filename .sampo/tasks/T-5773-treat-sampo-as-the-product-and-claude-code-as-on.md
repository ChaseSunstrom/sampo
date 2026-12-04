---
id: T-5773
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-22T08:19:30Z
updated: 2026-11-27T03:39:02Z
steer_method_rate: 0.218
done_in: T-6611
---
# Treat Sampo as the product and Claude Code as one surface of it. Every feature, rule,…
## Raw request
> And everything shouldn't be specific to Claude code but all of sampo, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat Sampo as the product and Claude Code as one surface of it. Every feature, rule, setting, prompt, hook, and behavior you add or change must work across all of Sampo (every harness entry point, agent, model/provider backend, and client surface), not only Claude Code.
- Before building or editing, check whether the logic lives in a Claude Code-specific place (its CLI, SDK, config paths, tool names, slash commands, or `CLAUDE.md` conventions). If it does, move it into the shared Sampo core and leave Claude Code as a thin adapter.
- Remove hardcoded Claude Code assumptions where you find them in the area you touch: names, paths such as `~/.claude`, env vars, tool and permission vocabulary, prompt wording, and model IDs. Replace them with Sampo-neutral names or configuration. Where Claude Code needs its own behavior, isolate it…
- Write user-facing text, docs, comments, error messages, and prompts in terms of "Sampo" (or a neutral term), and mention Claude Code only where the content is truly specific to it.
- Apply a rule or preference the user gives to all of Sampo by default, not just the current session or tool. Where it is stored, put it in the shared Sampo location rather than a Claude Code-only file. If it can only be stored in a Claude Code-specific place, say so and name the gap.
- Cover every surface the change touches: code, config schema and defaults, tests, docs, examples, and migrations or back-compat for existing Claude Code users. Don't leave the other surfaces to be done later.
- Test the shared behavior independently of Claude Code, and keep a separate test for each adapter. A change counts as done only when it passes for Claude Code and for at least one non-Claude Code path.
- When a change can't be made generic, or generalizing would break something, say exactly what stays Claude Code-specific and why. Don't silently narrow the scope.
- Make the generalizing edits directly without asking. Keep outward, destructive, or irreversible steps (publishing, deleting or renaming user config, breaking migrations) behind the user's explicit approval.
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
- 2026-11-22T08:19:30Z created
- 2026-11-26T01:49:33Z batched into T-6611
- 2026-11-27T03:39:02Z done in T-6611 (batch)
## Follow-ups captured
