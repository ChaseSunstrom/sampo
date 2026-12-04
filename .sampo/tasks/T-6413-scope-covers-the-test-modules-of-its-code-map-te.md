---
id: T-6413
type: FIX
tier: S
status: dropped
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/agents/fm-builder.md, plugin/tests/test_hooks.py]
depends_on: []
source: user
created: 2026-11-25T14:34:41Z
updated: 2026-11-25T14:45:40Z
asked: derived
---
# Scope covers the test modules of its code (map tests_for)
## Raw request
> A task's scope covers the test modules of the code it names (map tests_for), so a builder editing test_hooks.py for a hooks.py task needs no ANDON and no lead answer (T-5686, 2026-11-25)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] an edit of a test module linked by name to scoped code draws no scope note, and scope_drift given the project leaves it out; a folder mention or another module's test still does — verify with `python3 plugin/tests/run.py test_hooks -k test_a_test_module_of_scoped_code_is_inside_the_scope`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T14:34:41Z created
- 2026-11-25T14:45:40Z dropped: made by the plain-CC benchmark run, which leaked the Sampo plugin; duplicate of landed T-6299
## Follow-ups captured
