---
id: T-9201
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T02:56:32Z
updated: 2026-12-01T02:56:32Z
asked: derived
inferred_deps: [T-6668]
inferred_why: T-6668: named in its request
---
# fmguard._FM_INTERNALS misses importlib.util.spec_from_file_location loads of…
## Raw request
> SECURITY: fmguard._FM_INTERNALS misses importlib.util.spec_from_file_location loads of plugin/lib/sampo files, so a draft can load Sampo modules by path past the T-6668 ward (fmguard.py ~3854; pre-existing, found in T-9185 review)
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
- 2026-12-01T02:56:32Z created
## Follow-ups captured
