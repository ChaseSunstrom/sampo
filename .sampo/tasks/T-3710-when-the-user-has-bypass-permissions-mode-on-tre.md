---
id: T-3710
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T19:42:50Z
updated: 2026-11-30T02:45:28Z
steer_method_rate: 0.218
done_in: T-6656
---
# When the user has bypass-permissions mode on, treat it as a standing grant for routine…
## Raw request
> I have bypass permissions on and it isnt getting waved
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- When the user has bypass-permissions mode on, treat it as a standing grant for routine work (reads, edits, tests, builds, local commands). Don't pause for confirmation on those, and don't ask "may I proceed?" first.
- If a permission prompt or block still appears under bypass mode, treat it as a defect to diagnose and fix, not something to work around or ask the user to click through.
- Diagnose every layer that can override bypass: the active mode as actually applied (CLI flag, settings file, session toggle), settings precedence (user, project, local, managed/enterprise policy), explicit deny/ask rules, hooks that return block or ask, protected-path or sandbox restrictions, and a…
- Report the specific cause with evidence (the setting, rule, hook, or log line responsible) and which file or layer it lives in. Don't guess.
- Fix the cause in the narrowest place that works, such as removing a conflicting rule or correcting the mode wiring. Do not widen permissions beyond what the user's bypass setting already implies, and do not edit managed or policy settings you don't own. Tell the user what to change instead.
- Verify the fix by re-running the action that was prompting, confirming it now runs without a prompt, and covering the other tool types (Bash, file edits, network, MCP) that share the path. Report plainly if any still prompt.
- Add a regression check where practical, such as a test or a documented repro, so bypass mode that stops being honored gets caught.
- Update any docs or help text that describe how bypass mode interacts with rules, hooks, and policy if they are wrong or missing.
- Bypass mode does not cover outward-facing, destructive, or irreversible actions (pushing, publishing, sending messages, deleting or overwriting data, spending money, changing credentials). Those still need the user's explicit, specific grant, and one approval doesn't carry over to the next context.
- If the prompt turns out to be a deliberate safeguard, such as a hook or a managed policy the user set, say so and ask whether they want it changed. Don't silently disable it.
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
- 2026-11-07T19:42:50Z created
- 2026-11-26T01:50:08Z batched into T-6656
- 2026-11-30T02:45:28Z done in T-6656 (batch)
## Follow-ups captured
