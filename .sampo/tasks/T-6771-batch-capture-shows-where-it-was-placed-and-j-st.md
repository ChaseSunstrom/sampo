---
id: T-6771
type: FEATURE
tier: M
status: planned
priority: normal
scope: [docs/placement.md, docs/steward.md, plugin/lib/fmsteward_head.py, plugin/lib/fmsteward_triage.py, plugin/lib/sampo/find.py, plugin/lib/sampo/steward_head.py, plugin/lib/sampo/steward_triage.py, plugin/tests/test_placed_at_capture.py, plugin/tests/test_steward_head.py, plugin/tests/test_steward_triage.py, plugin/tests/test_steward_whole.py, plugin/tests/test_yardstick_whole.py]
depends_on: [T-4246, T-5005, T-5009, T-5011, T-5012, T-5015, T-5019, T-5121, T-5125, T-5127, T-5128, T-5129, T-5204, T-5206, T-5248, T-5250]
source: user
created: 2026-11-26T01:51:09Z
updated: 2026-11-26T01:51:09Z
asked: derived
batch: [T-5021, T-5120, T-5122, T-5130, T-5207, T-5251, T-6458]
---
# Batch: Capture shows where it was placed and j…; Steward head kit: one shared feature st…; Steward triage: the lead hea…
## Raw request
> T-5021: Capture shows where it was placed and joins a small ask onto its task as a step (slice of T-4324)
> T-5120: Child head of T-4315 (The steward): Steward head kit: one shared feature step and an abstaining head for any decision
> T-5122: Child triage of T-4315 (The steward): Steward triage: the lead head says real or noise for each ranked find lead
> T-5130: Child whole of T-4315 (The steward): Steward docs and the whole-steward test
> T-5207: Child c5 of T-4314 (The yardstick): End to end from the pinned set to the measure
> T-5251: Child whole of T-4324 (Placed at capture): Placed at capture end to end, documented
> T-6458: FEATURE: wire capclass.classify into cmd_capture (T-4324 child): the tag, then type and tier, one shadow row per use with the capture's task id
## Interpretation
Reading 1: do T-5021, T-5120, T-5122, T-5130, T-5207, T-5251, T-6458 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6771. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5021: a capture prints its placement line with the reason, and a join verdict adds a step on the target with a log line on both briefs — verify with `python3 plugin/tests/run.py test_capture_place`
- [ ] T-5120: a head trained on planted text and label rows beats the majority rule on held-out rows, abstains under its bar, round-trips its weights, and answers under 5 ms p50 scaled by cpu_scale — verify with `python3 plugin/tests/run.py test_steward_head`
- [ ] T-5122: trained on planted finder outcomes the triage head separates real leads from noise better than the finder-precision rule on held-out rows, and sampo find --rank records its answer in the lead-triage shadow row without dropping or hiding any lead while in shadow; live (steward-lead-triage), a noise call over the bar holds the lead back and lists it last as a muted finder's, never drops it — verify with `python3 plugin/tests/run.py test_steward_triage`
- [ ] T-5130: docs/steward.md names every steward sub, head and measure (checked against steward.subs(), HEADS and MEASURES), and on a planted project train, exam, decide, audit prep, find --rank and status work end to end with each head under its ms bound — verify with `python3 plugin/tests/run.py test_steward_whole`
- [ ] T-5207: from fixture rows for both arms on three suites, pin, a run on each arm with fake runners, the recorded row and sampo measure give yardstick-suites 3 and a yardstick-gap equal to the paired fixture gap — verify with `python3 plugin/tests/run.py test_yardstick_whole`
- [ ] T-5251: on one planted project five captures land as new, join, merge (with --anyway), duplicate and child, each with type, tier, backend, probability and reason on reply, brief and event; with a stub backend made live by placebench.adopt the model answers and its name shows; with the backend down the rule answers; docs/placement.md names every verdict, every record field and how a use goes live — verify with `python3 plugin/tests/run.py test_placed_at_capture`
- [ ] T-6458: Wire capclass.classify into cmd_capture (T-4324 child): the tag, then type and tier, one… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5021: wire place.place_capture into cli.cmd_capture for user captures, test in plugin/tests/test_capture_place.py  <- CURRENT
2. [ ] T-5120: plugin/lib/sampo/steward_head.py: train(rows, classes), predict(model, text, bar), evaluate(rows) time split against the majority rule, save and load under research/models/steward/USE.json, the HEADS registry, run(p, args) listing HEADS; features and the smoothed naive Bayes come from steward.features and steward._bayes
3. [ ] T-5120: plugin/tests/test_steward_head.py: planted rows, abstain bar, weight round trip, empty rows, millisecond bound
4. [ ] T-5122: plugin/lib/sampo/steward_triage.py: the lead-triage head over the lead text (kind, file, symbol, says), trained from steward_labels; judge(p, lead) -> real or noise with p; run(p, args) judges one lead text
5. [ ] T-5122: plugin/lib/sampo/find.py: the rank pass beside models.shadow lead-triage asks steward_triage.judge; holds a lead only when models.live(p, steward-lead-triage)
6. [ ] T-5130: docs/steward.md: what each head decides, its labels, how it trains, cold start, how a head goes live, the verbs and measures
7. [ ] T-5130: plugin/tests/test_steward_whole.py: one planted project through every head and the docs inventory check
8. [ ] T-5207: write test_yardstick_whole on a temp state dir: pin, run local and claude through the bench verb with fake runners, then sampo measure on the recorded row
9. [ ] T-5251: plugin/tests/test_placed_at_capture.py: the five placements, a live and a down backend, the docs check
10. [ ] T-5251: docs/placement.md: the verdicts, the placement record, the live rule, how to move a placement
11. [ ] T-6458: Wire capclass.classify into cmd_capture (T-4324 child): the tag, then type and tier, one…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:09Z created
## Follow-ups captured
