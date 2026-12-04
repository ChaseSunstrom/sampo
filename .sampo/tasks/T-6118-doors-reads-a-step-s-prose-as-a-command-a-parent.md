---
id: T-6118
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:16:13Z
updated: 2026-11-26T01:50:36Z
asked: derived
batched_in: T-6707
---
# Doors reads a step's prose as a command: a parenthetical list of test cases ('rm with a…
## Raw request
> FIX: doors reads a step's prose as a command: a parenthetical list of test cases ('rm with a test path, python -c, /bin/sh, …') made a one-way door on /bin/sh, snapshotted /usr/bin/sh into door-snapshots and wrote 'Undo: cp -a …/usr/bin/sh /usr/bin/sh' into the brief (a builder flagged it as wrong). Only a command-shaped clause (a backticked or leading command) counts, and system paths (/usr, /bin, /sbin, /etc, /lib, /boot, /dev, /proc, /sys) are never snapshot or undo targets; test with that step text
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
- 2026-11-23T03:16:13Z created
- 2026-11-26T01:50:36Z batched into T-6707
## Follow-ups captured
