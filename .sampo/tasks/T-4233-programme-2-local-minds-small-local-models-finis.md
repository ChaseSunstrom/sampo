---
id: T-4233
type: FEATURE
tier: GIANT
status: planned
priority: normal
scope: []
depends_on: [T-4313, T-4314, T-4315, T-4316, T-4317, T-4318]
source: user
created: 2026-11-11T10:28:09Z
updated: 2026-11-26T01:50:47Z
big_branch: big/T-4233
big_cut: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
batched_in: T-6730
---
# PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)
## Raw request
> PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)
## Interpretation
Reading 1 (taken): 'that AI architecture' is a reasoning layer, a steward of small models and a council built around local models so that they finish real tasks alone, with native thinking off by default if the measured arms say so. Reading 2 (ruled out): a prompt library for the local models; ruled out because 29 of 30 runs failed on loop faults (budget, turns, verification), not on wording.
## Assumptions (confidence)
## Acceptance criteria
- [ ] local models finish at least 3 of the 5 measured tasks with no Claude call — verify with `python3 ~/.cache/claude-ops/scripts/local_score.py`
## Non-goals
## Approach (options → choice → why)
1) M1 first (it decides whether anything else is worth running on local models), M5 beside it, then M2, M4, M3, M6; fails if: M1 stalls on the model's ceiling, so each week's failures are sorted into loop faults (fixed here) and model faults (routed around: a bigger local model, or Haiku for that step, measured).
2) Train one custom model to do everything; fails if: it cannot write code at this size, and training before the loop works trains on failures.
3) use what exists: smith.py's reason arms and state note, profiles, complete_retrying, the cards library, Jeff and its LoRA trainer, the steer meter's rows as labels, the bus; likely outcome: choice 1.
4) do less: only flip the default to thinking off; fails if: the runs then die at the next fault (the explore loop), as the logs already show.
Choice: 1 on 3 (75%).
## Risks and rollback
A wrong default arm makes every local run worse: the default changes only from paired rows on the same tasks, and the old arm stays one flag away. A steward that misroutes costs a retry, never a wrong merge (its picks are checked by the same gates). Each milestone lands as its own merges and is reverted the same way; a measure that moves the wrong way for two days running stops the programme at that milestone (sampo measure, exit 1) until the cause is named in its brief.
## Execution prompt
## Steps
1. [ ] M1 the reasoning layer as the default; explore budget; forced test and edit moves; 3 of 5 tasks finished alone  <- CURRENT
2. [ ] M5 the yardstick: local vs Claude on the same tasks
3. [ ] M2 the steward: tiny models for every non-coding decision
4. [ ] M4 hands: calling cards, skills, purpose routing, verifier-guided search
5. [ ] M3 the council: mutual checks, orchestrators of orchestrators, agent messages
6. [ ] M6 smaller and as able: distillation and compression, time-boxed
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T10:28:09Z created
- 2026-11-11T16:55:32Z set tier=GIANT
- 2026-11-11T16:55:58Z big expand: made m1=T-4313, m2=T-4314, m3=T-4315, m4=T-4316, m5=T-4317, m6=T-4318
- 2026-11-26T01:50:47Z batched into T-6730
## Follow-ups captured
## Design
decision: every measure below is a number from the ledger, read by one verb: sampo measure NAME [--max N | --min N] [--window DAYS], exit 1 when the number misses; a milestone that adds a measure registers it there
decision: a milestone is a big task with its own full plan, written when it starts; open inbox and queue items are adopted as its children (sampo big adopt), never copied
decision: built means used: a milestone lands only when its capability has a caller on the default path
decision: the architecture is three layers that check each other: a reasoning layer that replaces a model's native thinking (compact state between turns, a deliberate turn only on low confidence or a failed check), a steward of tiny models for every decision that is not writing code, and a council where a small and a big model check each other at the plan, the claim of done and any destructive or outward step
interface: smith.py's reason arms (plain, off, state, native, budget, bias, schema); the default arm is set from measured rows, never assumed
interface: local-runs rows (task, model+arm, seconds, criteria passed, commits, calls, stop reason) are the yardstick's raw data; the bench replays the same tasks on Claude through Sampo
decision: every failed run is sorted into a loop fault (fixed in Sampo) or a model fault (routed: a bigger local model, or Haiku for that step, measured)
decision: the steward is trained on this machine from Sampo's own history; a new project works from the shared model plus rules and adapts from its first tasks
## Breakdown
[m1] The reasoning layer is the default and it works
tier: XL
outcome: local models finish 3 of the 5 measured tasks alone; the default arm comes from the A/B; the explore budget counts read-only runs and then forces 'run the test', then 'edit the source' (T-4206); one carry-on when turns run out; every stop reason seen has a fix
covers: 1

[m2] The yardstick
tier: XL
outcome: one bench runs the same tasks on local models and on Claude through Sampo (this project's closed tasks replayed, SWE-bench and Terminal-Bench slices); the gap per task kind is the number every other milestone moves

[m3] The steward
tier: HUGE
outcome: Sampo's own tiny models (milliseconds, CPU) classify, tier, fold, dedupe, triage, pick the gate and watch the event stream for stalls; trained here; a new project works at once
after: m2

[m4] Hands
tier: HUGE
outcome: verified calling cards and skills any model calls by name, purpose routing per model card, verifier-guided search, art cards; a small model with the cards matches the yardstick's Claude row on the carded task kinds
after: m1, m2

[m5] The council
tier: XL
outcome: a small and a big model check each other at the plan, the claim of done and each destructive or outward step, with a disagreement rule that decides who is asked next; orchestrators hand work to orchestrators; agents message each other with read receipts
after: m1

[m6] Smaller and as able
tier: XL
outcome: a time-boxed research milestone reports numbers: a Smith actor distilled from verified runs, the best model this machine can serve, compression experiments
after: m2, m4
## Integration
criterion: local models finish at least 3 of the 5 measured tasks with no Claude call :: python3 ~/.cache/claude-ops/scripts/local_score.py
covers: 1
## Build vs reuse
Reuse: smith.py's arms and budget, the exam, local-runs rows, the calling cards, the model profiles. Build: the reasoning state, the steward's training from Sampo's history, the council. Fine-tuning frameworks are reused as tools (unsloth or the trainer already on the model server) where a steward model is trained; no agent framework: the loop is Sampo's own.
## Children
m1 → T-4313  The reasoning layer is the default and it works  (block 767d14da)
m2 → T-4314  The yardstick  (block 619b9ced)
m3 → T-4315  The steward  (block 4ba4300d)
m4 → T-4316  Hands  (block 39c4ae03)
m5 → T-4317  The council  (block 675ececa)
m6 → T-4318  Smaller and as able  (block 6e4c676b)
