---
id: T-5662
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/movemod.py]
depends_on: []
source: user
created: 2026-11-22T06:08:45Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6818
---
# `sampo module new NAME "summary"` writes the module, its fm shim, its MASTER.md bullet…
## Raw request
> FEATURE: `sampo module new NAME "summary"` writes the module, its fm shim, its MASTER.md bullet and its docs/map line in one call, so the docs-shape classes stay green by construction @plugin/lib/sampo/movemod.py
> CONTEXT: (C46, saving 3) trunk went red on repo-shape gaps again and again (T-5470, T-5506, T-5545, T-5064); the rule reaches builders only as brief text (lanes.py:2471); REPO_SHAPE (core.py:7162) runs after the fact; sampo new has no module template and sampo move only renames (movemod.py). A card cannot do it (repo is 9,732 files against callcards.py:51 MAX_FILES). Tier hint: M.
> DONE-WHEN: a scaffolded module in a scratch copy leaves test_docs and test_left_out green :: python3 plugin/tests/run.py test_module_new -k keeps_shape_green
> DONE-WHEN: the scaffold names the shim, the MASTER bullet and the map line it wrote, one line each :: python3 plugin/tests/run.py test_module_new -k reports_files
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
- 2026-11-22T06:08:45Z created
- 2026-11-26T01:51:35Z batched into T-6818
## Follow-ups captured
