---
id: T-5671
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/callcards.py, plugin/cards/py-callers]
depends_on: []
source: user
created: 2026-11-22T06:08:46Z
updated: 2026-11-26T01:51:31Z
batched_in: T-6812
---
# A read card copies only the files that can answer: `py-callers name=start_line…
## Raw request
> PERF: A read card copies only the files that can answer: `py-callers name=start_line --no-cache` finishes in 8 s or less (21 s now) @plugin/lib/sampo/callcards.py @plugin/cards/py-callers
> CONTEXT: (C60, saving 2) measured 2026-11-22 at load average 34: `sampo card call py-callers name=start_line --no-cache` took 21.1 s against grep at 0.013 s; its card.json scope is **/*.py and **/*.pyi, so _scope (callcards.py:583-608) reads up to MAX_FILES 3000 files into memory and copies them to scratch before the jail starts. Built already: result cache by file hash (callcards.py:1163), typed timeout (:44), session breaker (:52), idle priority for the session (cpu.py:16); not built: a global semaphore, a warm daemon, pinned clock and locale (_env, :1157). Tier hint: M.
> DONE-WHEN: a card may declare a text prefilter on an input (py-callers: name), so only files containing it enter the scope :: python3 plugin/tests/run.py test_callcards -k prefilter_scope
> DONE-WHEN: the cold call is bounded :: timeout 8 sampo card call py-callers name=start_line --no-cache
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
- 2026-11-22T06:08:46Z created
- 2026-11-26T01:51:31Z batched into T-6812
## Follow-ups captured
