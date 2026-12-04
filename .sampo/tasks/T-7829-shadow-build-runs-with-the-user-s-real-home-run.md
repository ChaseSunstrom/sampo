---
id: T-7829
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T02:42:29Z
updated: 2026-12-03T17:56:55Z
asked: derived
inferred_deps: [T-7026]
inferred_why: T-7026: named in its request
---
# Shadow build runs with the user's real HOME: run() passes _clean_env() which keeps HOME,…
## Raw request
> Shadow build runs with the user's real HOME: run() passes _clean_env() which keeps HOME, so model-written code can reach ~/.config/sampo/secrets.env; _run_named already uses a fresh HOME (from T-7026's audit)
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
- 2026-11-29T02:42:29Z created
- 2026-12-03T17:56:55Z dropped: done on trunk: commit 344ee701de; shadow.py:447 mkdtemp fresh HOME and _child_env (shadow.py:525) redirects HOME and XDG dirs
## Follow-ups captured
