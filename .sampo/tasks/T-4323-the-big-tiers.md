---
id: T-4323
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-5242, T-5243, T-5244]
source: user
created: 2026-11-11T16:55:58Z
updated: 2026-11-26T01:50:46Z
parent: T-4235
inferred_deps: [T-4219, T-4224]
inferred_why: T-4219: named in its request; T-4224: named in its request
batched_in: T-6728
---
# The big tiers
## Raw request
> Milestone m1 of T-4235 (PROGRAMME 4 Work shaping: one request is one unit of work, sized and run as such): The big tiers. Outcome: XL, HUGE and GIANT tasks plan, expand, run in waves on an integration branch and close once (T-4219: T-4220 to T-4224), and an open task can be adopted as a child
## Interpretation
XL, HUGE and GIANT tasks plan, expand, run in waves on an integration branch and close once (T-4219: T-4220 to T-4224), and an open task can be adopted as a child
This milestone is part of T-4235's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4323.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the inbox and the standalone queue are folded: every item has a verdict and under 40 stand alone — verify with `sampo state --json`
- [ ] XL, HUGE and GIANT tasks plan, check, expand and run in waves on an integration branch, with one turn and one report (T-4220 to T-4223) — verify with `python3 plugin/tests/run.py test_big_tiers test_big_plan test_big_run test_big_turn`
- [ ] a wave's children land on the integration branch by one train, one audit brief reviews the wave, and a big task closes once as one merge on the build branch (T-4224: T-5007, T-5008, T-5010) — verify with `python3 plugin/tests/run.py test_big_land_train test_big_review test_big_close`
- [ ] an open task can be adopted as a child, and an inbox item folded into a big task is never lost (T-4246) — verify with `python3 plugin/tests/run.py test_big_adopt`
- [ ] a GIANT's milestone closes once as one merge on the build branch, and the GIANT's wave names each milestone by what it needs next (plan, its own wave, close) — verify with `python3 plugin/tests/run.py test_big_giant_wave test_big_milestone_close`
- [ ] a GIANT closes once, with no merge of its own, when every milestone is closed and its Integration criteria pass — verify with `python3 plugin/tests/run.py test_big_giant_close`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4323, then sampo big check T-4323  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:58Z created
- 2026-11-18T20:57:29Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-18T20:59:42Z slice: T-4246 (adopt and fold) is the remaining gap; T-4220..4224 built (big.py, bigview.py)
- 2026-11-19T05:17:38Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:12:56Z big expand: c1=T-5242, c2=T-5243, c3=T-5244
- 2026-11-19T06:23:24Z expanded by the milestone planner workflow: c1=T-5242 c2=T-5243 c3=T-5244; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:46Z batched into T-6728
## Follow-ups captured
## Design
note: done means every big tier runs end to end through sampo big alone: plan, check, expand, run in waves on big/ID, land by train, review, close once, adopt and fold, and a GIANT (a programme) whose milestones each land once and which then closes once.
relies on: T-4220 (done) the tiers from one constant: big.big_tiers, big.is_big in plugin/lib/sampo/big.py
relies on: T-4221 (done) plan, check, expand: big.task_plan, task_check, task_expand; core.plan_gaps asks big.gate_gaps (core.py:6221) and next asks big.next_line (core.py:6313)
relies on: T-4222 (done) the integration branch and the wave: big.anchor, big.branch (big.py:649), big.unmet, big.task_run; a child lane is cut from big/PARENT (lanes.py:2734-2786); sampo next gives the wave (core.py:7802)
relies on: T-4223 (done) one turn and one report: the stop hold, sampo big status, estimate and report (plugin/lib/sampo/bigview.py)
relies on: T-4224 (planned umbrella) through its slices, each in a lane: T-5007 children land on big/PARENT by one train (test_big_land_train), T-5008 sampo big review (test_big_review), T-5010 sampo big close, staged, one merge on the build branch (test_big_close)
relies on: T-4246 (in a lane) sampo big adopt and sampo big fold (big.task_adopt, big.task_fold, test_big_adopt)
note: the gap is the GIANT. T-5010 refuses to close a milestone (it lands on big/GIANT, which sampo big close does not do yet: its test_refuse_a_milestone_of_another_big_task); a GIANT cannot close once; and a GIANT wave tells to plan a milestone that is expanded or whose children are all in (big.py _hand_out and wave_line read it as ready once its own children close).
decision: a GIANT holds no code of its own: each milestone lands on the build branch as one merge made by sampo big close MILESTONE, so it is live and measured as it lands (the programmes say each milestone lands as its own merges and is reverted the same way)
decision: after a milestone merge, big/GIANT is fast-forwarded to the build head when it is an ancestor of it (update-ref with its old tip); otherwise the move is refused with the reason and the milestone landing stands. So the next milestone is cut from a tip that holds it, and big.unmet and big._landed see it landed with no change to them
decision: a GIANT closes once with sampo big close GIANT: refused while a milestone is open or its merge is not on the build branch; then its Integration criteria run on the build head; no merge commit and no second full gate (each milestone close ran them); one big_close ledger event; then sampo finish
decision: the GIANT wave names each milestone by its need: plan (no Children section), its own wave (expanded, a child open), close (every child in); a milestone is never shown as waiting on its own children
interface: big.giant_of(p, b) -> the GIANT task whose milestone b is, or None (anchor(p, b) when that tier is GIANT); every GIANT branch in wave, close and run goes through it
interface: big.milestone_need(p, kid) -> plan, wave or close, for a milestone of a GIANT
interface: big.task_close keeps T-5010 stages and refusals for a top-level big task unchanged; only the refusal of a GIANT's milestone is replaced: a big task whose nearest big ancestor is not a GIANT is still refused (test_big_close test_refuse_a_milestone_of_another_big_task stays green)
decision: the big/GIANT fast-forward also runs on T-5010's already-merged path, so a re-run after a crash between the merge and the move finishes it; a refused move names sampo big sync GIANT as the way on (it merges the build head into big/GIANT, so a sibling then counts the milestone landed)
decision: the GIANT path in task_close comes before T-5010's already-merged check, which would otherwise refuse big/GIANT sitting on the build branch with no Merge commit of the GIANT as moved there by hand
decision: rejected, strict nesting (a milestone merges into big/GIANT and the GIANT lands once at the end): a programme runs for weeks and its measures read live use, so nothing would be measured until the whole programme closed
decision: rejected, never cutting big/GIANT (milestones cut from the build head): it changes the tested C1 cut (test_big_run test_branch_of_a_milestone_is_cut_from_the_giants_branch) and every lane anchor for no gain once big/GIANT follows the build head
note: criterion 1 is the programme criterion, inherited through the m1 block covers: 1. This milestone gives its means (the T-4246 fold); the count is the fold milestone T-4325, which comes after this one, so checking the count here would hold m1 until m3 and m3 waits on m1.
note: the milestone wave bug, grounded: task_expand adds each child to its parent's depends_on (big.py _write_children, line 472), so in the GIANT's wave_state an expanded milestone waits on its own children through unmet, then reads as ready once they close, and wave_line (big.py:1022) and _hand_out say plan for every ready milestone
note: lanes: every child edits plugin/lib/sampo/big.py, which the lanes of T-4246 (about 420 lines, the Children record that kids_of reads) and T-5010 (about 300 lines, task_close) rewrite, so each child waits on both landing (external deps); c3 also edits the fmbig line of MASTER.md, which T-5007 and T-5008 change too, so it waits on those as well. T-4246 and T-5010 overlap each other (sampo lane list): merge one first
note: T-4224's own criteria name test_big_land, a module no lane makes (its slices test test_big_land_train, test_big_review, test_big_close); this milestone verifies through the slices' modules
## Breakdown
[c1] A GIANT wave names each milestone by what it needs next
type: FEATURE
tier: M
files: plugin/lib/sampo/big.py, plugin/tests/test_big_giant_wave.py
covers: 5
criterion: on a GIANT, sampo big run and the next line say plan for a milestone with no Children, its own wave for an expanded one with a child open (never waiting on its own children), and close for one whose children are all in :: python3 plugin/tests/run.py test_big_giant_wave
step: add big.giant_of and big.milestone_need, and use them in wave_state (a milestone's own children are not counted as what it waits on), the GIANT branch of _hand_out and wave_line
step: test the three needs on a GIANT with three milestones, and that an XL or HUGE task wave is unchanged

[c2] A milestone closes once as one merge on the build branch
type: FEATURE
tier: M
files: plugin/lib/sampo/big.py, plugin/tests/test_big_milestone_close.py
after: c1
covers: 5
criterion: sampo big close on a milestone of a GIANT lands it as one merge on the build branch through the T-5010 stages, then fast-forwards big/GIANT to the build head, also on a re-run after the merge; a big/GIANT with commits of its own is named with sampo big sync as the way on and left as it was; a sibling milestone after it then counts it landed; a big task under a big ancestor that is not a GIANT is still refused :: python3 plugin/tests/run.py test_big_milestone_close test_big_close
step: replace the refusal of a GIANT's milestone in task_close (through big.giant_of) with the top-level path plus the big/GIANT fast-forward (update-ref with the old tip; skipped when big/GIANT was never cut), on both the merge and the already-merged path
step: test the merge, the fast-forward, the refused move and its message, the sibling counted landed, a re-run after a crash between the merge and the move, and a second run changing nothing

[c3] A GIANT closes once with no merge of its own
type: FEATURE
tier: M
files: plugin/lib/sampo/big.py, plugin/tests/test_big_giant_close.py, MASTER.md
after: c2
covers: 6
criterion: sampo big close on a GIANT refuses while a milestone is open or its merge is not on the build branch, runs its Integration criteria on the build head, makes no merge commit and runs no full gate, is not refused as moved there by hand when big/GIANT sits on the build branch, writes one big_close event, and a red criterion changes nothing :: python3 plugin/tests/run.py test_big_giant_close test_big_close
step: add the GIANT path to task_close, before the already-merged check: no merge stage and no second full gate, a milestone counted in when its merge is on the build branch
step: test an open milestone, a milestone done but not merged, a red criterion, a green close with big/GIANT on the build head, and a second run
step: MASTER.md's fmbig line says a milestone of a GIANT lands on the build branch and a GIANT closes with no merge of its own
## Integration
criterion: every big-tier suite passes together on the merged tree: tiers, plan, run, turn, land by train, review, close, adopt and fold, the GIANT wave, the milestone close and the GIANT close :: python3 plugin/tests/run.py test_big_tiers test_big_plan test_big_run test_big_turn test_big_land_train test_big_review test_big_close test_big_adopt test_big_giant_wave test_big_milestone_close test_big_giant_close
covers: 2, 3, 4
criterion: an inbox item folds into a big task and is never lost, the means of criterion 1 (its count is the fold milestone T-4325) :: python3 plugin/tests/run.py test_big_adopt -k fold
covers: 1
criterion: the train, lane and hook suites stay green with children landing on big branches :: python3 plugin/tests/run.py test_train test_lanes test_hooks
## Children
c1 → T-5242  A GIANT wave names each milestone by what it needs next  (block 50160fb3)
c2 → T-5243  A milestone closes once as one merge on the build branch  (block 635f010d)
c3 → T-5244  A GIANT closes once with no merge of its own  (block db3a1180)
