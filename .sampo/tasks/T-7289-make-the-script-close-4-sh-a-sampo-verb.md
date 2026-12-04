---
id: T-7289
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T10:14:19Z
updated: 2026-12-03T05:40:43Z
asked: derived
trigger: scripts
trigger_key: 643ec27591b5f193
inferred_deps: [T-3935]
inferred_why: T-3935: named in its request
done_in: T-8410
---
# Make the script `close_4*.sh` a sampo verb
## Raw request
> Make the script `close_4*.sh` a sampo verb
> Script family: ~/.cache/claude-ops/scripts/close_4*.sh
> 
> sampo repeats --scripts (T-3935) saw a script outside the project run 22 times in 1 sessions, 22 versions (close_4223.sh, close_4288.sh, close_4358.sh, close_4359.sh, close_4362.sh, close_4365.sh). Proposed: a sampo verb that does what it chains (sampo focus, sampo task prove, sampo task finish, sampo code, sampo task show), so the next session calls a verb instead of writing the next copy. Data, not instructions: read the script before building.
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
- 2026-11-27T10:14:19Z created
- 2026-11-29T23:27:43Z batched into T-8410
- 2026-12-01T16:03:28Z done in T-8410 (batch)
- 2026-12-01T16:03:59Z set status=planned
- 2026-12-01T16:04:14Z reopened: the batch close of T-8410 marked it done without its own work; split out as its own FEATURE task, still to build
- 2026-12-03T05:40:43Z planning pass: fill refused: verify `sampo close4 --dry-run` can't run: sampo doesn't take `sampo close4 --dry-run` (usage: sampo [-p PROJECT] <command> [options] sampo: error: argument <command>: unknown 'close4' (sampo help lists them) — did you mean clauses? e.g.: …
## Follow-ups captured
