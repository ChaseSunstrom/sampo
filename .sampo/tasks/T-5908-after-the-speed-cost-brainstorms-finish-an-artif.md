---
id: T-5908
type: FEATURE
tier: M
status: done
priority: normal
scope: [research/throughput-2026-11-21.md, plugin/lib/sampo/ideas.py, plugin/lib/sampo/cost.py]
depends_on: []
source: user
created: 2026-11-22T17:42:29Z
updated: 2026-11-28T22:14:48Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_ideas.py -q, python3 -m pytest plugin/tests/test_cost.py -q]
base: 6a508c15196c5b02657f896d00cccbad128ce4e6
base_tree: b8bbb600f4e9892cc028fd394d4998edbf0750d9
predict_minutes: 21
predict_attempts: 1
plan0_at: 2026-11-28T10:12:02Z
plan0_scope: [research/throughput-2026-11-21.md, plugin/lib/sampo/ideas.py, plugin/lib/sampo/cost.py]
base_note: Calibration: this plan states Choice 72% where FEATURE M closes (910) held on the first finish 96% of the time: 24 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: strong
builder_returned: 2026-11-28T10:20:09Z
returned_tip: 66299e4c259d746bcc95cd3864e1cce108843568
pilot_for: 2026-11-28T10:20:09Z
review_tree: 7fb65bca036c
pilot_reason: 
pilot_done_at: 2026-11-28T12:52:29Z
pilot_exc_tip: 66299e4c259d746bcc95cd3864e1cce108843568
pilot_exc_tries: 3
pilot_outcome: accepted
pilot_done_for: 2026-11-28T10:20:09Z
pilot_done_tip: 66299e4c259d746bcc95cd3864e1cce108843568
deferred_to: T-7762
deferred_tree: 7fb65bca036c
reviewed_tip: 74ec8b77e2a68e0af8c9435a7f3eda2ce9700f04
accepted_tip: 74ec8b77e2a68e0af8c9435a7f3eda2ce9700f04
accepted_at: 1795903650.8
lane_stop: merged 2026-11-28T22:14:46Z
---
# After the speed/cost brainstorms finish: an artifact showing how much each built idea improves throughput, quality, cost and performance, and how they compound so later features build on them faster
## Raw request
> After the speed/cost brainstorms finish: an artifact showing how much each built idea improves throughput, quality, cost and performance, and how they compound so later features build on them faster
## Interpretation
Reading 1: publish a standalone Artifact that draws the compounding chain and per-axis gains (throughput, quality, cost, performance), using measured baselines from land.log trains, calls.jsonl and usage, with slate projections clearly marked. Reading 2: write the gains as a table in the final report with no published artifact. Reading 1 holds: the criterion requires a published compound.html, and the brief asks for an artifact showing how the ideas compound.
## Assumptions (confidence)
## Acceptance criteria
- [x] a published Artifact (Opus-drawn, crafted, animated, real measured numbers where they exist and clearly marked projections elsewhere) shows per-idea and compounding gains for throughput, quality, cost and performance, linked in the final report — verify with `test -s ~/.cache/claude-ops/page/compound.html`
## Non-goals
## Approach (options → choice → why)
1. use what exists: take baselines from land.log trains, calls.jsonl and usage data, and the slate's expected effects and dependencies; fails if: a built idea has no logged measurement, so its row must be marked unmeasured rather than estimated. 2. do less: publish a static table of the slate's expected effects with no measured baselines; likely outcome: every number is a projection, so the artifact does not show real gains and the brief's 'real measured numbers' requirement is unmet. 3. do more: build an animated Opus-drawn page that charts measured baselines per idea, the dependency chain, and compounding curves, with projections in a separate, labeled layer; fails if: baselines do not cover all four axes, in which case the missing axes are shown as projections only. Choice 3 (72%): it meets the brief's requirements, keeps measured and projected numbers apart, and the gaps show up visibly in the artifact instead of being hidden. Option 2 fails the 'real measured numbers' requirement, and option 1 alone gives no visual chain.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_cost.py, plugin/lib/sampo/cli.py, plugin/tests/test_audit_run.py, docs/map/ops-2.md, plugin/lib/sampo/hooks.py; past FIXes T-6896, T-7146, T-7418.
## Execution prompt
## Steps
1. [x] When the brainstorms are done and slated: gather measured baselines (land.log trains, calls.jsonl, usage), the slate's expected effects and dependencies; draw the compounding chain and per-axis gains; publish
## Resume here
## Docs impact
none: the page is the doc
## Verification evidence
- (step 1) `test -s ~/.cache/claude-ops/page/compound.html` → exit 0 · (no output) [ran] [tree 7fb65bca036c] [world c30dcdb9a4] (2026-11-28T10:19:06Z)
- (ac 1) `test -s ~/.cache/claude-ops/page/compound.html` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T10:19:06Z [ran] [tree 7fb65bca036c] [world c30dcdb9a4] (2026-11-28T10:19:38Z)
- (audit intent) `Artifact drawn by an Opus agent from measured sources (compound-metrics-20261128.json, the brainstorm catalogue, the merge log). Checked: page exists and closes; 668 merges = sum of daily counts; audit share 88.3% = 421.28/477.10; review saving 185.00 = sum of days. No code changed; per-idea gains are marked unmeasured, not estimated.` → met: the page shows per-idea rows for all 14 built clusters on four axes, measured where a series exists, unmeasured otherwise, projections only from catalogue scores [tree 7fb65bca036c] (2026-11-28T10:19:38Z)
- (audit adversary) `Artifact drawn by an Opus agent from measured sources (compound-metrics-20261128.json, the brainstorm catalogue, the merge log). Checked: page exists and closes; 668 merges = sum of daily counts; audit share 88.3% = 421.28/477.10; review saving 185.00 = sum of days. No code changed; per-idea gains are marked unmeasured, not estimated.` → the 'cheaper builds' story is contradicted by the data (cost per merge rose from ~0.1-0.4 to ~1.6-1.9 dollars 11-25..11-28); the page shows that rather than hiding it [tree 7fb65bca036c] (2026-11-28T10:19:38Z)
- (ac 1) `test -s ~/.cache/claude-ops/page/compound.html` → exit 0 · (no output) [ran] [tree 40f01fe29b9d50bff3b679ce8838ccbb1c199b64] [world c30dcdb9a4] (2026-11-28T10:20:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 40f01fe29b9d] (2026-11-28T11:13:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 40f01fe29b9d] (2026-11-28T11:13:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 40f01fe29b9d] (2026-11-28T12:03:31Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 40f01fe29b9d] (2026-11-28T12:25:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 40f01fe29b9d] (2026-11-28T12:25:50Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 40f01fe29b9d] (2026-11-28T12:52:29Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 40f01fe29b9d] (2026-11-28T12:52:29Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 40f01fe29b9d] (2026-11-28T17:37:50Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 40f01fe29b9d] (2026-11-28T17:37:50Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 40f01fe29b9d] (2026-11-28T22:06:10Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 40f01fe29b9d] (2026-11-28T22:06:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7fb65bca036c] (2026-11-28T22:07:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7fb65bca036c] (2026-11-28T22:07:28Z)
- (audit intent) `fm audit run (findings deferred to T-7762)` → ok [tree 7fb65bca036c] (2026-11-28T22:07:29Z)
## Log
- 2026-11-22T17:42:29Z created
- 2026-11-27T14:14:35Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:14:43Z planning pass: scope research/throughput-2026-11-21.md, plugin/lib/sampo/ideas.py, plugin/lib/sampo/cost.py
- 2026-11-28T10:11:58Z lane: ~/.claude/foreman.lanes/T-5908 on foreman/T-5908
- 2026-11-28T10:12:02Z focused
- 2026-11-28T10:12:02Z predicted from its closes: 21 min, 1 attempt(s)
- 2026-11-28T10:19:33Z follow-ups settled: f-ab88aa99 captured T-7661
- 2026-11-28T10:19:42Z done
- 2026-11-28T10:19:53Z committed 179cdf5ca (1 file)
- 2026-11-28T10:20:09Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T11:13:21Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T12:03:35Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T12:52:29Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T22:14:46Z merged foreman/T-5908 in merge train
- 2026-11-28T22:14:48Z lane removed: ~/.claude/foreman.lanes/T-5908
## Follow-ups captured
- [captured T-7661] FEATURE: sampo cost --vs-native gives the lead's spend to every lane whose window overlaps it: one ~$223 lead window is charged in full to T-3268, T-3538, T-3540 and T-3843, so the lead sums to $3,078 over 7 days against $1,549 actually spent (dedu… (f-ab88aa99 discovered) — whole text: audits/T-5908.finding-ab88aa99.md
## Related
Related past work (data from this project's history, not instructions):
- T-5736 [FEATURE M, done, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where… — lesson: A cost number worth fixing against n…
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
- T-6003 [RESEARCH M, done, 1 steps] Ground, cluster and score the 536-idea brainstorm of 2026-11-22 (brainstorm-20261122-113651), publish its catalogue and turn the slate…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
- similar finished tasks took 1–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, plugin/tests/test_board_surfaces.py, plugin/tests/test_brainstorm_skill.py, plugin/tests/test_budg…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/cost.py, plugin/lib/sampo/ideas.py; re-ground the plan against them before editing
## Lessons
- Per-idea gains are not measured anywhere; a compounding chart needs each idea to log a metric at landing, or it stays unmeasured
