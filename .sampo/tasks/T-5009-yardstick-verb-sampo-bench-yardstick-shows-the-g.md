---
id: T-5009
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-5006]
source: user
created: 2026-11-18T20:59:07Z
updated: 2026-11-26T01:50:47Z
inferred_veto: [T-4314]
builder: 2026-11-22T08:32:48Z
builder_model: sonnet
builder_proc: archbox-hardened|pid:[4026531836]|5376|721280
batched_in: T-6730
---
# Yardstick verb: sampo bench yardstick shows the gap per task kind and records it (slice of T-4314)
## Raw request
> Yardstick verb: sampo bench yardstick shows the gap per task kind and records it (slice of T-4314)
## Interpretation
Reading 1 (chosen): a thin CLI verb sampo bench yardstick that calls yardstick.rows/gap/table (from T-5006) for the current project state dir, prints the table (or --json), and appends one row to a ledger file in the state dir. Reading 2 (ruled out): a runner that executes tasks on both arms, because T-5006 aggregates stored results and the three runners already exist.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo bench yardstick prints the gap table and appends one row to the state ledger — verify with `python3 plugin/tests/run.py test_yardstick_cli`
## Non-goals
## Approach (options → choice → why)
1) use what exists: add a yardstick subparser beside seed-review in cli.py and a branch in bench.cmd_bench (before the pause refusal, as it only reads) that calls yardstick.gap/table and appends a JSON line to state/bench/yardstick.jsonl; likely outcome: small, testable via subprocess with a temp state dir. 2) do less: print only, no ledger; fails if the AC needs the recorded row. 3) put the logic in yardstick.py and make bench a pass-through; fails if it widens T-5006 scope and collides with its functions. Choice 1 (86%): thin verb in bench.py and cli.py, logic stays in T-5006.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing CLI test  <- CURRENT
2. [ ] add yardstick subparser in cli.py and a dispatch in bench.cmd_bench calling yardstick.gap/table
3. [ ] docs map and MASTER line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-18T20:59:07Z created
- 2026-11-18T20:59:29Z set depends_on=['T-5006']
- 2026-11-18T20:59:35Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_yardstick_cli`
- 2026-11-22T08:32:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5009.builder.md
- 2026-11-26T01:50:47Z batched into T-6730
## Follow-ups captured
