---
id: T-5660
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/cards]
depends_on: []
source: user
created: 2026-11-22T06:08:45Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6818
---
# A fix card named for the diagnostic, `diag-unused-import`, removes the imports a linter…
## Raw request
> FEATURE: A fix card named for the diagnostic, `diag-unused-import`, removes the imports a linter flags from a path in one checked call @plugin/cards
> CONTEXT: (C48, saving 4) only one fix card ships (plugin/cards/py-none-guard); the read card py-unused-imports lists the diagnostic but nothing applies it, so the lead still runs read error, read file, edit; cardmine mines four sources and none reads compiler or linter output (cardmine.py:1-22); no profiler reader exists in plugin/lib/sampo. Profiler readers are left out (SKIP below). Tier hint: S.
> DONE-WHEN: `sampo card call diag-unused-import path=FILE` deletes exactly the imports py-unused-imports lists and leaves the file compiling :: python3 plugin/tests/run.py test_callcards -k diag_unused_import
> DONE-WHEN: the card passes its own tests.json :: sampo card test diag-unused-import
> SKIP: profiler-reader cards and the compiler-output flywheel
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
- profiler-reader cards and the compiler-output flywheel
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
