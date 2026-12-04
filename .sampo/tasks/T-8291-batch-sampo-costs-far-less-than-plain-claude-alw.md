---
id: T-8291
type: PERFORMANCE
tier: L
status: planned
priority: urgent
scope: [plugin/lib/sampo/budget.py, plugin/lib/sampo/cost.py, plugin/data/lead-context-budget.json, plugin/skills/playbooks/ratchet.json, plugin/skills/playbooks/references/context/context-budget.md, plugin/tests/test_budget.py, plugin/tests/test_docs.py, plugin/lib/sampo/doctor.py]
depends_on: []
source: user
created: 2026-11-29T23:25:20Z
updated: 2026-12-04T00:24:08Z
asked: derived
batch: [T-5585, T-7399]
planned_by: run-plan
rival_at: 2026-11-29T23:27:23Z
rival_split: true
inferred_deps: [T-1231, T-5584]
inferred_why: T-1231: named in its request; T-5584: named in its request
plan_verify: [python3 plugin/tests/run.py test_lanes -k SpeedBrief, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
lane_branch: foreman/T-8291
base: 735d467bfb64126df6752b7242cd7ea1c0cc64c5
base_tree: 6317b82f3e3386e95fa818bae1eca132e45469c7
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-30T11:03:29Z
plan0_scope: [plugin/lib/sampo/budget.py, plugin/lib/sampo/cost.py, plugin/data/lead-context-budget.json, plugin/skills/playbooks/ratchet.json, plugin/skills/playbooks/references/context/context-budget.md, plugin/tests/test_budget.py]
builder_model: haiku
paused_tree: a27e958fa0876d640315978dfe36614bab140026
run_kept: ~/.claude/foreman.lanes/T-8291
pilot_for: tip:af66d4fc4c1345b8f495939092425f79d71877bb
review_tree: 56d704159a1c
pilot_tip: af66d4fc4c1345b8f495939092425f79d71877bb
pilot_inputs: 927912efea425687272c8f3fcb51c79b7fc19c879c03c35a0294dc097ba5954b
pilot_code: c6d3dc977504
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-12-01T18:35:10Z
changes_asked_tree: 56d704159a1c
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-8291 not accepted, nothing recorded: the close would refuse this lane: numbers missing: --numbers "<metric>: <before> → <after> (<how measured>)" (or "none: <why>"). Accept again with the audits it nam
pilot_done_at: 2026-12-01T02:21:08Z
pilot_exc_tip: af66d4fc4c1345b8f495939092425f79d71877bb
pilot_exc_tries: 1
pilot_exc_code: 576f6194dca2
pilot_exc_at: 2026-12-01T15:48:53Z
pilot_done_for: tip:af66d4fc4c1345b8f495939092425f79d71877bb
pilot_done_tip: af66d4fc4c1345b8f495939092425f79d71877bb
pilot_outcome: exception
parked_tip: af66d4fc4c1345b8f495939092425f79d71877bb
parked_for: T-9542
dead_ask_said: af66d4fc4c1345b8f495939092425f79d71877bb
deferred_to: T-9635
deferred_tree: 56d704159a1c
pilot_gate_key: af66d4fc4c1345b8f495939092425f79d71877bb|927912efea425687272c8f3fcb51c79b7fc19c879c03c35a0294dc097ba5954b
reviewed_tip: 41f08a970f55f0404cd52de3741419f37f7d22e0
ptier: risky
ptier_why: claimed L
accepted_tip: 41f08a970f55f0404cd52de3741419f37f7d22e0
accepted_at: 1796307444.7
---
# Batch: Sampo costs far less than plain Claude …; Always-loaded context budget ratchet: m…
## Raw request
> T-5585: Sampo costs far less than plain Claude Code per solved task, not about 2x (the user, 2026-11-22: 'we want sampo to not just match the cost of plain Claude code but beat it massively'; exam s8-049: Sampo $1.83 vs plain $0.93). Measured offline only, with no Claude benchmark runs (T-5584): from session logs, the fixed context per session and the context injected each turn (rules, SessionStart, hook notes, the UserPromptSubmit Next list), lead tokens per closed task, the share of steps done by haiku or local models, and retries per task. Baseline this week, then a ratchet: each lever lands with its measured cut. Target: lead tokens per closed task at most a third of this week's, injected context per turn under 1 KB. Revives T-1231's cost half
> T-7399: PERF: always-loaded context budget ratchet: measure the bytes every session loads before its first prompt (CLAUDE.md files, rules, MEMORY.md index, SessionStart additionalContext) and fail the gate when it grows past the recorded baseline; today about 18 KB plus SessionStart, MEMORY.md index alone 11 KB (idea from LifeOS)
## Interpretation
Reading 1: do T-5585, T-7399 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8291. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5585: Sampo costs far less than plain Claude Code per solved task, not about 2x (the user,… works — verify with `python3 plugin/tests/run.py test_lanes -k SpeedBrief`
- [ ] T-7399: Always-loaded context budget ratchet: measure the bytes every session loads before its… works — verify with `python3 plugin/tests/run.py test_lanes -k SpeedBrief`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing lean ratchet in the self-change gate (T-2352/T-2358) with the per-session fixed-context fields and the always-loaded byte measure, reusing its bar file and the test_lanes runner; fails if: its bar format cannot hold per-lane byte baselines without a schema change. 2. do less: add only the MEMORY.md index and SessionStart byte counts for T-7399, and the rules and agent file sizes for T-5585, deferring skill listing and builder brief size; likely outcome: the lead-token target and the injected-context bar are not measured on all lanes, so the batch closes with an unverified cut. 3. new standalone measurement script outside the gate; fails if: it and the gate drift apart and report different byte totals for the same files. Choice 1 (70%): option 1 keeps one ratchet, one bar file and one gate run for both members, which is what the batch reading needs. Option 2 is the fallback if the schema change in option 1 proves too large.
## Risks and rollback
If the measure counts the wrong files or double-counts SessionStart text, the gate can pass a real regression or block a clean change. The batch lands as one commit, so rollback is to revert that commit and restore the previous bar file. The baseline bytes come from this week's session logs and can be re-measured if they prove wrong.
Blast radius (sampo graph blast): co-changes plugin/tests/test_cost.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, docs/map/ops-2.md, plugin/lib/sampo/core.py; past FIXes T-6677, T-7146.
## Execution prompt
## Steps
1. [ ] T-5585: Cost ratchet at merge (the user 2026-11-22: 'making sure that new features dont destroy the performance and cost'): extend the self-change gate's lean ratchet (T-2352/T-2358: hook p95, injected context, footprint) with the per-session fixed context Sampo adds: rules files, agent files, builder brief size, skill listing and SessionStart text; a lane that grows any of them past its bar must cut as much elsewhere or carry a recorded reason  <- CURRENT
2. [x] T-7399: Always-loaded context budget ratchet: measure the bytes every session loads before its…
## Resume here
## Docs impact
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_docs -k AlwaysLoadedBudget` → exit 0 · Ran 6 tests in 1.7s (1 jobs, 16 at a time; slowest: AlwaysLoadedBudget 0s; cpu 1.3 s) / OK [ran] [tree a27e958fa087] [world c30dcdb9a4] (2026-11-30T11:10:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 56d704159a1c] (2026-12-01T12:53:30Z)
- (audit intent) `fm audit run (findings deferred to T-9635)` → ok [tree 56d704159a1c] (2026-12-01T18:39:05Z)
- (audit adversary) `fm audit run (findings deferred to T-9635)` → ok [tree 56d704159a1c] (2026-12-01T18:39:07Z)
- (audit edge) `fm audit run (findings deferred to T-9635)` → ok [tree 56d704159a1c] (2026-12-01T18:39:07Z)
- (audit operator) `fm audit run (findings deferred to T-9635)` → ok [tree 56d704159a1c] (2026-12-01T18:39:08Z)
- (audit maintainer) `fm audit run (findings deferred to T-9635)` → ok [tree 56d704159a1c] (2026-12-01T18:39:08Z)
- (audit intent) `builder self-review at tip 41f08a970f; lead check: trunk merged, criteria re-run in the lane` → python3 plugin/tests/run.py test_lanes -k SpeedBrief: OK, 2 tests; T-7399 always_loaded bars + doctor gate match the ask; T-5585 lead-token cut deferred to T-9635 [tree 81518adc5c79] (2026-12-03T14:17:16Z)
- (audit adversary) `builder self-review at tip 41f08a970f; lead check: trunk merged, criteria re-run in the lane` → read diff of cost.py, doctor.py, lead-context-budget.json: read-only byte measures, fail-closed on unreadable bars, no exec/secret/guard code touched; no secfindings section for T-8291 [tree 81518adc5c79] (2026-12-03T14:17:17Z)
- (audit edge) `builder self-review at tip 41f08a970f; lead check: trunk merged, criteria re-run in the lane` → SpeedBrief OK 2 tests; missing file not judged, unreadable bars fail closed, renamed key fails, bool bytes rejected (read at cost.py/doctor.py) [tree 81518adc5c79] (2026-12-03T14:17:17Z)
- (audit operator) `builder self-review at tip 41f08a970f; lead check: trunk merged, criteria re-run in the lane` → doctor gate prints measured bytes per part and the bar to raise or cut; project CLAUDE.md shown, never barred [tree 81518adc5c79] (2026-12-03T14:17:18Z)
- (audit maintainer) `builder self-review at tip 41f08a970f; lead check: trunk merged, criteria re-run in the lane` → small additive diff (4 files, +179), bars in the one existing bar file, tests in test_docs AlwaysLoadedBudget beside LeadContextBudget [tree 81518adc5c79] (2026-12-03T14:17:18Z)
## Log
- 2026-11-29T23:25:20Z created
- 2026-11-29T23:26:12Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-30T00:04:45Z planning pass: wrote dissent from one model call
- 2026-11-30T00:04:52Z planning pass: scope plugin/lib/sampo/budget.py, plugin/lib/sampo/cost.py, plugin/data/lead-context-budget.json, plugin/skills/playbooks/ratchet.json, plugin/skills/playbooks/references/context/context-budget.md, plugin/tests/test_budget.py
- 2026-11-30T06:41:01Z overlap: T-8661 (in T-8673) marks never-invoked Sampo skills user-only from a 14-day invocation mine (brainstorm T-8623)
- 2026-11-30T11:03:26Z lane: ~/.claude/foreman.lanes/T-8291 on foreman/T-8291
- 2026-11-30T11:03:29Z focused
- 2026-11-30T11:03:29Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-30T11:08:14Z set scope=['plugin/lib/sampo/budget.py', 'plugin/lib/sampo/cost.py', 'plugin/data/lead-context-budget.json', 'plugin/skills/playbooks/ratchet.json', 'plugin/skills/playbooks/references/context/context-budget.md', 'plugin/tests/test_budget.py', 'plugin/tests/test_docs.py', 'plugin/lib/sampo/doctor.py']
- 2026-11-30T11:08:16Z scope widened (logged reason): test_docs.py (AlwaysLoadedBudget beside LeadContextBudget, which reads the same bar file) and doctor.py (check_always_loaded, wired into the doctor run beside the footprint check: the T-7399 gate lives where the other byte ratchet does)
- 2026-11-30T11:11:38Z T-5585 baseline (sampo cost --days 7 --per-lane, 2026-11-30, 291 landed lanes): median lead 1.6M tokens per lane (cache read 8.1M, output 74k); target at most a third ≈ 0.53M. Always-loaded bytes ≈ 20 KB ≈ 5-6k tokens per call: a small share of the cache read, so the cut needs a chosen lever (turns per lane or per-turn context growth).
- 2026-11-30T11:11:42Z blocked: T-5585 is not done: its lead-token target (at most a third of the 1.6M median per lane, 7 days, n=291) is unmet and no lever is chosen; the always-loaded bytes are about 20 KB (5-6k tokens per call), a small share of the 8.1M cache read. T-7399 (always-loaded bars in lead-context-budget.json, gated by fm doctor) is done in this lane. Step 1's ratchet fields (rules, descriptions, SessionStart) already exist in doctor's footprint; builder brief size is not added.
- 2026-11-30T12:28:12Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T14:32:20Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T16:25:23Z lane pilot: reviewed at af66d4fc4c13, changes needed: waiting for the builder's next commit
- 2026-11-30T17:55:03Z lane pilot: reviewed at af66d4fc4c13, changes needed: waiting for the builder's next commit
- 2026-11-30T19:01:25Z lane pilot: reviewed at af66d4fc4c13, changes needed: waiting for the builder's next commit
- 2026-12-01T00:06:19Z lane pilot: reviewed at af66d4fc4c13, changes needed: waiting for the builder's next commit
- 2026-12-01T01:30:12Z lane pilot: reviewed at af66d4fc4c13, changes needed: waiting for the builder's next commit
- 2026-12-01T02:21:08Z lane pilot: reviewed at af66d4fc4c13, changes needed: waiting for the builder's next commit
- 2026-12-03T14:16:53Z scope: test_context_tax.py and test_parallel.py appear only through the foreman/build merge into the lane (git diff foreman/build...foreman/T-8291 does not touch them); the lane's own edits stay in scope
- 2026-12-04T00:24:06Z lane removed: ~/.claude/foreman.lanes/T-8291 (branch foreman/T-8291 kept: not merged)
- 2026-12-04T00:24:08Z unblocked
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Build an offline Sampo cost/context ratchet for T-5585 + T-7399: capture pre-prompt and per-turn injected context from hooks/logs, baseline this week, and fail a gate when the recorded budget regresses, without live Claude benchmark runs. This turns on `plugin/lib/sampo/hooks.py`, `.sampo/tasks/`, …
- Produce a one-week offline report from existing session logs: fixed context per session, context injected each turn, lead tokens per closed task, haiku/local step share, and retries per task, to set the baseline before any trimming. This turns on a log-audit behaviour over Sampo and plain Claude Co…
- Immediately cut always-loaded and per-turn context — rules, `MEMORY.md` index, `SessionStart` `additionalContext`, and `UserPromptSubmit` Next list — until injected context per turn is under 1 KB and lead tokens per closed task is at most one third of baseline. This turns on `plugin/lib/sampo/core.…
- Add only T-7399’s pre-first-prompt byte budget guard for always-loaded context (`CLAUDE.md` files, rules, `MEMORY.md` index, `SessionStart` additionalContext), with T-5585’s full lead-token baseline as a later phase. This turns on a guard in `plugin/lib/fmguard.py` or `plugin/lib/sampo/workflowlint…
Approaches:
- Hook-ledger: extend `SessionStart` and `UserPromptSubmit` handlers in `plugin/lib/sampo/hooks.py` to emit JSONL events for each context source — rules, `MEMORY.md` index, `additionalContext`, Next list — with session/task/turn ids, bytes, and token estimate; add `plugin/lib/sampo/cost.py` with `bas…
- Offline audit: add `plugin/tests/cost_audit.py` or `plugin/lib/sampo/audit_cost.py` that parses existing Claude Code session logs and `fm replay` fixtures, classifies Sampo vs plain sessions, computes lead tokens per closed task, haiku/local step share, retries, and per-turn injected context, and w…
- Guard-first: implement T-7399’s pre-prompt byte measurement in `plugin/lib/fmguard.py`: before the first prompt, collect `CLAUDE.md` files, rules, `MEMORY.md` index, and `SessionStart` `additionalContext`, compare bytes to a recorded baseline, and fail `plugin/tests/bench_hooks.py` or `plugin/tests…
- Context diet: change `plugin/lib/sampo/core.py` / `plugin/lib/sampo/lanes.py` to shrink `UserPromptSubmit` Next list, `SessionStart` notes, and `MEMORY.md` index into lazy references; each change must update `.sampo/cost-baseline.json` via `plugin/lib/sampo/cost.py` and pass `plugin/tests/bench_hoo…
Failure modes:
- Double-counting in `plugin/lib/sampo/hooks.py`: `SessionStart` `additionalContext` and `UserPromptSubmit` Next list both re-inject rules or `MEMORY.md` index, so `plugin/lib/sampo/cost.py` reports injected context over 1 KB even when the raw sources are small; events need source dedupe or stable co…
- Wrong task boundary in `plugin/tests/cost_audit.py`: retries and lead tokens are attached to sessions or turns instead of closed-task completion events, so `lead_tokens_per_closed_task` is inflated or zero and `.sampo/cost-baseline.json` cannot drive the one-third target.
- Ratchet not enforced: `plugin/lib/sampo/workflowlint.py` or `plugin/tests/bench_hooks.py` reads `.sampo/cost-baseline.json` but only warns, or first run auto-writes the current ~18 KB state as baseline, so T-7399’s fail gate never blocks growth.
- Meter mismatch in `plugin/lib/sampo/cost.py`: byte counters are used for the lead-token target, or rough token estimates are used for the 1 KB context gate, so T-5585’s token cut and T-7399’s byte budget disagree; byte and token counters must be tracked separately per context source.
## Dissent
- [x] rival reading: Build an offline Sampo cost/context ratchet for T-5585 + T-7399: capture pre-prompt and per-turn injected context from hooks/logs, baseline this week, and fail a gate when the recorded budget regresses, without live Claude benchmark runs. This turns on `plugin/lib/sampo/hooks.py`, `.sampo/tasks/`, … — answered: adopted: the offline ratchet on the existing bar file is the core of the chosen approach, but it measures the repo's own files and hook outputs, not live capture, for: rival reading: Build an offline…
- [x] rival reading: Produce a one-week offline report from existing session logs: fixed context per session, context injected each turn, lead tokens per closed task, haiku/local step share, and retries per task, to set the baseline before any trimming. This turns on a log-audit behaviour over Sampo and plain Claude Co… — answered: adopted: the baseline must be recorded before any cut, because the lead-token target is a fraction of this week's figure, but it is recorded in the ratchet bar file rather than as a separate report, …
- [x] rival reading: Immediately cut always-loaded and per-turn context — rules, `MEMORY.md` index, `SessionStart` `additionalContext`, and `UserPromptSubmit` Next list — until injected context per turn is under 1 KB and lead tokens per closed task is at most one third of baseline. This turns on `plugin/lib/sampo/core.… — answered: rejected: cutting everything at once has no measured cut per lever, which breaks the rule that each lever lands with its own measured cut, and it risks the rules and memory index without proof that t…
- [x] rival reading: Add only T-7399’s pre-first-prompt byte budget guard for always-loaded context (`CLAUDE.md` files, rules, `MEMORY.md` index, `SessionStart` additionalContext), with T-5585’s full lead-token baseline as a later phase. This turns on a guard in `plugin/lib/fmguard.py` or `plugin/lib/sampo/workflowlint… — answered: rejected: the batch reading closes both members done in T-8291, so deferring the lead-token baseline leaves T-5585 unverified; the guard-only path is kept as the fallback if option 1 proves too large…
- [x] rival approach: Hook-ledger: extend `SessionStart` and `UserPromptSubmit` handlers in `plugin/lib/sampo/hooks.py` to emit JSONL events for each context source — rules, `MEMORY.md` index, `additionalContext`, Next list — with session/task/turn ids, bytes, and token estimate; add `plugin/lib/sampo/cost.py` with `bas… — answered: rejected: a new JSONL ledger adds writes to the hook hot path and a new cost module, and the gate can measure the same bytes directly from the files and hook outputs, for: rival approach: Hook-ledger…
- [x] rival approach: Offline audit: add `plugin/tests/cost_audit.py` or `plugin/lib/sampo/audit_cost.py` that parses existing Claude Code session logs and `fm replay` fixtures, classifies Sampo vs plain sessions, computes lead tokens per closed task, haiku/local step share, retries, and per-turn injected context, and w… — answered: rejected: session logs are not present in the repository and are not deterministic, so a log parser cannot be a runnable gate under test_lanes; the one-time log baseline is covered by the adopted bas…
- [x] rival approach: Guard-first: implement T-7399’s pre-prompt byte measurement in `plugin/lib/fmguard.py`: before the first prompt, collect `CLAUDE.md` files, rules, `MEMORY.md` index, and `SessionStart` `additionalContext`, compare bytes to a recorded baseline, and fail `plugin/tests/bench_hooks.py` or `plugin/tests… — answered: rejected: placing the byte measure in `plugin/lib/fmguard.py` and failing `bench_hooks.py` splits it from the self-change ratchet and from the test_lanes runner that the criteria use, for: rival appr…
- [x] rival approach: Context diet: change `plugin/lib/sampo/core.py` / `plugin/lib/sampo/lanes.py` to shrink `UserPromptSubmit` Next list, `SessionStart` notes, and `MEMORY.md` index into lazy references; each change must update `.sampo/cost-baseline.json` via `plugin/lib/sampo/cost.py` and pass `plugin/tests/bench_hoo… — answered: adopted: the cuts are the levers this batch needs, but each one lands only after the ratchet has recorded its baseline and only with its own measured cut; the new cost.py and cost-baseline.json files…
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, blocked, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The la…
- T-6815 [FEATURE L, active, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a …
- T-6712 [FEATURE S, done, 2 steps] Batch: Catch it earlier (T-3929): no test ran …; Catch it earlier (T-4445): the survey, …
- decision 2026-11-28: [costly] Native arm of the 5-task benchmark: plain Claude Code on Opus 5.5 at high effort (the user's own default), safe mode, given the same pre-wo…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, pl…
## Measurements
always-loaded bytes gated: none -> 4 recorded bars (rules 6225, claude_md 390, memory_index 12589, session_start 1500), enforced by fm doctor (measured: python3 plugin/tests/run.py test_docs -k AlwaysLoadedBudget, 6 tests OK). lead tokens per closed task: unchanged, T-5585 cut deferred to T-9635
