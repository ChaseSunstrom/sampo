---
id: T-4238
type: FEATURE
tier: GIANT
status: planned
priority: normal
scope: []
depends_on: [T-4336, T-4337, T-4338, T-4339]
source: user
created: 2026-11-11T10:28:27Z
updated: 2026-11-26T01:50:49Z
base_note: Calibration: this plan states Choice 70% where FEATURE L closes (91) held on the first finish 92% of the time: 22 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
big_branch: big/T-4238
big_cut: 8bbc2c773aaad5bc92b7c65a7b1d3967c86ba4cf
batched_in: T-6734
---
# PROGRAMME 7 Kalevala: Sampo improves itself without being asked, on its own data
## Raw request
> PROGRAMME 7 Kalevala: Sampo improves itself without being asked, on its own data
## Interpretation
Reading 1 (taken): 'recursively improve' is a generation loop run as a GIANT task: inputs (misses, lens yield, measures), a build round, a review of what shipped, and a brainstorm on top, each generation recording what landed and its measured effect. Reading 2 (ruled out): more brainstorm rounds; ruled out because ideas that never land improve nothing (the landed share is the measure).
## Assumptions (confidence)
## Acceptance criteria
- [ ] each generation records what landed and its measured effect — verify with `sampo kalevala --help`
## Non-goals
## Approach (options → choice → why)
1) Generations as GIANT tasks fed by the three measures; fails if: a generation plans more than it lands, so a generation may not open until the previous one's landed share passes a floor.
2) Keep the idea funnel as is; fails if: the backlog grows without effect.
3) use what exists: kalevala, mission, mandate, ideas, moons, the exam, sampo big; likely outcome: choice 1.
4) do less: only the scorecard; fails if: nothing acts on it.
Choice: 1 on 3 (70%).
## Risks and rollback
A generation can ship volume without effect: its landed share and measured effect gate the next one. Moons at scale cost model time: bulk is local models, cheap first. Each milestone lands as its own merges and is reverted the same way; a measure that moves the wrong way for two days running stops the programme at that milestone (sampo measure, exit 1) until the cause is named in its brief.
## Execution prompt
## Steps
1. [ ] the scorecard (T-3845) and the long-horizon exam as the loop's inputs  <- CURRENT
2. [ ] a generation is a GIANT task: plan, expand, run, review
3. [ ] moons at scale, kept and used (T-3042, T-3310, T-3051)
4. [ ] depth: Kalevala of Kalevala (T-3312)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T10:28:27Z created
- 2026-11-11T16:55:38Z set tier=GIANT
- 2026-11-11T16:56:00Z big expand: made m1=T-4336, m2=T-4337, m3=T-4338, m4=T-4339
- 2026-11-26T01:50:49Z batched into T-6734
## Follow-ups captured
## Design
decision: every measure below is a number from the ledger, read by one verb: sampo measure NAME [--max N | --min N] [--window DAYS], exit 1 when the number misses; a milestone that adds a measure registers it there
decision: a milestone is a big task with its own full plan, written when it starts; open inbox and queue items are adopted as its children (sampo big adopt), never copied
decision: built means used: a milestone lands only when its capability has a caller on the default path
decision: a generation's output is one GIANT task with milestones, not hundreds of loose tasks; a generation may not open until the landed share of the previous one passes a floor
interface: the loop's inputs are the measures of programmes 1 to 3 (accept-to-live, the local-model gap, avoidable steers) and the direction's scorecard (T-3845)
decision: each generation ends by rewriting its own prompts from its misses: the asks the user had to make that no brainstorm predicted, and each lens's yield
decision: bulk idea work runs on local models; ideas are grounded against the code before any is built, and each landed idea records its measured effect
## Breakdown
[m1] The inputs
tier: XL
outcome: the direction's scorecard and the long-horizon exam against plain Claude Code run on a schedule and feed the next generation's pack (T-3845, T-3057, T-3365)
covers: 1

[m2] A generation is a GIANT task
tier: XL
outcome: sampo kalevala gen writes a GIANT task: plan, check, expand, run, review; its close records what landed and each item's measured effect
after: m1

[m3] Moons at scale
tier: HUGE
outcome: ten thousand kept moonshots, grounded, exported and used by the generations (T-3042, T-3310, T-3051)
after: m2

[m4] Depth
tier: XL
outcome: Kalevala of Kalevala: a generation can improve the generation process itself to a chosen depth, and shows it runs on across compactions (T-3312)
after: m2
## Integration
criterion: each generation records what landed and its measured effect, and its landed share is at least 60 percent :: sampo measure generation-landed-share --min 0.6
covers: 1
## Build vs reuse
Reuse: sampo ideas, mission, research, the moons funnel, Rune generations, louhi's exam. Build: the generation as a big task, the inputs feed, the effect record.
## Children
m1 → T-4336  The inputs  (block 8a5879cc)
m2 → T-4337  A generation is a GIANT task  (block f87b8c28)
m3 → T-4338  Moons at scale  (block a4eb17a7)
m4 → T-4339  Depth  (block 5f4bad6c)
