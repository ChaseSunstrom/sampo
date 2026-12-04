---
id: T-5624
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-29T17:02:20Z
done_in: T-6815
---
# `sampo graph pack WORDS --budget N` returns the source files the task names, each with…
## Raw request
> FEATURE: `sampo graph pack WORDS --budget N` returns the source files the task names, each with outline signatures, in one call capped at N tokens
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: graph.py:243 pack returns bare paths and ranks noise above the named file: `sampo graph pack "fix the calling card rank function in callcards" --top 6` listed CHANGELOG.md, research logs and .claude/worktrees copies, not plugin/lib/sampo/callcards.py; no skill or rule names `graph pack` (only cli.py:9370 sampo split uses it); map.py:867 outline already gives signatures and `sampo map` has no budget (canary pack, outline, cmd_sym found). Lead effect: one call of at most N tokens replaces a Glob, 2-4 Greps and 3-6 whole-file Reads at the start of a task.
> NEVER: rank a path under .claude/worktrees/, a changelog or a research log above a source file the words name
> DONE-WHEN: `sampo graph pack "fix the calling card rank function in callcards" --budget 1500` lists plugin/lib/sampo/callcards.py in its first 3 files, none under .claude/worktrees/, with signatures, at most 1500 tokens (characters / 4) :: python3 plugin/tests/run.py test_graph -k pack
> DONE-WHEN: the research and refactor skills name this one command in place of the Grep-then-Read opening :: python3 plugin/tests/run.py test_docs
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
- 2026-11-22T06:07:16Z created
- 2026-11-26T01:51:33Z batched into T-6815
- 2026-11-29T17:02:20Z done in T-6815 (batch)
## Follow-ups captured
