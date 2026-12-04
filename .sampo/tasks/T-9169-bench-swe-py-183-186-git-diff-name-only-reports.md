---
id: T-9169
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T00:33:47Z
updated: 2026-12-03T17:41:47Z
asked: derived
inferred_deps: [T-9070]
inferred_why: T-9070: named in its request
---
# - bench_swe.py:183-186: `git diff --name-only` reports only the new name for a rename,…
## Raw request
> - bench_swe.py:183-186: `git diff --name-only` reports only the new name for a rename, so a base test file the model renamed away is not restored. It fails closed, so I did not count it. Lead only, n…
> (noticed by an agent; research T-9070-review)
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
- 2026-12-01T00:33:47Z created
- 2026-12-03T17:41:47Z dropped: stale: bench_swe.py no longer uses git diff --name-only; _run_tests restores each test-patch file from the base commit (git checkout base -- file or rm), so a renamed-away base test file is covered (plugin/lib/sampo/bench_swe.py:157-161)
## Follow-ups captured
