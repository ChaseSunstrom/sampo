---
id: T-5947
type: PERFORMANCE
tier: L
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T19:34:02Z
updated: 2026-12-03T12:48:53Z
asked: derived
batched_in: T-6802
---
# Cut the token spend of subagents and the lead: tokens per landed lane by role, then the cuts
## Raw request
> Cut the token spend of subagents and the lead: tokens per landed lane by role, then the cuts
## Interpretation
user 2026-11-22: 'and after the performance and efficiency fixes (or during, once stuff becomes seconds), make sure to super improve the cost effeciency and token spend of subagents and yourself, so more can get done and less waste, etc.' Measured 2026-11-22 (sampo cost --days 1 --lead): the lead's median cache read per turn is 180,568 tokens over 4,502 turns in 24 h, about 813M cache-read tokens a day; builder rounds today used 25k-89k tokens each, a delta re-review 18k. Reading 1 (chosen): measure tokens per landed lane split lead/builder/reviewer/fixer, then cut the biggest share first; the lead's context size per turn is the largest lever (every prompt hook injects a long 'Next:' list of unverified merges; tool outputs and notifications re-enter context). Reading 2: only the price per token matters (route to cheaper models); kept as one option, since fewer tokens beats cheaper tokens. Runs during the speed work (T-5935/5936/5937) as merges reach seconds.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo cost reports tokens per landed lane split by role (lead, builder, reviewer, fixer) over a window, with today's baseline saved — verify with `python3 plugin/tests/run.py test_cost -k PerLane`
- [ ] over a 24 h window after the cuts, the lead's median cache read per turn and tokens per landed lane are each at least 40% under the saved baseline, with lanes landed per day not lower — verify with `python3 plugin/tests/run.py test_cost -k PerLaneBaseline`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: sampo cost (--task, --lead, --sessions, --outputs, --by-model) already reads the runs' token usage; add --per-lane joining each landed lane's builder, reviewer and fixer runs (attribution agent and worktree path in the transcripts) and the lead turns between its brief and its land, save a baseline, then cut the largest measured share first. fails if: a subagent transcript names neither task nor worktree (counted as unattributed, shown). 2) Hard per-role token budgets in sampo budget. fails if: a budget stops finishing work (finishing beats saving). 3) Route every possible role to cheaper models (haiku, local). fails if: quality drops and rounds rise. 4) Lead only: compact earlier and trim hook context. fails if: subagents are the bigger share. 5) Do less: a one-off measured report. fails if: nothing lasting is cut. Choice 1 (80%): measure, then 4 and 3 where the numbers point; the first cut (hook notes listing 50+ unverified merges on every prompt) is filed as its own S lane now.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] baseline: add --per-lane to sampo cost (join the runs' token usage to each landed lane's builder, reviewer and fixer runs and the lead's turns between its brief and its land), save today's numbers  <- CURRENT
2. [ ] lead context: cap hook additionalContext lines (the unverified-merges list becomes a count plus one verb), keep notifications as the only copy of agent results, smaller default tool output, earlier compaction by the keeper
3. [ ] subagents: cap builder and reviewer report size, brief size budget, route S builders to haiku or the local builder, reviewers resumed for deltas (already) and given the audit verb so the lead stops re-typing audits
4. [ ] fold in the cost and token lenses of the running speed/cost brainstorm (rounds 3-4) as follow-up briefs
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T19:34:02Z created
- 2026-11-26T01:51:26Z batched into T-6802
- 2026-12-03T12:48:53Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
