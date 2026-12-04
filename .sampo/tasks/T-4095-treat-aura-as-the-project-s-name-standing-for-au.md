---
id: T-4095
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-09T16:50:56Z
updated: 2026-11-30T02:45:28Z
steer_method_rate: 0.218
done_in: T-6656
---
# Treat "AURA" as the project's name, standing for "Autonomous Unified Reasoning Agent".…
## Raw request
> and AURA stands for: Autonomous Unified Reasoning Agent
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat "AURA" as the project's name, standing for "Autonomous Unified Reasoning Agent". Use exactly that expansion, with that capitalization, wherever the acronym is spelled out.
- Apply it to every surface that spells out or defines the name: README and docs, package metadata and descriptions, CLI `--help` and version text, UI strings, code comments and docstrings, config headers, and commit or release notes.
- Search the work for existing expansions of AURA and any inconsistent spellings or variants. Update them to this wording instead of adding a second definition.
- Where the name first appears in a document or user-facing surface, give the full expansion once. Later uses can stay as "AURA".
- Do not change the identifier "AURA" itself (package names, env vars, file names, class names, URLs) unless asked. Only the spelled-out expansion is affected.
- Check the result by grepping for "AURA" and any older expansion, and confirm that every spelled-out instance matches.
- Save this as a standing project fact so later sessions use it without being told again.
- Do not publish, tag, release, or push anything outward because of this change without the user's explicit grant.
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
- 2026-11-09T16:50:56Z created
- 2026-11-26T01:50:08Z batched into T-6656
- 2026-11-30T02:45:28Z done in T-6656 (batch)
## Follow-ups captured
