---
id: T-4332
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-5285, T-5286, T-5287]
source: user
created: 2026-11-11T16:55:59Z
updated: 2026-11-26T01:50:49Z
parent: T-4237
big_branch: big/T-4332
big_cut: 3331b32be420208b344fc9058f7c63b7c1e19bef
batched_in: T-6733
---
# The mined guard batch
## Raw request
> Milestone m1 of T-4237 (PROGRAMME 6 Ward and ops: safe without friction, private, always current): The mined guard batch. Outcome: the false refusals mined from the other projects are fixed at their source and landed (T-4138 and T-4143 once the user grants the self-change gate; T-4154, T-4155)
## Interpretation
the false refusals mined from the other projects are fixed at their source and landed (T-4138 and T-4143 once the user grants the self-change gate; T-4154, T-4155)
This milestone is part of T-4237's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4332.
## Assumptions (confidence)
## Acceptance criteria
- [ ] guard suites and the replay corpus stay green with the new inventories — verify with `python3 plugin/tests/run.py test_guard test_guard_evasions`
- [ ] a refused call the same session rewrote and passed is recorded as one false refusal in any project, uncapped and without its command text, and sampo risk shows the count per rule — verify with `python3 plugin/tests/run.py test_false_refusals`
- [ ] sampo measure guard-false-refusals reads false refusals a day over a window across projects and exits 1 above --max — verify with `python3 plugin/tests/run.py test_measure_refusals`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4332, then sampo big check T-4332  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:59Z created
- 2026-11-19T05:23:38Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:13:29Z big expand: record=T-5285, gauge=T-5286, nominate=T-5287
- 2026-11-19T06:23:49Z expanded by the milestone planner workflow: record=T-5285 gauge=T-5286 nominate=T-5287; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:49Z batched into T-6733
## Follow-ups captured
## Design
note: outcome: the false refusals mined from the other projects are fixed at their source with table tests and landed, proved on the mined shapes, and kept low by a refusal gauge the programme reads (sampo measure guard-false-refusals, T-4237 Integration)
note: done and landed: T-4138 (write detector in plugin/lib/fmguard.py; test_guard_overrefusal NoTaskCase, InterpreterText, VisibleVariables; merge a6418a2bf)
note: done and landed: T-4143 (credentials guard; test_guard_overrefusal CredentialFalsePositives; merge b4be7d3bc)
note: done and landed: T-4154 with its batch T-4142, T-4144, T-4145, T-4146 (test_guard_pipes DataRead; test_guard_overrefusal TextWords, RunTextVar, RuleError; merge c30d469da)
note: done and landed: T-4155 with its batch T-4140, T-4148, T-4149, T-4150 (check and docs gates in other projects; merge ad45309d4)
note: relied on, not built yet: T-4152 (deferred to 2026-11-24 with a plan: the budget pace gate, short bounded waits and the piped gate, the three mined hook refusals left)
note: relied on, to adopt: T-4512 (captured: replay the JARVIS refusal shapes now that T-4138 and T-4143 landed). sampo big adopt is not in the trunk yet (T-4246 builds it in a lane): adopt it once that lands, never copy it
note: in flight: T-5005 (lane) builds sampo measure and its MEASURES registry; the gauge child waits on it
note: the same MEASURES change (an entry names its ledger kinds and its unit, not only median minutes) is planned in T-4326, T-4337, T-4338, T-4314 and T-4310 too: the first to land owns that shape and the gauge reuses it, never a second one
interface: risk.note_block and risk.forgive in plugin/lib/sampo/risk.py already decide that an allowed call is the rewrite of a refused one (T-3752, T-4742 pick and _rewrite); the record reuses that matching and never adds a second one
decision: a false refusal is a refused call the same session rewrote and passed within ten minutes, in any category but credentials and self-authorize, with no focus, grant or brief change between that could have lifted it
decision: each false refusal is one guard_false_refusal event (category, rule; never command text) in the project ledger, written before the half-cap that limits the point refund, so the count is uncapped; one pass settles one block whether or not its point comes back, so nothing counts twice
decision: the gauge reads every registered project ledger (c.all_projects, then c.ledger_events with its kinds index, which also reads the months tidy rolled into archive), never core.global_events: tidy rotates events.jsonl at 5 MB and keeps 3 (plugin/lib/sampo/tidy.py:23-25), and on 2026-11-18 three rotations fell in one day, so a 7-day window read there would see under two days and pass
decision: the refund rule is unchanged: guard_forgiven and the risk points keep their meaning; the new event only counts, and a kept block of a category that never spends never pushes a spending one out of the PENDING_KEEP window
interface: measure.MEASURES in plugin/lib/sampo/measure.py (T-5005) gains a per-day count entry; guard-false-refusals is the count in the window divided by its days, summed over every project, -p narrows it to one project, exit 1 above --max; the help for the name and for --max lives in the measure parser in plugin/lib/sampo/cli.py, so the gauge owns that file too
decision: sampo risk shows the week of false refusals per rule beside its blocks (risk.collisions)
decision: a rule with 3 or more false refusals in 7 days files one FIX in the Sampo project itself (c.foreman_home, as bench.capture_findings does), once per rule, marked confirm, naming the rule and its counts and never a command. It starts on the pass that records the third (forgive, after its event), detached as announce starts its notice (_spawn_tell), so no hook loads briefs. Not from announce: it returns unless the project is at full autonomy (risk.py:693) and runs on the block, before any rewrite is known. Not from the SessionStart collision line: that read is caches only (hooks.py:1151)
decision: no allow list and no looser rule: every fix stays a table test beside its still-refused twin, and the evasion suites gate every change (T-4237 decision); a nominated FIX waits for confirmation because a rewrite that passes can be the guard hint working as designed, not a false refusal
## Breakdown
[record] A refused call rewritten and passed is recorded as a false refusal
type: FEATURE
tier: M
files: plugin/lib/sampo/risk.py, plugin/tests/test_false_refusals.py
covers: 2
criterion: a block the same session rewrote and passed is one guard_false_refusal event in any category but credentials and self-authorize, also past the refund cap, counted once, never after a focus or grant lifted it, never with command text, the refund of a spending block unchanged, and sampo risk shows the week per rule :: python3 plugin/tests/run.py test_false_refusals
step: note_block keeps every category but credentials and self-authorize, with the focus and grants at block time, and a non-spending block never pushes a spending one out of the PENDING_KEEP window
step: forgive logs guard_false_refusal (category, rule) to the project ledger on each match, before the half-cap refund check, and settles the entry once whether or not the point comes back
step: collisions and sampo risk show the week of false refusals per rule beside its blocks

