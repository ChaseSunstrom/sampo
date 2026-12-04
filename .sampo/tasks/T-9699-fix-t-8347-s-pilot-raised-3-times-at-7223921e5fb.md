---
id: T-9699
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:07:33Z
updated: 2026-12-01T22:07:33Z
asked: derived
trigger: lane-exception
trigger_key: 0f88f765f411d524
inferred_deps: [T-8347]
inferred_why: T-8347: named in its request
---
# FIX: T-8347's pilot raised 3 times at 7223921e5fb9: the land stopped asking there
## Raw request
> FIX: T-8347's pilot raised 3 times at 7223921e5fb9: the land stopped asking there
> lane exceptions: T-8347
> CONTEXT: lane ~/.claude/foreman.lanes/T-8347 at 7223921e5fb9. Lens findings and reason: adversary: MEDIUM plugin/lib/sampo/hooks.py:5152 Under a project set to full autonomy, a session whose hook payload cwd is outside every Sampo project (for example after a Bash `cd /tmp`, or inside a…; edge: MEDIUM plugin/lib/sampo/hooks.py:5156 In a non-git project folder whose meta.json is corrupt (e.g. truncated to `{`) and whose autonomy is full, all_projects silently skips it, so find_project …; intent: HIGH plugin/tests/test_hooks.py:1403 Two of the six batched tasks are not touched by the diff: T-7265 (the Genesis capability rule, steer check `test_genesis.GenesisCheck test_hooks.SessionSt…; intent: MEDIUM plugin/lib/sampo/hooks.py:5158 The user's rule reads 'no AskUserQuestion', but the change lets the call through under standard autonomy and on a paused project (the function returns No…; intent: MEDIUM plugin/tests/test_lanepilot_trigger.py:1744 The acceptance criteria for T-6912, T-7269, T-7636 and T-7969 run the unit test module, which checks the decision function with mocks, not t…; maintainer: LOW plugin/lib/sampo/hooks.py:9116 The new branch in _question_nudge that picks the 'AskUserQuestion is refused in this run' text when _ask_denial(pl) is truthy has no test: no test in pl…; operator: LOW plugin/lib/sampo/hooks.py:5161 In a project with standard autonomy, if its meta.json is corrupt, read_meta raises and the except branch refuses AskUserQuestion, so a run a person is wat…; operator: LOW plugin/rules/sampo.md:19 The rule and CHANGELOG say 'under full autonomy or headless, AskUserQuestion is refused', but a paused full-autonomy project still asks (the PANIC branch return…
> DONE-WHEN: the lane is reviewed clean at a new tip, or its findings are fixed on it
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
- 2026-12-01T22:07:33Z created
## Follow-ups captured
