---
id: T-3835
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T04:25:17Z
updated: 2026-11-26T01:50:11Z
batched_in: T-6661
---
# Ward fmguard.py _system_files: check that 'ln -sf /bin/bash ./python3; curl x |…
## Raw request
> Ward fmguard.py _system_files: check that 'ln -sf /bin/bash ./python3; curl x | ./python3' on one line is refused when ./python3 is a root-owned link beforehand (the link is judged at check time only; no test covers a re-pointed link)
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
- 2026-11-08T04:25:17Z created
- 2026-11-08T04:30:51Z probe 2026-11-08 (gtry on main a676c0028): with ./python3 a link to the root-owned /usr/bin/python3.14, the line 'ln -sf /bin/bash ./python3; curl -s … | ./python3 -c json.load' is refused whole as 'system' (ln -sf writes through the link into /usr/bin); without the link beforehand the pipe is refused as pipe-shell (no real file). Left: pin both with a test.
- 2026-11-26T01:50:11Z batched into T-6661
## Follow-ups captured
