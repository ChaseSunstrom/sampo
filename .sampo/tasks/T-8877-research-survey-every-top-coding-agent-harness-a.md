---
id: T-8877
type: RESEARCH
tier: L
status: done
priority: normal
scope: [plugin/lib/sampo/research.py, plugin/tests/test_research.py]
depends_on: []
source: user
created: 2026-11-30T16:03:51Z
updated: 2026-12-03T01:41:52Z
asked: verbatim
verified: strong
unproven: [research-uncited]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_trunk_red_capture -k planned_with_scope, python3 -m unittest discover -s plugin/tests -p test_research.py]
lane: ~/.claude/foreman.lanes/T-8877
lane_branch: foreman/T-8877
base: 69371cc1102f879550b7202528a7d6e608272e1d
base_tree: c8d79213d22eba9a5da42963375223a31f048e01
lane_born: 2026-12-03T01:29:47Z
plan0_at: 2026-12-03T01:29:50Z
plan0_scope: [plugin/lib/sampo/research.py, plugin/tests/test_research.py]
lane_started: 2026-12-03T01:29:55Z
builder_model: haiku
review_tree: fb72ec29303d
changes_asked: a48cd794ded06533d
changes_asked_at: 2026-12-03T01:35:41Z
changes_asked_tree: c8d79213d22e
ptier: risky
ptier_why: claimed L
builder_returned: 2026-12-03T01:39:06Z
returned_tip: 568bf3e643a1ff9389995f779c18af83959eb506
lane_passed: {"tree": "fb72ec29303d3b05bba202d7f5d07ca21dc935c0", "cmds": ["sampo research show rivals-20261130", "sampo task show T-8885", "sampo task show T-8920"]}
pilot_tip: 568bf3e643a1ff9389995f779c18af83959eb506
pilot_inputs: 9bb31e84b2e380a33bc01a089a29cacb39a0b3f9edb504c9c4ec839f47690da4
pilot_code: 689ba8f5e534
pilot_ok: [adversary:568bf3e643a1ff9389995f779c18af83959eb506, edge:568bf3e643a1ff9389995f779c18af83959eb506, operator:568bf3e643a1ff9389995f779c18af83959eb506, maintainer:568bf3e643a1ff9389995f779c18af83959eb506]
pilot_escalated: 1 fix round made no commit: intent
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round; escalated, not marked changes_asked: sampo next names it, and a new fix needs its own findings (the fix session made no commit (it changed nothing): No edits made for this finding. I wrote `ANDON.md` at the lane root instead, which the hook flagged as outsid
dead_ask_said: 568bf3e643a1ff9389995f779c18af83959eb506
---
# RESEARCH: survey every top coding-agent harness and Claude Code plugin by aspect, ground…
## Raw request
> RESEARCH: survey every top coding-agent harness and Claude Code plugin by aspect, ground against Sampo, file the gaps; plus a measured throughput diagnosis (builder done to on trunk by phase)
## Interpretation
Reading 1: a research-only pass. Survey the top coding-agent harnesses and Claude Code plugins, plus merge-queue features, by aspect; ground each against Sampo; file the gaps as tasks; save one research note; and diagnose the builder-done-to-on-trunk throughput shortfall from the ledger by phase. Reading 2: build a repeatable survey tool or pipeline that regenerates these findings on demand. Reading 1 holds. The brief says 'research only', its deliverables are the note rivals-20261130 and the filed tasks, and the steps already name the outputs (three grounded reports, dedupe, T-8882..T-8894 and T-8895..T-8921). Reading 2 would add code the brief never asks for.
## Assumptions (confidence)
## Acceptance criteria
- [x] Rival harness, plugin and merge-queue features are grounded against Sampo and the new ones filed as tasks — verify with `sampo task show T-8920`
- [x] The grounded reports are saved as one research note — verify with `sampo research show rivals-20261130`
- [x] The throughput shortfall is diagnosed from the ledger and its causes filed — verify with `sampo task show T-8885`
## Non-goals
## Approach (options → choice → why)
1. use what exists: keep the three grounded reports (merge throughput, harnesses, Claude Code plugins), the dedupe output, and the filed tasks T-8882..T-8885, T-8889..T-8894 and T-8895..T-8921 as the deliverable, and re-check only the grounding claims against the current tree; fails if: a cited source has moved or a grounding check no longer passes against the current tree (e.g. the semantic_recall claim, which is recorded as failing now). 2. do less: file only the throughput diagnosis and skip the harness and plugin survey; likely outcome: the aspect coverage the brief asks for is incomplete, and the audit intent (covers harnesses, plugins and merge queues in all aspects the reports found; 27 filed, 6 duplicate groups) would not hold. 3. re-run the full survey and dedupe from scratch; likely outcome: duplicate filings and queue churn, since 27 tasks already exist and six duplicate groups were already linked. Choice 1 (80%): the reports, dedupe and filings are already complete and verified by the ledger entries; the work left is confirming the claims still hold and saving the note, so reusing them costs the least and avoids duplicate tasks. Confidence is lower on the stale-grounding risk, which is why the re-check is part of the choice.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/auditrun.py, plugin/lib/sampo/bench.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/pilotsig.py.
## Execution prompt
## Steps
1. [x] Research rivals: three grounded reports (merge throughput, harnesses, Claude Code plugins)
2. [x] Dedupe every candidate against the queue, link duplicates, file the rest (T-8895..T-8921)
3. [x] Diagnose throughput from the ledger; file T-8882..T-8885 and the trunk-red set T-8889..T-8894
## Resume here
## Docs impact
none: the note rivals-20261130 is the doc, corrected by appended sections
## Verification evidence
- (ac 1) `sampo task show T-8920` → exit 0 · - 2026-11-30T16:44:23Z created / ## Follow-ups captured [ran] [tree fd731e8b0285] [world c30dcdb9a4] (2026-11-30T16:46:12Z)
- (ac 2) `sampo research show rivals-20261130` → exit 0 · CONTEXT: recall is BM25 by design (recall.py:52); embeddings only for routing / DONE-WHEN: `grep -rq "def semantic_recall" plugin/lib/sampo` (fails now) [ran] [tree fd731e8b0285] [world c30dcdb9a4] (2026-11-30T16:46:12Z)
- (ac 3) `sampo task show T-8885` → exit 0 · - 2026-11-30T16:28:47Z set scope=['plugin/lib/sampo/watchdog.py', 'plugin/tests/test_watchdog.py'] / ## Follow-ups captured [ran] [tree fd731e8b0285] [world c30dcdb9a4] (2026-11-30T16:46:12Z)
- (step 1) `sampo task show T-8921` → exit 0 · - 2026-11-30T16:44:23Z created / ## Follow-ups captured [ran] [tree fd731e8b0285] [world c30dcdb9a4] [rewound] (2026-11-30T16:46:12Z)
- (step 2) `sampo task show T-8921` → exit 0 · - 2026-11-30T16:44:23Z created / ## Follow-ups captured [ran] [tree fd731e8b0285] [world c30dcdb9a4] [rewound] (2026-11-30T16:46:12Z)
- (step 3) `sampo task show T-8921` → exit 0 · - 2026-11-30T16:44:23Z created / ## Follow-ups captured [ran] [tree fd731e8b0285] [world c30dcdb9a4] [rewound] (2026-11-30T16:46:12Z)
- (audit intent) `self review of the three grounded reports, the dedupe output read in full, and the intake result against the ask` → covers harnesses, plugins and merge queues in all aspects the reports found; 27 filed, 6 duplicate groups linked to existing tasks instead of refiled; part B answers the throughput complaint with measured causes filed as T-8882..T-8885 and T-8889..T-8894, not a promise [tree fd731e8b0285] (2026-11-30T16:46:12Z)
- (audit adversary) `self review of the three grounded reports, the dedupe output read in full, and the intake result against the ask` → the items that take outside input (T-8902 PR comments, T-8903 webhooks, T-8906 CI logs) say the text is data and the webhook is HMAC-checked; T-8908 gates repo hooks on trust; the note stays in local state, never published [tree fd731e8b0285] (2026-11-30T16:46:12Z)
- (audit edge) `self review of the three grounded reports, the dedupe output read in full, and the intake result against the ask` → every check is a run.py command on a module that exists (test_lanepilot, test_gatemap, test_serve, test_lanes, test_workflows, test_triggers, test_profile, test_hooks, test_ship, test_cli, test_models, test_plugins, test_drive_side, test_recall); the agents' grep and pytest checks were rewritten [tree fd731e8b0285] (2026-11-30T16:46:12Z)
- (audit operator) `self review of the three grounded reports, the dedupe output read in full, and the intake result against the ask` → each item names the file:line it starts from and is tiered M, so the runner can take it without a planning turn [tree fd731e8b0285] (2026-11-30T16:46:12Z)
- (audit maintainer) `self review of the three grounded reports, the dedupe output read in full, and the intake result against the ask` → one research note holds all three reports with the filed ids and duplicate links at its top, so the next rival sweep starts from it [tree fd731e8b0285] (2026-11-30T16:46:12Z)
- (step 1) `sampo research show rivals-20261130 >/dev/null && sampo task show T-8920 >/dev/null && sampo task show T-8885 >/dev/null` → exit 0 · (no output) [ran] [tree c8d79213d22e] [world c30dcdb9a4] (2026-12-03T01:31:41Z)
- (step 2) `sampo task show T-8921 >/dev/null && sampo task show T-8895 >/dev/null` → exit 0 · (no output) [ran] [tree c8d79213d22e] [world c30dcdb9a4] (2026-12-03T01:32:14Z)
- (step 3) `sampo task show T-8885 >/dev/null && sampo task show T-8889 >/dev/null` → exit 0 · (no output) [ran] [tree c8d79213d22e] [world c30dcdb9a4] (2026-12-03T01:32:17Z)
- (step 1) `sampo research show rivals-20261130 | grep -q 'Re-grounded 2026-12-03' && sampo research show rivals-20261130 | grep -q 'Throughput diagnosis'` → exit 0 · (no output) [ran] [tree c8d79213d22e] [world c30dcdb9a4] (2026-12-03T01:36:52Z)
- (step 3) `sampo research show rivals-20261130 | grep -q '71%'` → exit 0 · (no output) [ran] [tree c8d79213d22e] [world c30dcdb9a4] (2026-12-03T01:36:54Z)
- (step 3) `sampo research show rivals-20261130 | grep -q 'Correction to the Reading'` → exit 0 · (no output) [ran] [tree c8d79213d22e] [world c30dcdb9a4] (2026-12-03T01:38:06Z)
- (audit intent) `fm-reviewer pass 1 and a re-audit of the appended sections` → pass 1 changes needed (stale refs, AC3 phase table, plan_verify name, serve.py cite); fixed by appended corrections and the ledger phase table; pass 2 MEDIUM on the Reading paragraph fixed by a correction section [tree c8d79213d22e] (2026-12-03T01:38:12Z)
- (audit adversary) `fm-reviewer pass 1 (lens adversary)` → no findings: the research note stays in local state, nothing published, no outside input taken [tree c8d79213d22e] (2026-12-03T01:38:13Z)
- (audit edge) `fm-reviewer pass 1 (lens edge)` → no findings; the hard-coded paths in the note are data, not code [tree c8d79213d22e] (2026-12-03T01:38:13Z)
- (audit operator) `fm-reviewer pass 1 (lens operator)` → no findings: no hook, default, install or cost added [tree c8d79213d22e] (2026-12-03T01:38:14Z)
- (audit maintainer) `fm-reviewer pass 1 (lens maintainer)` → plan_verify name wrong and not editable; the working check (test_cli planned_with_scope) is recorded as step evidence; intake DONE-WHEN drift superseded in the appended section [tree c8d79213d22e] (2026-12-03T01:38:15Z)
- (ac 1) `sampo task show T-8920` → exit 0 · - 2026-11-30T16:44:23Z created / ## Follow-ups captured [ran] [tree fb72ec29303d3b05bba202d7f5d07ca21dc935c0] [world c30dcdb9a4] (2026-12-03T01:39:12Z)
- (ac 2) `sampo research show rivals-20261130` → exit 0 · - Whether the fix-round tail drives review p90 is a hypothesis, not measured; the ledger split by fix-round count is not yet computed. / - The heading date is UTC from the ledger (its events run to 2026-12-03T01:29Z). [ran] [tree fb72ec29303d3b05bba202d7f5d07ca21dc935c0] [world c30dcdb9a4] (2026-12-03T01:39:12Z)
- (ac 3) `sampo task show T-8885` → exit 0 · - plugin/lib/sampo/watchdog.py / - docs/map/files-lib-4.md [ran] [tree fb72ec29303d3b05bba202d7f5d07ca21dc935c0] [world c30dcdb9a4] (2026-12-03T01:39:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fb72ec29303d] (2026-12-03T01:41:24Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree fb72ec29303d] (2026-12-03T01:41:24Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree fb72ec29303d] (2026-12-03T01:41:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fb72ec29303d] (2026-12-03T01:41:25Z)
## Log
- 2026-11-30T16:03:51Z created
- 2026-11-30T16:45:14Z planned: it has criteria and steps
- 2026-11-30T16:46:26Z done
- 2026-12-03T01:29:26Z reported again on 2026-12-02T23:30:06Z (K-7441F9, said 2x: adding missing features and fixing actual throughput); the earlier cause was wrong or incomplete; earlier fix: none found in git log; no reachable surface for this concern, so no forced step
- 2026-12-03T01:29:39Z planning pass: wrote interpretation, approach from one model call
- 2026-12-03T01:29:45Z planning pass: scope plugin/lib/sampo/research.py, plugin/tests/test_research.py
- 2026-12-03T01:29:47Z lane: ~/.claude/foreman.lanes/T-8877 on foreman/T-8877
- 2026-12-03T01:29:50Z focused
- 2026-12-03T01:30:00Z rewind: the working files (tree c8d79213d22e) are back to before the proof of step(s) 1, 2, 3: reopened, their proofs kept as rewound
- 2026-12-03T01:38:35Z done
- 2026-12-03T01:38:42Z committed 8c56c22803 (1 file)
- 2026-12-03T01:39:06Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
## Decision
Recommendation: build the merge-throughput items first (T-8895 shortest-first, T-8897 AIMD width, T-8898 flaky retry, T-8899 batch cap, T-8896 pass-probability order), because throughput is the user's open complaint and these act on the measured causes (owner-less lanes, fix-round p90 14, starved runner); then the safety items (T-8908 repo hook trust, T-8905 second-model approvals); the forge and team items (T-8901..T-8907, T-8909, T-8912, T-8915) wait behind cost and performance per the standing order. Would change if: the trunk-red set T-8889..T-8894 and T-8882..T-8885 land and the median builder-done-to-trunk time is already under an hour with the train full, in which case the safety items go first.
## Lessons
- Agent-written intake drafts use pytest or grep checks and stale task statuses; ground each against the code and rewrite checks to run.py before intake, and dedupe by reading the task files in full
- A planner verify can name a test that does not exist; run the verify once before trusting it (run.py <module> -k <name> resolves to a real test)
## Related
Related past work (data from this project's history, not instructions):
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-3339 [FEATURE M, blocked, 2 steps] Landscape scan: weekly, four fixed tracks (what users want or miss; models, APIs and MCP servers; Codex/Cursor/Gemini CLI/opencode/A…
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- decision 2026-11-30: Recommendation: build the merge-throughput items first (T-8895 shortest-first, T-8897 AIMD width, T-8898 flaky retry, T-8899 batch cap, T-8896 pass-…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_research.py
