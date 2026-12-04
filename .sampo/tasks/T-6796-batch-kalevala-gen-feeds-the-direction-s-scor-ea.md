---
id: T-6796
type: FEATURE
tier: M
status: planned
priority: normal
scope: [docs/map/files-lib-2.md, plugin/lib/sampo/core.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/kalevala_giant.py, plugin/lib/sampo/kalevala_landed.py, plugin/lib/sampo/kalevala_review.py, plugin/tests/test_kalevala.py, plugin/tests/test_kalevala_depth_run.py, plugin/tests/test_kalevala_generation.py, plugin/tests/test_kalevala_giant_run.py, plugin/tests/test_kalevala_inputs.py, plugin/tests/test_kalevala_review.py]
depends_on: [T-3265, T-3843, T-3845, T-5005, T-5014, T-5018, T-5025, T-5037, T-5271, T-5314, T-5322, T-5336]
source: user
created: 2026-11-26T01:51:22Z
updated: 2026-11-26T01:51:22Z
asked: derived
batch: [T-5321, T-5324, T-5325, T-5326, T-5328, T-5329, T-5330, T-5338]
---
# Batch: Kalevala gen feeds the direction's scor…; Each generation snapshots every registe…; The generation's GIANT is ex…
## Raw request
> T-5321: Child direction-feed of T-4336 (The inputs): Kalevala gen feeds the direction's scorecard into the next generation's pack
> T-5324: Child measures-feed of T-4336 (The inputs): Each generation snapshots every registered sampo measure and records its change
> T-5325: Child c1 of T-4337 (A generation is a GIANT task): The generation's GIANT is expanded at gen and kept off the session queue
> T-5326: Child c2 of T-4337 (A generation is a GIANT task): The generation's review: what shipped and its misses
> T-5328: Child c5 of T-4337 (A generation is a GIANT task): Each kalevala step round closes or blocks the generation's milestones
> T-5329: Child c3 of T-4337 (A generation is a GIANT task): Select reviews, judges and closes the generation's GIANT
> T-5330: Child c6 of T-4337 (A generation is a GIANT task): The landed floor holds select, and a round selects the generation once nothing more can land
> T-5338: Child wire of T-4339 (Depth): Kalevala step runs the stack and reads the live setup
## Interpretation
Reading 1: do T-5321, T-5324, T-5325, T-5326, T-5328, T-5329, T-5330, T-5338 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6796. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5321: gen keeps scorecard.compute rows (name, value, bar, ok) under inputs.direction in the manifest and gen-N/setup.md; every tower pack names the measures past their bar and a long-horizon row that is not ahead, with no scenario id; select writes each input's before and after into select.md and lineage even when the held-out scorecard is unreadable; a scorecard that raises never stops a gen; the inputs are read before the project lock, so a compute stub that takes the project lock itself still reads — verify with `python3 plugin/tests/run.py test_kalevala_inputs`
- [ ] T-5324: gen keeps measure.summary of every name in measure.MEASURES over 7 days under inputs.measures and lists them in setup.md; select records each before and after; a measure that raises or has no row is kept as unread with its note; one whole-path test runs a stubbed scorecard, a graded long pair and a registered measure through gen and select — verify with `python3 plugin/tests/run.py test_kalevala_inputs`
- [ ] T-5325: gen expands its GIANT into one milestone per tower with tower, tower_run and driver meta, a second call makes none twice, sampo kalevala gen --json prints one JSON object, the GIANT's step names kalevala step and select, and core.order_queue and next_for offer neither the GIANT nor a milestone while another planned task stays offered — verify with `python3 plugin/tests/run.py test_kalevala_giant_run`
- [ ] T-5326: review lists the behaviour-changing closes since the gen opened, each milestone's status and the avoidable steers in the gen with their count, and write puts them in gen-N/review.md and the GIANT's Review section, with every model call patched to raise — verify with `python3 plugin/tests/run.py test_kalevala_review`
- [ ] T-5328: a step round with a fake runner closes the milestone whose tower graded a new exam run (a Log line naming the run and its closed count, a kalevala_milestone event, no task_done event), leaves one whose tower did not, blocks one whose tower is paused or stalled with the reason and returns it to planned once the tower runs again, retries expand for a GIANT with no milestones, and a dry run changes nothing — verify with `python3 plugin/tests/run.py test_kalevala_giant_run`
- [ ] T-5329: end to end on a temp project: gen, step rounds with a fake runner and graded exam lines, then select N writes the review, records the landed share on the gen record, one kalevala_landed event and the GIANT's Landed section, drops the open milestones with why and closes the GIANT; a select whose close was cut off finishes it on the next call; a gen with no giant closes nothing — verify with `python3 plugin/tests/run.py test_kalevala_generation`
- [ ] T-5330: select under LANDED_FLOOR with a milestone that can still land refuses, naming the share and those milestones, and writes nothing; it judges once they are blocked by a pause or a stall; a step round runs select N once no milestone can still land and logs a refusal on the round without failing it; the existing gen and select tests in test_kalevala still pass — verify with `nice -n 10 python3 plugin/tests/run.py test_kalevala_generation test_kalevala`
- [ ] T-5338: with no live setup step, share, the capabilities file and the stage commands are as today; with a live setup step runs at most its k towers, share(p) gives its fraction of the day cap, a tower capabilities.md holds its caps_max newest rows and the exam run command a blocked stage names carries --model with its stage model; at depth 3 step ticks the stack after its round, at depth 1 and 2 it never calls tick; status prints one line per level and the sessions and compactions the run went across; step --dry-run at depth 4 prints per level Claude spend, local GPU hours and wall time and writes nothing — verify with `python3 plugin/tests/run.py test_kalevala_depth_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5321: failing tests first in plugin/tests/test_kalevala_inputs.py on a temp state, scorecard.compute stubbed with a passing, a failing and an unread row, and one stub that takes the project lock  <- CURRENT
2. [ ] T-5321: extend _inputs, _inputs_text, _caps_text and _inputs_change in kalevala.py with the direction key, the change recorded per input; gen and select call _inputs before c.lock
3. [ ] T-5324: failing tests first in plugin/tests/test_kalevala_inputs.py, then the measures key in _inputs, _inputs_text and _inputs_change
4. [ ] T-5325: failing tests first in plugin/tests/test_kalevala_giant_run.py on a temp project with sealed towers and graded exam lines
5. [ ] T-5325: expand(p, n) in kalevala_giant.py; giant_task calls it after its own write with no lock held, logs an expand failure on the GIANT and still returns it; the GIANT's step text and the driver mark
6. [ ] T-5325: core.order_queue leaves a driver-marked brief out of its runnable list (one predicate beside batched)
7. [ ] T-5326: failing tests first in plugin/tests/test_kalevala_review.py over a seeded ledger and steers book in a temp state
8. [ ] T-5326: new module kalevala_review.py with review(p, n) and write(p, n, res), reading kalevala.registry and steermeter.rows; no fm shim (a new module has no old import path, and a shim needs its own MASTER.md bullet, which test_docs checks); one line in docs/map/files-lib-2.md under the fmkalevala entry
9. [ ] T-5328: failing tests first in plugin/tests/test_kalevala_giant_run.py
10. [ ] T-5328: advance(p, rows) in kalevala_giant.py; kalevala.step calls it at the end of a round that is not a dry run and returns what it changed
11. [ ] T-5329: failing tests first in plugin/tests/test_kalevala_generation.py
12. [ ] T-5329: close(p, n, res) in kalevala_landed.py; select calls kalevala_review.write before its own lock and close after it, both with no project lock held, and runs the close again for a judged gen whose GIANT is still open
13. [ ] T-5330: failing tests first in plugin/tests/test_kalevala_generation.py
14. [ ] T-5330: LANDED_FLOOR and the refusal in kalevala.select; kalevala.step runs select N for the newest unjudged gen once none of its milestones can still land
15. [ ] T-5330: the select tests in plugin/tests/test_kalevala.py grade their towers after gen (or step a round first), so the floor sees their milestones land
16. [ ] T-5338: tests first, then kalevala.py reads the live knobs: k in step, share(p), caps_max in the capabilities writer, the stage model on the exam run command
17. [ ] T-5338: step calls kalevala_stack.tick at depth 3 or more inside its deadline; status prints kalevala_journal.lines and across, step --dry-run prints the projection
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:22Z created
## Follow-ups captured
