---
id: T-5625
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-26T01:51:32Z
batched_in: T-6814
---
# `sampo codemod rename` is symbol-aware for Python and checked: only real identifiers…
## Raw request
> FEATURE: `sampo codemod rename` is symbol-aware for Python and checked: only real identifiers change, then the affected tests run and a red run rolls it back
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: smithmod.py:59 cmd_codemod rename rewrites OLD as a whole word in every tracked text file (strings, comments, same-named symbols) and verifies nothing; `sampo check --affected` exists to run the touched files' tests (canary cmd_codemod, _union_map found); train.py:481 _union_map already resolves registry-file conflicts at land time. Lead effect: one call replaces a Grep, N Edits and a verification re-read per rename.
> DONE-WHEN: on a fixture `sampo codemod rename old_name new_name --apply` changes the def, imports and call sites but not a string or comment holding old_name, and restores every file when the affected tests fail :: python3 plugin/tests/run.py test_scaffold -k codemod
> DONE-WHEN: the preview prints a diff capped at 40 lines plus the file count, so a large rename costs one capped read :: python3 plugin/tests/run.py test_scaffold -k codemod_preview
## Interpretation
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
- 2026-11-22T06:07:16Z created
- 2026-11-26T01:51:32Z batched into T-6814
## Follow-ups captured
