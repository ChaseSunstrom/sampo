---
id: T-5450
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-21T20:42:01Z
updated: 2026-11-26T01:49:49Z
steer_method_rate: 0.218
batched_in: T-6631
---
# Every session Sampo starts or spawns uses Opus 5.5 (`claude-opus-5-5`) as its model. Any…
## Raw request
> also use opus 5.5 for sessions, high, and extra for sampo specifically, all others should be high reasoning
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Every session Sampo starts or spawns uses Opus 5.5 (`claude-opus-5-5`) as its model. Any session still on another model is a deviation to fix.
- Sampo's own session, the one that plans, proves and finishes the work, runs at extra-high reasoning effort.
- Every other session runs at high reasoning effort. This covers workers, sub-agents, reviewers, verifiers and any other child sessions. None of them default to a lower level, and none use extra-high.
- Set model and effort explicitly wherever a session is created: launch flags, settings files, environment variables, SDK options and spawn helpers. Don't rely on inherited defaults or on whatever the parent session happens to use.
- Find every place that picks a model or effort, including old hardcoded model IDs, per-role overrides and fallback defaults. Change them all to this scheme so the rule holds on every path, not just the main one.
- Keep the role-to-effort mapping in one place (Sampo = extra-high, everything else = high). Don't scatter literals across the code.
- Update tests, docs, README and config examples that mention the old model or effort levels so they match.
- Add or update a check that fails if a session is created with a different model, or with an effort level that doesn't match its role.
- After changing the config, verify it by starting or inspecting a Sampo session and a non-Sampo session, and confirm the model and effort each one actually reports. Report what was verified and what wasn't.
- If a model or effort setting is unavailable or rejected at runtime, say so plainly. Don't silently fall back to a different model or level.
- This is a standing rule. Apply it to sessions created in the future and in other contexts, not just the ones open now.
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
- 2026-11-21T20:42:01Z created
- 2026-11-26T01:49:49Z batched into T-6631
## Follow-ups captured
