---
id: T-5332
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/kalevala_journal.py, plugin/lib/sampo/hooks.py, plugin/tests/test_kalevala_journal.py]
depends_on: [T-5018, T-5297]
source: user
created: 2026-11-19T06:14:02Z
updated: 2026-11-26T01:51:21Z
parent: T-4339
big_key: journal
big_sig: 0eddbd97
harness_plan: big
batched_in: T-6794
---
# The depth journal: the stack runs on across sessions and compactions
## Raw request
> Child journal of T-4339 (Depth): The depth journal: the stack runs on across sessions and compactions
## Interpretation
T-4339's Design, the interfaces this child touches:
- none names its files: read T-4339's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] append writes one row per level and round to kalevala/depth.jsonl and refuses a second; a fresh process reads resume_point from the journal alone; a torn last line is skipped; mark_compaction and the rows session ids give across() its sessions and compactions; lines() prints one row per level (round, last choice or not enough signal, spent of its share); after a compaction SessionStart adds one line naming the next tick at depth 3 or more and nothing otherwise; PreCompact with no journal does one existence check and returns — verify with `python3 plugin/tests/run.py test_kalevala_journal`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] tests first, then kalevala_journal.py: append, rows, resume_point, mark_compaction, across, lines, note  <- CURRENT
2. [ ] hooks.py: pre_compact calls kalevala_journal.mark_compaction and the compact branch of SessionStart appends kalevala_journal.note(p), each inside try, one existence check when there is no journal
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:14:02Z created
- 2026-11-19T06:20:23Z set depends_on=['T-5018', 'T-5297']
- 2026-11-26T01:51:21Z batched into T-6794
## Follow-ups captured
