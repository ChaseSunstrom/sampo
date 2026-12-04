---
id: T-7486
type: CLEAN
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T21:27:42Z
updated: 2026-12-03T06:52:13Z
asked: derived
dropped_as: mistake
---
# Louhi computed-path unlinks (plugin/lib/sampo/louhi.py:3017 os.unlink(join(dst, rel)):…
## Raw request
> louhi computed-path unlinks (plugin/lib/sampo/louhi.py:3017 os.unlink(join(dst, rel)): an absolute rel escapes dst; :3343 os.unlink(tool)) need a under-the-root check (pre-existing, found in T-5037's audit)
> (a follow-up captured on T-5037)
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
- 2026-11-27T21:27:42Z created
- 2026-12-03T06:52:13Z dropped: false alarm: plugin/lib/sampo/louhi.py:3069 unlinks join(dst, rel) where rel = os.path.relpath(walk path, planted) (louhi.py ~3029), never absolute; :3395 unlinks join(dst, chk['tool']) where the tool is the constant TOOL = 'tools/rec2csv' (louhi.py:50, set at :2143) and islink/isfile are checked first
## Follow-ups captured
