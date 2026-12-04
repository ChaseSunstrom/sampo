---
id: T-4234
type: FEATURE
tier: GIANT
status: planned
priority: normal
scope: []
depends_on: [T-4319, T-4320, T-4321, T-4322]
source: user
created: 2026-11-11T10:28:12Z
updated: 2026-11-26T01:50:48Z
big_branch: big/T-4234
big_cut: 8bbc2c773aaad5bc92b7c65a7b1d3967c86ba4cf
batched_in: T-6731
---
# PROGRAMME 3 Foresight: the user never has to say it
## Raw request
> PROGRAMME 3 Foresight: the user never has to say it
## Interpretation
Reading 1 (taken): 'see every possibility' and 'I shouldn't even need to send this message' mean each steer is predicted before it is sent: holds on the stop, a prediction scored against what the user then said, and nothing left waiting unseen. Reading 2 (ruled out): a longer rules file; ruled out because the same steers recur with the rule already written (exists is not used).
## Assumptions (confidence)
## Acceptance criteria
- [ ] avoidable steers per day fall week over week on the steer meter — verify with `sampo steers --json`
## Non-goals
## Approach (options → choice → why)
1) Predict, probe, act, score on the concerns ledger, plus the structural holds; fails if: predictions are generic, so each must name a probe from a closed set or it can only capture.
2) A longer rule file; fails if: rules lose to the agent's focus, as the history shows.
3) use what exists: steermeter, concerns, foresight.local_predict, selfcheck's probes, the drive's Stop-hook continuation; likely outcome: choice 1.
4) do less: only the hold; fails if: the user still types the first report.
Choice: 1 on 3 (75%).
## Risks and rollback
A hold that fires wrongly keeps a session from stopping: every hold has a cap and a reason line, and the gauge of false holds is read weekly. Predictions cost model calls: local models make them. Each milestone lands as its own merges and is reverted the same way; a measure that moves the wrong way for two days running stops the programme at that milestone (sampo measure, exit 1) until the cause is named in its brief.
## Execution prompt
## Steps
1. [ ] the stop hold lands (T-4202)  <- CURRENT
2. [ ] predict, probe, act, score (T-4185)
3. [ ] a repeat means a wrong cause model (T-4189); T-4191 to T-4193
4. [ ] stalls, blocked work and stuck builders noticed and acted on (T-3303, T-4226)
5. [ ] built means used: every capability has a default-path caller
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T10:28:12Z created
- 2026-11-11T16:55:34Z set tier=GIANT
- 2026-11-11T16:55:58Z big expand: made m1=T-4319, m3=T-4320, m2=T-4321, m4=T-4322
- 2026-11-26T01:50:48Z batched into T-6731
## Follow-ups captured
## Design
decision: every measure below is a number from the ledger, read by one verb: sampo measure NAME [--max N | --min N] [--window DAYS], exit 1 when the number misses; a milestone that adds a measure registers it there
decision: a milestone is a big task with its own full plan, written when it starts; open inbox and queue items are adopted as its children (sampo big adopt), never copied
decision: built means used: a milestone lands only when its capability has a caller on the default path
decision: Sampo holds the user's side of the state: each concern they voiced, whether it was shown with a proof, and the next thing they would say; more rules in the prompt are not a fix (every repeated steer came after a rule existed)
interface: the concerns ledger (sampo concerns), the steer meter (sampo steers), the stop hook's continuation and selfcheck's probes are the only places a prediction is stored, checked and acted on
decision: a prediction must name a probe from a closed set or it can only capture; a second report of one concern means the cause model is wrong and reopens the diagnosis
decision: analyses reason with a model, never with pattern labels; a cause is stated as the missed thought, general and cheap to check
## Breakdown
[m1] The holds
tier: XL
outcome: a session cannot stop on an unanswered concern (T-4202), a repeated report reopens the cause (T-4189), and T-4191 to T-4193 are in
covers: 1

[m2] Predict, probe, act, score
tier: XL
outcome: before each stop Sampo predicts the user's next steer, runs its probe, acts on a hit and scores the prediction against what the user then says (T-4185)
after: m1

[m3] Nothing sits
tier: XL
outcome: a stalled lane, blocked work, a builder stuck in one call and a wait past 1.5 times its typical length are each noticed and acted on within minutes, on any box (T-3303, T-4226, T-4195)

[m4] Built means used, done means seen
tier: XL
outcome: a check lists every shipped capability with no caller on the default path, and a task whose result the user would look for is done only when it shows on the real surface
after: m1
## Integration
criterion: avoidable steers per day fall to under one over a week, on the steer meter :: sampo measure avoidable-steers --max 1 --window 7
covers: 1
## Build vs reuse
Reuse: the concerns ledger, the Stop hook, friction, the steer meter, sampo decide. Build: the predict-probe-score loop and its gauge. Nothing outside does this for a user's own steering history.
## Children
m1 → T-4319  The holds  (block 8ee1964d)
m3 → T-4320  Nothing sits  (block 294f9cca)
m2 → T-4321  Predict, probe, act, score  (block f29654b9)
m4 → T-4322  Built means used, done means seen  (block 81d1e299)
