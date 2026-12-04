---
id: T-5962
type: PERFORMANCE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-5947]
source: user
created: 2026-11-22T19:58:04Z
updated: 2026-12-03T12:49:11Z
asked: derived
batched_in: T-6802
---
# Less context per turn for the lead and every subagent, and fewer compactions
## Raw request
> Less context per turn for the lead and every subagent, and fewer compactions
## Interpretation
user 2026-11-22: 'and also reducing how much context you and the builders/subagents need, and how many times you compact, etc. just super super cheap, and quick, and high quality, etc.' Measured: lead median cache read 180,568 tokens/turn; this session compacted several times in a day; review briefs run 20-22k chars (T-5951 22,231, T-5706 20,248) and are re-read on every reviewer turn; builders open 6-13k-line modules (cli 12,896, core 10,633, lanes 8,447, train 6,442 lines); every UserPromptSubmit note still carries a 1,000+ char unverified-merges list (T-5949 caps it); builders report the harness refuses .fm-scratch/report.md, so every full builder report (about 2-4k chars) lands in the lead's context. Reading 1 (chosen): measure each context source per turn and compactions per session, then cut the biggest sources at the source: reports to files, briefs by reference, hook notes capped, symbol ranges instead of whole modules. Reading 2: compact more often; ruled out, a compaction re-reads the whole context and loses detail.
## Assumptions (confidence)
## Acceptance criteria
- [ ] over 24 h after the cuts, the lead's median context per turn and compactions per session, and builder and reviewer median input per lane, are each at least 40% under the saved baseline, with review findings per lane not rising — verify with `python3 plugin/tests/run.py test_cost -k Context`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: sampo cost readers gain --context (bytes per source per turn: hook notes, tool results, agent results, system) and --compactions; the cuts go where the numbers point. fails if: a source can't be told apart in transcripts (shown as other). 2) Hard caps on every source now. fails if: a cap hides what a reader needs. 3) Smaller default models only. fails if: context, not price, is the lever. Choice 1 (80%), with the children below as the first cuts already visible.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] children below, then measure against the T-5950 baseline  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T19:58:04Z created
- 2026-11-26T01:51:26Z batched into T-6802
- 2026-12-03T12:49:11Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
