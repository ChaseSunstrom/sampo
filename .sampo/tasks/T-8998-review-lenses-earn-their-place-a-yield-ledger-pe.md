---
id: T-8998
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T18:41:19Z
updated: 2026-12-04T00:56:49Z
asked: verbatim
inferred_deps: [T-8905, T-8913, T-8918]
inferred_why: T-8905: named in its request; T-8913: named in its request; T-8918: named in its request
builder: 2026-12-04T00:56:49Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Review lenses earn their place: a yield ledger per lens, a same-family check, and review…
## Raw request
> FEATURE: Review lenses earn their place: a yield ledger per lens, a same-family check, and review of sub-steps as they are committed
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: lanes.py delta re-review (about line 2851, T-6303); louhi.py (2286, 5106); lens yield exists only for brainstorm lenses (ideas.py 1228, 1260). Missing: (1) per review lens, tier and path class: how often its findings were real (kept by the judge and fixed) against dropped, and its cost; a lens that never pays on a class is skipped there and the skip is reported; (2) when the reviewer and the builder are the same model family, the review says so and the adversary lens moves to another family where one is available at equal or lower cost; (3) each committed sub-step is reviewed while the builder goes on, so findings arrive before the lane ends. Related: T-8905, T-8913, T-8918, T-6044.
> DONE-WHEN: lens yield is recorded and a lens that never pays on a class is skipped there :: python3 plugin/tests/run.py test_lanepilot -k lens_yield
> DONE-WHEN: a same-family review is flagged and its adversary lens moved :: python3 plugin/tests/run.py test_lanepilot -k same_family
> DONE-WHEN: a committed sub-step is reviewed before the lane ends :: python3 plugin/tests/run.py test_lanepilot -k substep_review
## Interpretation
Reading 1 (chosen): three review-quality levers in the lane pilot (plugin/lib/sampo/lanepilot.py, lanes.review_depth): (a) a per-lens yield ledger keyed by lens, process tier and path class (findings kept by the judge or fixed vs dropped or refuted, plus review cost), and a lens that never pays on a class after a minimum count is skipped there with the skip reported; (b) a same-family check: when the reviewer and builder model families match, the review records and prints it and the adversary lens moves to another family where one is available at equal or lower cost; (c) each committed sub-step (a builder commit while the lane runs) is reviewed in the background-free pilot path so findings land before the lane ends. Reading 2 (ruled out): a general multi-machine or organization federation of reviews, because the request text and its three DONE-WHEN lines name only the lens yield, same-family and sub-step review; the user's wider question about all features is answered by the sibling tasks of the same brainstorm (T-8905, T-8913, T-8918), not by widening this one.
## Assumptions (confidence)
## Acceptance criteria
- [ ] lens yield is recorded per lens, tier and path class, and a lens that never pays on a class is skipped there with the skip reported — verify with `python3 plugin/tests/run.py test_lanepilot -k lens_yield`
- [ ] a same-family review is flagged and its adversary lens moved to another family where one is available at equal or lower cost — verify with `python3 plugin/tests/run.py test_lanepilot -k same_family`
- [ ] a committed sub-step is reviewed before the lane ends — verify with `python3 plugin/tests/run.py test_lanepilot -k substep_review`
## Non-goals
## Approach (options → choice → why)
Option 1: a new module lensyield.py holding the ledger (append-only JSONL under the project state, one row per lens run: lens, ptier, path class, kept, dropped, cost), read by lanepilot.plan_for to drop a lens whose class record has at least N runs and zero kept findings; same-family via models._family on the reviewer and builder model ids with the adversary lens routed through an existing review_escalated style path; sub-step review via a pilot pass over commits seen since the last reviewed tip using the existing delta review (since=) path. likely outcome: all three DONE-WHEN pass with small, separate diffs, no new critical-path work because the ledger is read once per plan. Option 2: use-what-exists: extend the lens false-positive ledger of T-8457/T-8179 (lensledger.py, in an unmerged lane) and the finding events already logged by c.log_event; likely outcome: least new code but blocked until that lane merges, so the builder checks whether lensledger.py is on trunk first and extends it if so, else builds lensyield.py with the same row shape so the two merge. Option 3: do-less: only (a), skip (b) and (c); fails if the user wants all three DONE-WHEN criteria, which they do. Option 4: review every sub-step with all five lenses; fails if cost rises, since the request holds cost flat (sub-step review uses the intent and adversary lenses only, on haiku, and skips docs and tests-only commits). Choice 1 (70%): new small module, with Option 2 reuse when the ledger has landed; the three levers are independent so a builder can land them in three steps with their own tests.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Lens yield: add the ledger (lensyield.py, or extend lensledger.py if on trunk), record each lens run from lanepilot.review with its tier, path class, kept and dropped counts and cost, and make plan_for skip a lens with enough runs and no kept findings on that class, reporting the skip; tests named lens_yield in plugin/tests/test_lanepilot.py, written first and red  <- CURRENT
2. [ ] Same family: compare the reviewer's and builder's model family (models._family), record and print the match in the review, move the adversary lens to another available family at equal or lower cost, never onto a Claude model unless claude_bench is on; tests named same_family, red first
3. [ ] Sub-step review: while a lane runs, review each new builder commit (intent and adversary on haiku, docs and tests-only commits skipped) with the delta review path, so findings reach the builder before the lane ends and the final review reads only the unreviewed tail; tests named substep_review, red first. Then run the three -k criteria plus python3 plugin/tests/run.py test_lanepilot and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k lens_yield` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k lens_yield [ran] [world c30dcdb9a4] (2026-12-03T19:10:34Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k same_family` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k same_family [ran] [world c30dcdb9a4] (2026-12-03T19:10:34Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k substep_review` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k substep_review [ran] [world c30dcdb9a4] (2026-12-03T19:10:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k lens_yield` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k lens_yield [ran] [world c30dcdb9a4] (2026-12-04T00:56:29Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k same_family` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k same_family [ran] [world c30dcdb9a4] (2026-12-04T00:56:29Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k substep_review` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k substep_review [ran] [world c30dcdb9a4] (2026-12-04T00:56:29Z)
## Log
- 2026-11-30T18:41:19Z created
- 2026-12-04T00:56:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8998.builder.md
## Follow-ups captured
