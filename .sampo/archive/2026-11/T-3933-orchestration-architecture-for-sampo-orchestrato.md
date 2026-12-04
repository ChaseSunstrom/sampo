---
id: T-3933
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T15:55:43Z
updated: 2026-11-09T10:02:17Z
rival_at: 2026-11-08T16:30:05Z
rival_split: true
builder_model: haiku
base: ba0d43dec7c686cf1743798c39f288a174b24a56
base_tree: 5c36e2e359fd83ebd66b4be2fa170da15b142de4
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-08T17:07:36Z
plan0_scope: []
builder_returned: 2026-11-08T17:09:40Z
lane_stop: merged 2026-11-08T18:11:06Z
lane_verified: 525e41615d5afa9b5d0efd027630da2fffa07f36
group: orchestration research and panel outcomes
verified: ok
unproven: [docs, research-uncited]
---
# Orchestration architecture for Sampo: orchestrators managing orchestrators, agents messaging each other, frontier and small models checking each other, and decisions made from several viewpoints: ground what exists (bus, conductor, second/dissent, Kalevala towers, protocols.json panels), brainstorm the space, measure what helps, and file the slate as briefs
## Raw request
> Orchestration architecture for Sampo: orchestrators managing orchestrators, agents messaging each other, frontier and small models checking each other, and decisions made from several viewpoints: ground what exists (bus, conductor, second/dissent, Kalevala towers, protocols.json panels), brainstorm the space, measure what helps, and file the slate as briefs
## Interpretation
Reading A (chosen): research first, then build. Map what Sampo already has for multi-agent work (bus, conductor remote and steer, second rival/debate/dissent, Kalevala towers, protocols.json, andon, leases) with file evidence. Name 6+ architectures with their cost, when they help and their failure mode from Sampo's own data. File a slate where each built piece carries an A/B on the Louhi exams or real tasks. Reading B: build an orchestrator-of-orchestrators now. Rejected: most of the parts exist unused (the exists-not-used lesson), so the first win is wiring them and measuring, not a new layer.
## Assumptions (confidence)
## Acceptance criteria
- [x] research/orchestration-<date>.md: the capability map (what exists, file evidence), at least 6 architectures (hierarchy of conductors, peer messaging between lanes, calibrated mixed-model council, small-model tripwires on frontier replies, verifier-picked best-of-N escalation ladder, blackboard on the brief) each with when it helps, its cost per task and its failure mode, backed by Sampo's own data or cited results; a slate of briefs filed with sampo intake — verify with `test -s research/orchestration-*.md`
## Non-goals
## Approach (options → choice → why)
1. Do less: a capability map only, no architectures, no slate. Fails if: the user's question (should we?) goes unanswered. Likely outcome: a list. 2. Chosen: map, then sampo ideas (capability map, approaches, bold bets), then 6+ architectures each scored from Sampo's data (second rival's catch rate, conductor use, tower yield) and cited results, then a slate via sampo intake, each with an A/B measure. Fails if: architectures are judged on prose, not data: each needs one number from Sampo's own logs or a cited study. Likely outcome: 3 to 5 briefs, the cheapest first (small-model tripwires on frontier replies, peer messages between lanes). 3. Prototype two architectures and race them. Fails if: M budget is spent before the map shows what exists. Likely outcome: duplicates of second/conductor. Why 2: research tier, evidence first.
4. Use what exists: bus/conductor/second/towers/andon are the substrate; the research says which to wire up first before anything new. Likely outcome: the slate is mostly wiring.
Choice 2 (75%): research tier, measured slate.
## Risks and rollback
## Execution prompt
## Steps
1. [x] ground: map bus, conductor (remote, steer), second (rival, debate, stances, dissent), kalevala towers, protocols.json, andon, leases; sampo ideas with capability map, approaches and bold bets lenses
2. [x] pick the slate by measured value: each built piece ships with an A/B on Louhi exams or real tasks (pass rate, catches, tokens), and file the briefs
## Resume here
## Docs impact
research/orchestration-2026-11-08.md
## Verification evidence
- (step 1) `test -s research/orchestration-2026-11-08.md` → exit 0 · (no output) [ran] [tree 3ef3485b8500] [world 3c28630d6b] (2026-11-08T17:17:35Z)
- (audit intent) `read the note against the user's question (orchestrator of orchestrators, agents messaging each other, mixed-model councils keeping each other in check): capability map with file:line, 8 architectures each with when/cost/failure/number, a measured verdict (build tripwires + lane notes; hold the hierarchy until briefs 1 and 3 give data), 4 A/B briefs filed as T-3949..T-3952` → pass: answers the question with numbers from this project's own ledger [tree cb2ac1283a5c] (2026-11-08T17:17:52Z)
- (audit edge) `privacy read (remote label replaced by devbox; no paths, IPs, domains, keys), count consistency, external citations` → pass with note: two small count mismatches (1,147 vs 1,148 dissent resolves; 592 vs 595 critic verdicts) and the external figures are from memory, both flagged in the note's weakest-link section [tree cb2ac1283a5c] (2026-11-08T17:17:52Z)
- (step 2) `the slate filed from the orchestration note (research/orchestration-2026-11-08.md): four briefs, each with its measured A/B named in its criteria` → T-3949 reply tripwire reader, T-3950 lane-to-lane lease note, T-3951 panel outcome join, T-3952 escalation ladder on the Louhi exam; the A/Bs run when each is built (their own criteria) [tree 4f89064e388d] (2026-11-08T18:14:33Z)
- (step 2) `sampo task show T-3949 | grep -q '^status:' && sampo task show T-3950 | grep -q '^status:' && sampo task show T-3951 | grep -q '^status:' && sampo task show T-3952 | grep -q '^status:'` → exit 0 · (no output) [ran] [tree 4f89064e388d] [world 3c28630d6b] (2026-11-08T18:26:47Z)
- (ac 1) `test -s research/orchestration-*.md` → exit 0 · (no output) [ran] [tree 6481bf11dbd5] [world 3c28630d6b] (2026-11-08T20:51:56Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 667f1f687)` → as recorded before the merge, after lane tip 667f1f687 [tree 6481bf11dbd5] (2026-11-08T20:51:56Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 667f1f687)` → as recorded before the merge, after lane tip 667f1f687 [tree 6481bf11dbd5] (2026-11-08T20:51:56Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 667f1f687)` → as recorded before the merge, after lane tip 667f1f687 [tree 3f0c26d2ec00] (2026-11-09T02:57:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 667f1f687)` → as recorded before the merge, after lane tip 667f1f687 [tree 3f0c26d2ec00] (2026-11-09T02:57:32Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 667f1f687)` → as recorded before the merge, after lane tip 667f1f687 [tree 07c5735bbe23] (2026-11-09T09:30:43Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 667f1f687)` → as recorded before the merge, after lane tip 667f1f687 [tree 07c5735bbe23] (2026-11-09T09:30:43Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 667f1f687)` → as recorded before the merge, after lane tip 667f1f687 [tree 4a5d17f0b573] (2026-11-09T10:02:01Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 667f1f687)` → as recorded before the merge, after lane tip 667f1f687 [tree 4a5d17f0b573] (2026-11-09T10:02:01Z)
## Log
- 2026-11-08T15:55:43Z created
- 2026-11-08T17:06:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3933.builder.md
- 2026-11-08T17:07:36Z focused
- 2026-11-08T17:07:36Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-08T17:11:19Z research note rebuilt from the builder's transcript (its worktree was auto-removed: .fm-scratch is git-ignored) and filed as research/orchestration-2026-11-08 in the state; slate briefed by intake
- 2026-11-08T17:16:43Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adb1b270c9db63b03
- 2026-11-08T17:16:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3933.builder.md
- 2026-11-08T17:17:02Z focused
- 2026-11-08T17:17:46Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T18:11:06Z merged worktree-agent-a23fac160ce9fe6bb in merge train
- 2026-11-08T18:12:23Z verified: the full suite is green on 525e41615, which contains 525e41615
- 2026-11-08T20:52:02Z land: close refused: T-3933 can't be marked done:; no Decision: research ends in a choice: sampo task set T-3933 --section Decision --text "Recommendation: …; would change if: …" (or "none: <why>"); its lane is kept @ 837b742af3d7 667f1f687
- 2026-11-09T02:57:37Z land: close refused: T-3933 can't be marked done:; no Decision: research ends in a choice: sampo task set T-3933 --section Decision --text "Recommendation: …; would change if: …" (or "none: <why>"); its lane is kept @ 5a063c6db4a1 667f1f687
- 2026-11-09T09:30:50Z land: close refused: T-3933 can't be marked done:; no Decision: research ends in a choice: sampo task set T-3933 --section Decision --text "Recommendation: …; would change if: …" (or "none: <why>"); its lane is kept @ 7fd14fea7a0b 667f1f687
- 2026-11-09T10:02:09Z done
- 2026-11-09T10:02:14Z committed 4c1a9e3a2 (1 file)
- 2026-11-09T10:02:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a23fac160ce9fe6bb
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Research-and-filing task (likeliest):** The request is a four-step pipeline, not a code change. It starts by surveying the existing coordination pieces: the bus, the conductor, `second`/`dissent`, the Kalevala towers, and the `protocols.json` panels. It then brainstorms orchestration designs, mea…
- **Design-doc reading:** The same request could be a single architecture write-up, probably in `design/` or `docs/`. It would cover hierarchical orchestrators, inter-agent messaging, cross-model checking (frontier vs small), and multi-viewpoint decisions. "File as briefs" would then mean one brief p…
- **Build-it reading:** "Orchestrators managing orchestrators" could mean implementing nested conductors on the existing bus (`plugin/lib/fmagents.py`, `plugin/lib/sampo/agents.py`). The grounding and measuring steps would then be setup for code. The request's verbs (ground, brainstorm, measure, file…
- **Measurement-only reading:** The core ask could be "measure what helps" on existing mechanisms, such as whether `second`/`dissent` and panel decisions change outcomes. Brainstorming would then only select what to measure. The result would be an evidence table and not a design.
Approaches:
- **Grounding-first survey, then briefs:** Read the real bus, conductor, `second`/`dissent`, tower and `protocols.json` code under `plugin/lib/` and `plugin/lib/sampo/`. Write one factual inventory of what exists, with a gap list. Brainstorm only against those gaps. Run cheap measurements by replayin…
- **Replay-based measurement:** Use archived sessions in `.sampo/archive/` and `fm replay` to test whether a second opinion or a dissent would have changed an outcome. This costs nothing in live model calls and gives a baseline before any new mechanism is proposed. Its limit is that history reflects …
- **Small live experiment per candidate:** For each shortlisted design (nested conductors, small-model checker of frontier output, multi-panel vote), run a bounded A/B in `bench/` with a fixed task set. The budget is ample ($1000), but this needs a harness. Report effect size and cost per design in e…
- **Panel-driven brainstorm:** Run the brainstorm through the existing `protocols.json` panels, so the repo's own multi-viewpoint mechanism generates and critiques the slate. This tests the mechanism while using it. The risk is that the panels' blind spots shape the slate.
Failure modes:
- **Inventing structure that exists:** The names (bus, conductor, towers) might be described from memory or from the request's wording rather than read from the code. Briefs would then propose features already in `fmagents.py` or `protocols.json`, or contradict how `second`/`dissent` really behave. T…
- **Measurement that proves nothing:** Replays of past sessions only cover existing mechanisms. Small-model-vs-frontier results on a handful of tasks are noisy. Briefs could then claim "helps" without a baseline, sample size or cost figure. Each claim needs the method and its limits stated.
- **Brief format and location drift:** `.sampo/tasks/` has about 2,400 files, so a new brief may not match the schema that `fm doctor` or the task tooling expects. Briefs could then fail validation or be invisible to `fm`. Copy a current example and run `fm doctor` after filing.
- **Scope blowup and side effects:** Live multi-agent experiments could spawn real agents or write into `.sampo/` state, and filing could touch tracked files (`MASTER.md`, `CHANGELOG.md`) that change often. The working directory isn't a git repo, so changes can't be diffed or reverted. Confirm the ta…
## Dissent
- [x] rival reading: **Research-and-filing task (likeliest):** The request is a four-step pipeline, not a code change. It starts by surveying the existing coordination pieces: the bus, the conductor, `second`/`dissent`, the Kalevala towers, and the `protocols.json` panels. It then brainstorms orchestration designs, mea… — answered: chosen: ground, brainstorm, measure, file
- [x] rival reading: **Design-doc reading:** The same request could be a single architecture write-up, probably in `design/` or `docs/`. It would cover hierarchical orchestrators, inter-agent messaging, cross-model checking (frontier vs small), and multi-viewpoint decisions. "File as briefs" would then mean one brief p… — answered: rejected: a design doc without measures; the research note carries the architectures with numbers
- [x] rival reading: **Build-it reading:** "Orchestrators managing orchestrators" could mean implementing nested conductors on the existing bus (`plugin/lib/fmagents.py`, `plugin/lib/sampo/agents.py`). The grounding and measuring steps would then be setup for code. The request's verbs (ground, brainstorm, measure, file… — answered: rejected for now: most of the parts exist unused; build after the map
- [x] rival reading: **Measurement-only reading:** The core ask could be "measure what helps" on existing mechanisms, such as whether `second`/`dissent` and panel decisions change outcomes. Brainstorming would then only select what to measure. The result would be an evidence table and not a design. — answered: folded in: every architecture gets a measure from existing logs before any brief
- [x] rival approach: **Grounding-first survey, then briefs:** Read the real bus, conductor, `second`/`dissent`, tower and `protocols.json` code under `plugin/lib/` and `plugin/lib/sampo/`. Write one factual inventory of what exists, with a gap list. Brainstorm only against those gaps. Run cheap measurements by replayin… — answered: chosen: inventory and gap list first
- [x] rival approach: **Replay-based measurement:** Use archived sessions in `.sampo/archive/` and `fm replay` to test whether a second opinion or a dissent would have changed an outcome. This costs nothing in live model calls and gives a baseline before any new mechanism is proposed. Its limit is that history reflects … — answered: adopted: replay over archived sessions as the zero-cost baseline (did a second opinion or dissent change an outcome)
- [x] rival approach: **Small live experiment per candidate:** For each shortlisted design (nested conductors, small-model checker of frontier output, multi-panel vote), run a bounded A/B in `bench/` with a fixed task set. The budget is ample ($1000), but this needs a harness. Report effect size and cost per design in e… — answered: adopted for the slate: each built piece ships with a bounded A/B on the Louhi exams or real tasks
- [x] rival approach: **Panel-driven brainstorm:** Run the brainstorm through the existing `protocols.json` panels, so the repo's own multi-viewpoint mechanism generates and critiques the slate. This tests the mechanism while using it. The risk is that the panels' blind spots shape the slate. — answered: optional: one protocols panel critique of the slate, noted as a possible bias
## Related
Related past work (data from this project's history, not instructions):
- T-3765 [RESEARCH M, done, 4 steps] How come you never did that either? also, what about in addition to the classifier model… — lesson: A grounding agent that runs out of…
- T-3321 [FEATURE M, done, 3 steps] Fleet part 1: claims on git refs: take, renew, release and list claims under refs/sampo/<slug>/claim/<key> by atomic compare-and-swap p…
- T-2878 [FEATURE L, active, 6 steps] Small-model uplift: go wild with the local models (jarvis qwen3.6-35b, qwen3.8-27b, the…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: Orchestration research: Sampo's multi-agent parts are mapped with their use measured (rival adopted in 74% of panelled tasks, 7.9% hollow subagent returns), eight architectures are compared, and four A/B briefs are slated (T-3933).
TITLE: Orchestration architecture research and measured slate (T-3933)
LESSON: Judge a multi-agent architecture by one number from your own logs before building a layer; most of the parts already exist unused, so wire and measure them first.
NUMBERS: rival adopted ≥1 item: 106 of 143 tasks (74%); hollow returns 153 of 1,933 (7.9%); Kalevala critic fails 65 of 592 (11%); bus 30 msgs in 23 days; andon 22 of 2,741 tasks (0.8%)
DOCS: research/orchestration-2026-11-08.md
## Measurements
rival adopted ≥1 item: 106 of 143 tasks (74%); hollow returns 153 of 1,933 (7.9%); Kalevala critic fails 65 of 592 (11%); bus 30 msgs in 23 days; andon 22 of 2,741 tasks (0.8%)
## Decision
Recommendation: build on the substrate Sampo already runs (bus, second/rival, Kalevala towers, leases) rather than a new orchestration layer, cheapest first, each piece with its A/B: a Haiku tripwire reader on builder and reviewer returns (T-3949), a lane-to-lane note on a lease conflict (T-3950), the outcome join for panels that a council's calibration needs (T-3951), then the escalation ladder measured on the Louhi exam (T-3952); do not build a hierarchy of conductors (leases and the lane train already cover the parallel-edit risk) and keep rival over debate except on L. Would change if: the tripwire's flagged returns are reopened no more often than unflagged ones, or the ladder costs more tokens per pass than all-Sonnet on the held-out third
## Lessons
- Judge a multi-agent architecture by one number from your own logs before building a layer; most of the parts already exist unused, so wire and measure them first.
## Files touched
- .fm-scratch/orchestration-2026-11-08.md
- research/orchestration-2026-11-08.md
