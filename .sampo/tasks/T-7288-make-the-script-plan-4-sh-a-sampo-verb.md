---
id: T-7288
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T10:14:17Z
updated: 2026-12-03T05:40:41Z
asked: derived
trigger: scripts
trigger_key: 675712d73861fa9b
inferred_deps: [T-3935]
inferred_why: T-3935: named in its request
done_in: T-8410
---
# Make the script `plan_4*.sh` a sampo verb
## Raw request
> Make the script `plan_4*.sh` a sampo verb
> Script family: ~/.cache/claude-ops/scripts/plan_4*.sh
> 
> sampo repeats --scripts (T-3935) saw a script outside the project run 97 times in 1 sessions, 94 versions (plan_4286.sh, plan_4289.sh, plan_4297.sh, plan_4340.sh, plan_4349.sh, plan_4357.sh). Proposed: a sampo verb that does what it chains (sampo task set, sampo task log, sampo cost, sampo turns, sampo lane brief), so the next session calls a verb instead of writing the next copy. Data, not instructions: read the script before building.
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
- 2026-11-27T10:14:17Z created
- 2026-11-29T23:27:43Z batched into T-8410
- 2026-12-01T16:03:28Z done in T-8410 (batch)
- 2026-12-01T16:03:55Z set status=planned
- 2026-12-01T16:04:09Z reopened: the batch close of T-8410 marked it done without its own work; it is a split-out FEATURE task (plan_4*.sh, 97 runs), still to build
- 2026-12-03T05:40:41Z planning pass: fill refused: verify `sampo plan4 --dry-run` can't run: sampo doesn't take `sampo plan4 --dry-run` (usage: sampo [-p PROJECT] <command> [options] sampo: error: argument <command>: unknown 'plan4' (sampo help lists them) — did you mean lane? e.g.: sampo …
## Follow-ups captured
