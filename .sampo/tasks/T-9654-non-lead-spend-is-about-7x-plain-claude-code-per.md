---
id: T-9654
type: PERFORMANCE
tier: L
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T19:48:10Z
updated: 2026-12-03T18:35:54Z
asked: derived
---
# Non-lead spend is about 7x plain Claude Code per landed lane (2026-12-01, last 24 h,…
## Raw request
> PERF: non-lead spend is about 7x plain Claude Code per landed lane (2026-12-01, last 24 h, from every transcript): runner headless lanes USD 221 for 117 lanes worked (mean USD 1.89, top USD 5.80; Haiku 153, Sonnet 68) against USD 0.93 native; reviewers inside lanes USD 42 across 112 fm-reviewer agents at about 48k context, about 2 per landed lane. Profile the three costliest runner lanes (calls, context per call, cache misses, Sonnet escalations), cut the biggest driver, and hold reviews to one agent per lane tip unless the diff is security or L tier. Measure before and after with the same tally.
## Interpretation
Reading 1 (chosen): the pilot's headless reviewers cost about two Haiku agents per landed lane (intent + adversary at small depth, three at normal, five at risky; lanes.DEPTH_LENSES); the request is to profile the three costliest runner lanes with the existing tally (sampo cost --per-lane, --turns, --vs-native), cut the biggest measured driver, and hold review to one reviewer agent per lane tip unless the lane is SECURITY or tier L (or a protected path, which already lifts to risky), then show the same tally before and after. Reading 2 (ruled out): cut the lens set for every tier or lower the reviewers' model again, because core.required_audits is the close gate's map (a test pins that every group it asks is covered by the pilot's lenses) and L and SECURITY lanes must keep all five; reviewers already run on Haiku at every tier (T-6164), so a model cut has nothing left to cut.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A lane at trivial, small or normal depth that is neither SECURITY nor tier L gets exactly one reviewer agent launch per lane tip, while a risky, SECURITY or L lane keeps its depth-map lenses, and every group core.required_audits asks is still covered — verify with `python -m pytest plugin/tests/test_review_one_agent.py plugin/tests/test_lanepilot.py plugin/tests/test_lanepilot_fix.py plugin/tests/test_ptier_audits.py -q`
- [ ] The profile of the three costliest runner lanes (calls, context per call, cache misses, Sonnet escalations, from sampo cost --per-lane and --turns) is written to docs/review-cost-T-9654.md, and the cut targets its biggest driver — verify with `grep -q '^profile:' docs/review-cost-T-9654.md`
- [ ] The same tally (sampo cost --vs-native) before and after is in docs/review-cost-T-9654.md, with the reviewer dollars and reviewer agents per landed lane both shown — verify with `grep -q '^tally after:' docs/review-cost-T-9654.md`
## Non-goals
## Approach (options → choice → why)
Option 1: one agent per tip by lens policy: small and trivial lanes run a single lens (the gate asks the self audit for a claimed S and any one default lens for a small M), normal lanes run one combined intent + adversary agent whose reply is read as both groups, risky, SECURITY and L keep the depth map; likely outcome: reviewer agents per landed lane fall from about 2-3 to 1 for the ordinary lane, gate coverage test stays green, needs auditrun to take a multi-lens prompt for the normal tier. Option 2: use-what-exists: only drop the second lens for small and trivial lanes by editing DEPTH_LENSES (auditrun already runs one prompt per lens and the gate already accepts any one default lens for a small M) and keep normal as is; likely outcome: the cheapest and safest change, covers the small and trivial share of lanes, leaves normal M lanes at 3 agents. Option 3: do-less: only add the profile and the before/after tally and change nothing; fails if the cost ratio (about 7x native) is the goal, since no spend moves. Option 4: skip the pilot review when the builder's own audit prep ran clean on the same tree; fails if a builder's self review misses what an independent reviewer finds (review escapes are tracked by lanepilot.review_escape_rows and would regress). Choice 1 (60%): first profile the three costliest runner lanes so the cut targets the measured biggest driver (it may be Sonnet escalations or context per call, not review count); ship Option 2 for small and trivial lanes plus the combined agent for normal if the profile shows reviews are a top share, keeping DEPTH_LENSES for risky, SECURITY and L; the profile decides whether the review cut or another driver goes first.
## Risks and rollback
Risk: fewer lenses let a defect through; the escape gate (lanepilot.review_escape_rows) lifts a class back when a follow-up or trunk red names it, and SECURITY, L, protected paths and risky depth keep all five lenses. A combined normal-tier agent could blur two lenses' findings: keep one typed reply section per lens and the existing parse. Rollback: SAMPO_REVIEW_DEPTH=full restores five lenses everywhere at once; the change is the DEPTH_LENSES map and the auditrun lens loop, one revert.
## Execution prompt
## Steps
1. [ ] Run sampo cost --vs-native, --per-lane --json and --turns for the last 24 h and write the before tally to docs/review-cost-T-9654.md; pick the three costliest runner lanes, profile each (calls, context per call, cache misses, Sonnet escalations) and write '^profile:' lines there naming the biggest driver  <- CURRENT
2. [ ] Write plugin/tests/test_review_one_agent.py first (red): one reviewer launch per tip for trivial, small and normal non-SECURITY non-L lanes via the lanepilot test harness (see tests/test_lanepilot.py chosen/kinds helpers), full depth map kept for risky, SECURITY, L and protected paths, required_audits coverage kept
3. [ ] Change lanes.DEPTH_LENSES / lanes.review_depth and, for the normal tier, auditrun's lens loop so one agent answers the combined intent + adversary group (keep one reply per lens section and the typed parse), then fix the biggest driver the profile found if it is not the review count; update tests that pin the old lens sets (test_lanepilot_fix small lens test)
4. [ ] Run the four test files in the criterion, then sampo check --affected; capture any further driver the profile named as its own task with sampo capture --source discovered
5. [ ] After landing, rerun the same sampo cost --vs-native tally and write a 'tally after:' line to the same file with reviewer dollars and agents per lane next to the before figure
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-01T19:48:10Z created
## Follow-ups captured