[nominate] A rule with 3 false refusals in 7 days files one FIX in the Sampo project
type: FEATURE
tier: S
files: plugin/lib/sampo/risk.py, plugin/tests/test_refusal_nominate.py
after: record
criterion: the pass that records the third guard_false_refusal of one rule in 7 days files one FIX in the Sampo project naming the rule and its counts, never a command, marked confirm, once per rule however many passes and sessions follow, none at 2, and the hook path loads no briefs :: python3 plugin/tests/run.py test_refusal_nominate
step: forgive, after its event, counts that rule in 7 days with the ledger kinds index; at 3 with the rule absent from a marker in the project risk folder it marks the rule and starts the capture detached as announce starts its notice
step: the detached capture files through eco.capture_once into the c.foreman_home project, keyed by the rule, source self, confirm set

[gauge] sampo measure guard-false-refusals: false refusals a day
type: FEATURE
tier: M
files: plugin/lib/sampo/measure.py, plugin/lib/sampo/cli.py, plugin/tests/test_measure_refusals.py
covers: 3
criterion: sampo measure guard-false-refusals prints the false refusals a day over --window summed from every registered project ledger (with -p one project), counts a month tidy rolled into archive, reads 0 with none, and exits 1 above --max while accept-to-live keeps its output :: python3 plugin/tests/run.py test_measure_refusals
step: a MEASURES entry names its unit and its ledger kinds (the shape a sibling milestone landed first, if one did); the per-day count reads guard_false_refusal events with c.ledger_events over c.all_projects, or the -p project only
step: the unknown-name error and the measure parser help in cli.py name the new measure and give --max in that measure unit; the median-minutes measures are unchanged
## Integration
criterion: the guard suites, the over-refusal tables and the replay corpus stay green with every child in :: python3 plugin/tests/run.py test_guard test_guard_evasions test_guard_overrefusal test_guard_pipes test_guard_cases
criterion: the record, sampo risk, the nomination and the gauge agree on the same false refusals, and the refund of a spending block is unchanged :: python3 plugin/tests/run.py test_false_refusals test_refusal_nominate test_measure_refusals test_risk test_risk_collisions
covers: 1
## Children
record → T-5285  A refused call rewritten and passed is recorded as a false …  (block 77d3941c)
gauge → T-5286  sampo measure guard-false-refusals: false refusals a day  (block 0842b753)
nominate → T-5287  A rule with 3 false refusals in 7 days files one FIX in the…  (block a607509f)
