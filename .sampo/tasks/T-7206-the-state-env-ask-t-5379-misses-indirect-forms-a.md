---
id: T-7206
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T06:49:54Z
updated: 2026-11-30T05:18:31Z
inferred_deps: [T-5379]
inferred_why: T-5379: named in its request
done_in: T-8359
---
# The state-env ask (T-5379) misses indirect forms: a command word from a variable…
## Raw request
> SECURITY: the state-env ask (T-5379) misses indirect forms: a command word from a variable (FOREMAN_STATE=/tmp/s $CMD status), a shell body from a variable or decoded text (bash -c "$BODY", eval), a set with no = (read/printf -v/mapfile/for/declare -n), an ANSI-C word ($'\x73ampo'), and interpreter -c bodies that set os.environ. Add ask cases for each, test first. CLAUDE_CONFIG_DIR and CLAUDE_PLUGIN_DATA: decide whether they join the watched names. Found by the adversary pass on fed9936e0.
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
- 2026-11-27T06:49:54Z created
- 2026-11-29T23:26:39Z batched into T-8359
- 2026-11-30T05:18:31Z done in T-8359 (batch)
## Follow-ups captured
