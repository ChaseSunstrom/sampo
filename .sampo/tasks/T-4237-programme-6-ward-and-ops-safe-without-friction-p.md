---
id: T-4237
type: FEATURE
tier: GIANT
status: planned
priority: normal
scope: []
depends_on: [T-4332, T-4333, T-4334, T-4335]
source: user
created: 2026-11-11T10:28:23Z
updated: 2026-11-26T01:50:49Z
big_branch: big/T-4237
big_cut: 3331b32be420208b344fc9058f7c63b7c1e19bef
batched_in: T-6733
---
# PROGRAMME 6 Ward and ops: safe without friction, private, always current
## Raw request
> PROGRAMME 6 Ward and ops: safe without friction, private, always current
## Interpretation
Reading 1 (taken): the guard and the operations around it refuse what is dangerous and nothing else, measured by a refusal gauge, with inventories kept as tests and the boxes kept current without the user. Reading 2 (ruled out): loosen the guard where it annoys; ruled out because every loosening must keep its evasion tests red-proof.
## Assumptions (confidence)
## Acceptance criteria
- [ ] guard suites and the replay corpus stay green with the new inventories — verify with `python3 plugin/tests/run.py test_guard test_guard_evasions`
## Non-goals
## Approach (options → choice → why)
1) Fix each analysis at its source with table tests, plus structural inventories (options that run, places a private string could land); fails if: a fix reopens an evasion, so the evasion suites gate every change.
2) Per-project allow lists; fails if: every new project hits the same bugs.
3) use what exists: fmguard's tables and replay corpus, the privacy sweep, the profile, model pins and the probe; likely outcome: choice 1.
4) do less: only the mined batch; fails if: the next new option is missed again.
Choice: 1 on 3 (80%).
## Risks and rollback
A loosened analysis can reopen an evasion: each change lands with the pass shapes and the still-refused shapes in one table, and the evasion suites gate the merge. Guard changes need the user's yes at the self-change gate; none is bypassed. Each milestone lands as its own merges and is reverted the same way; a measure that moves the wrong way for two days running stops the programme at that milestone (sampo measure, exit 1) until the cause is named in its brief.
## Execution prompt
## Steps
1. [ ] the mined guard batch lands (T-4138, T-4143, T-4154, T-4155)  <- CURRENT
2. [ ] inventories as tests: options that run, state writes in tests, private strings
3. [ ] always current: models, installs, names (T-3854, T-3881)
4. [ ] ops: other boxes, disks, keys, pauses
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T10:28:23Z created
- 2026-11-11T16:55:37Z set tier=GIANT
- 2026-11-11T16:55:59Z big expand: made m1=T-4332, m2=T-4333, m3=T-4334, m4=T-4335
- 2026-11-26T01:50:49Z batched into T-6733
## Follow-ups captured
## Design
decision: every measure below is a number from the ledger, read by one verb: sampo measure NAME [--max N | --min N] [--window DAYS], exit 1 when the number misses; a milestone that adds a measure registers it there
decision: a milestone is a big task with its own full plan, written when it starts; open inbox and queue items are adopted as its children (sampo big adopt), never copied
decision: built means used: a milestone lands only when its capability has a caller on the default path
decision: the guard refuses what is dangerous and nothing else; a false refusal is fixed in the guard's analysis with a table test, never with an allow list or a looser rule
decision: hand-kept lists become inventories proved by tests: every sampo option whose value reaches a subprocess (T-4240), every place a test could write real state (T-4198), every place a private string could land
interface: fmguard's tables and replay corpus, cli.guard_stored (the run-time guard on every stored command), the privacy sweep, the machine-local profile
decision: nothing private leaves the machine: the user's domain, logins, addresses and keys never reach a repo file, a commit, a report or an outside request
## Breakdown
[m1] The mined guard batch
tier: XL
outcome: the false refusals mined from the other projects are fixed at their source and landed (T-4138 and T-4143 once the user grants the self-change gate; T-4154, T-4155)
covers: 1

[m2] Inventories as tests
tier: XL
outcome: a test finds every option that runs its value, every state write a test could make outside its sandbox and every private-string sink; a new one fails the build until the guard or the sweep covers it (T-4240, T-4198, T-4199, T-4203)

[m3] Always current
tier: XL
outcome: new model versions are picked up and re-pinned after a downgrade, installs keep sampo on PATH, and the old name is gone from folders and files (T-3854, T-3881)

[m4] Operations
tier: XL
outcome: the other boxes, their disks, keys and pauses are watched and repaired by Sampo itself, with every pause owned (T-4208, T-4209, T-4217, T-4218)
after: m2
## Integration
criterion: the guard suites and the replay corpus stay green with the inventories in :: python3 plugin/tests/run.py test_guard test_guard_evasions
criterion: refusals later allowed stay under one a day over a week :: sampo measure guard-false-refusals --max 1 --window 7
covers: 1
## Build vs reuse
Reuse: fmguard's splitter and trackers, the evasion and over-refusal suites, sampo doctor and recover. Build: the refusal gauge, inventories as tests, the update loop for the boxes.
## Children
m1 → T-4332  The mined guard batch  (block d5e64c3e)
m2 → T-4333  Inventories as tests  (block 99ec25b5)
m3 → T-4334  Always current  (block 4ed4d30e)
m4 → T-4335  Operations  (block dce7884c)
