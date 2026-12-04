---
id: T-4235
type: FEATURE
tier: GIANT
status: planned
priority: normal
scope: []
depends_on: [T-4323, T-4324, T-4325, T-4326]
source: user
created: 2026-11-11T10:28:16Z
updated: 2026-11-26T01:50:46Z
big_branch: big/T-4235
big_cut: 8bbc2c773aaad5bc92b7c65a7b1d3967c86ba4cf
batched_in: T-6728
---
# PROGRAMME 4 Work shaping: one request is one unit of work, sized and run as such
## Raw request
> PROGRAMME 4 Work shaping: one request is one unit of work, sized and run as such
## Interpretation
Reading 1 (taken): work is planned and carried as a few big tasks (XL, HUGE, GIANT) that hold their children, with every inbox and queue item placed in one, so one turn can carry far more. Reading 2 (ruled out): only raise the size limit of a task; ruled out because a big task with no checked plan is the old failure at a larger size.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the inbox and the standalone queue are folded: every item has a verdict and under 40 stand alone — verify with `sampo state --json`
## Non-goals
## Approach (options → choice → why)
1) Big tiers, then classification at capture, then the one-time fold; fails if: the fold mislabels, so every 'already built' needs a proof line and a sample is checked by a second reader.
2) Fold by hand; fails if: 640 items at a few minutes each.
3) use what exists: sampo big (part B's expand), Jeff, split, batch, the capture path, defer reviews; likely outcome: choice 1.
4) do less: only the tiers; fails if: the inbox keeps growing beside them.
Choice: 1 on 3 (80%).
## Risks and rollback
A fold can lose an item: an adopted or folded item keeps its id and text and is listed under its parent (never deleted). A wrong placement is one command to move. Each milestone lands as its own merges and is reverted the same way; a measure that moves the wrong way for two days running stops the programme at that milestone (sampo measure, exit 1) until the cause is named in its brief.
## Execution prompt
## Steps
1. [ ] big tiers land (T-4219)  <- CURRENT
2. [ ] every capture classified, tiered and placed at capture time (T-4105, T-4106)
3. [ ] the fold: inbox and queue into the programmes, each item with its verdict (T-4107)
4. [ ] day-time rhythm: nothing waits for a night run
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T10:28:16Z created
- 2026-11-11T16:55:35Z set tier=GIANT
- 2026-11-11T16:55:59Z big expand: made m1=T-4323, m2=T-4324, m3=T-4325, m4=T-4326
- 2026-11-26T01:50:46Z batched into T-6728
## Follow-ups captured
## Design
decision: every measure below is a number from the ledger, read by one verb: sampo measure NAME [--max N | --min N] [--window DAYS], exit 1 when the number misses; a milestone that adds a measure registers it there
decision: a milestone is a big task with its own full plan, written when it starts; open inbox and queue items are adopted as its children (sampo big adopt), never copied
decision: built means used: a milestone lands only when its capability has a caller on the default path
decision: a request becomes the right-sized unit without sorting by hand: a line on an open task, a task, or a big task with children
interface: sampo big (plan, check, expand, adopt, run, status) is the only way a big task gets children; a child carries meta parent and the parent's Children section names it
decision: the fold gives every inbox item and queued task one verdict: child of a milestone, a line on an open task, already built (with the proof), or dropped (with the reason); nothing is dropped silently and the user sees the list
decision: an item that fits no programme is the signal for a missing milestone, not for a new loose task
## Breakdown
[m1] The big tiers
tier: XL
outcome: XL, HUGE and GIANT tasks plan, expand, run in waves on an integration branch and close once (T-4219: T-4220 to T-4224), and an open task can be adopted as a child
covers: 1

[m2] Placed at capture
tier: XL
outcome: every capture is classified, tiered and placed (a line, a task, a child) at capture time by a local model, with the reason shown (T-4105, T-4106)
after: m1

[m3] The fold
tier: XL
outcome: the 570 inbox items and 70 queued tasks each have their verdict on one page, a second reader has checked a sample of the 'already built' ones, and under 40 tasks stand alone (T-4107)
after: m1

[m4] Day-time rhythm
tier: XL
outcome: nothing waits for a night run or a far defer date: deferred work is reviewed when its condition changes and the week's requests land in the week
after: m2
## Integration
criterion: every inbox and queue item has a verdict and under 40 tasks stand alone :: sampo measure standalone-open --max 40
covers: 1
## Build vs reuse
Reuse: briefs, batch, lanes, the train, the fold verdicts already read by two local models. Build: sampo big (plan, check, expand, adopt, fold), the branch per big task, one report per big task.
## Children
m1 → T-4323  The big tiers  (block bc0810bf)
m2 → T-4324  Placed at capture  (block de5cec12)
m3 → T-4325  The fold  (block 90f07c62)
m4 → T-4326  Day-time rhythm  (block b56d53dd)
