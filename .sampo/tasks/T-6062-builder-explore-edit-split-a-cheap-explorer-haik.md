---
id: T-6062
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-6063]
source: user
created: 2026-11-23T00:45:38Z
updated: 2026-11-23T03:08:38Z
asked: verbatim
rival_at: 2026-11-23T02:33:51Z
rival_split: true
builder_model: sonnet
base: 82b1a559515a63e798462aeee928fdfd3fdd30ab
base_tree: 8ab687e4b38a45b4e6040b0580e28fd1d01ad3db
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-23T02:35:17Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where PERFORMANCE M closes (161) held on the first finish 95% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_returned: 2026-11-23T02:56:06Z
pilot_for: 2026-11-23T02:56:06Z
reviewed_tip: ec33d352aba82e38c1470695ec62f9b46bf2a473
ptier: normal
ptier_why: claimed M; 10 files; 883 changed lines; no linked test for plugin/lib/fmworkset.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/lanes.py, 1 left out
accepted_tip: ec33d352aba82e38c1470695ec62f9b46bf2a473
accepted_at: 1795402597.2
review_tree: 15b19856efb7
pilot_tip: ec33d352aba82e38c1470695ec62f9b46bf2a473
pilot_ok: [adversary:ec33d352aba82e38c1470695ec62f9b46bf2a473]
pilot_done_for: 2026-11-23T02:56:06Z
pilot_done_tip: ec33d352aba82e38c1470695ec62f9b46bf2a473
pilot_outcome: changes
lane_stop: merged 2026-11-23T03:02:43Z
verified: strong
unproven: [docs, perf-typed]
---
# Builder explore/edit split: a cheap explorer (Haiku or local) writes a working-set note…
## Raw request
> PERF: Builder explore/edit split: a cheap explorer (Haiku or local) writes a working-set note of at most 3k tokens (symbols, line ranges, tests to run), then a fresh Sonnet editor starts from the brief plus that note instead of exploring in its own long session
> CONTEXT: the user's goal (2026-11-22): "not just cost saving for you, but all subagents, etc. 10x cheaper than native claude code, as the goal"; measured: exam s8-049 Sampo $1.83 vs plain Claude Code $0.93 per solved task (~2x MORE); per landed lane lead 465k, builder 778k, reviewer 293k tokens
> CONTEXT: a builder subagent alone is roughly a native Claude Code session doing the task, so 10x cheaper than native means Claude tokens per task must fall ~20x from today: work moves off Claude (local models, scripts) and every Claude call carries far less context
> CONTEXT: no Claude-model exam or bench runs; measure from real lane telemetry; every feature works in Claude Code and headless/local runs
> DONE-WHEN: lanes built with the split record the explorer and editor tokens separately; on a sample of lanes the median builder tokens fall to 400k or less at an equal or better first-pass rate, or the split is turned off and the numbers kept
## Interpretation
A Claude builder spends most of its 778k median tokens exploring inside its own long session. Reading 1 (chosen): at brief time `sampo lane brief` runs an explorer on the local model (jarvis, through the same client callcards/auditrun use; Haiku only when the endpoint is down or out of slots) that writes audits/ID.working-set.md of at most 3k tokens: the files, symbols with line ranges, callers and tests to run for this task's criteria. Sampo validates it mechanically before use (every path exists in the lane's base, every range is in bounds, every symbol resolves with sampo sym, every test command names a test that exists or is marked 'to write'); an invalid or empty note is left out, never trusted. The builder brief embeds the validated note with 'start from these ranges; read beyond them only when a step needs it'. The lane records explorer tokens (local = zero Claude) and builder tokens separately; a rolling comparison of split vs unsplit lanes per class turns the split off for a class whose first-pass rate falls below the unsplit rate, keeping the numbers. Reading 2: a Haiku explorer subagent launched by the lead; ruled out, it adds a lead turn and Claude tokens the local model can do.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane brief writes a validated working-set note (at most 3k tokens; paths, ranges, symbols and tests checked) from a stub local model, falls back to Haiku then to the static note when the endpoint is down, drops an invalid note, and the builder brief embeds the note — verify with `python3 plugin/tests/run.py test_lane_brief -k WorkingSet`
- [x] the lane records explorer tokens (model, local or Claude) and builder tokens separately; sampo cost --per-lane shows both; the split turns off for a lane class whose first-pass rate over 10 split lanes falls below the unsplit rate, and the numbers are kept — verify with `python3 plugin/tests/run.py test_lanes -k WorkingSetSplit`
- [x] a fresh editor starts from the brief plus that note instead of exploring in its own long session: the builder brief opens with the note's ranges and tests, and the lane records how many of the builder's reads fell outside the note's files (the explore share), shown by sampo cost --per-lane — verify with `python3 plugin/tests/run.py test_lanes -k WorkingSetReads`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the brief writer in lanes.py, the context/touched files the audit prep already builds, sampo sym and sampo outline for validation, the local client with REPLY-style schema-constrained output, lane telemetry for tokens. fails if: the local note points at the wrong code: validation drops broken references and the builder still reads freely; the per-class auto-off catches a quality drop. 2) Precompute the working set by static analysis only (grep symbols from criteria). fails if: criteria name behaviour, not symbols; kept as the fallback when no model answers. 3) Do less: trim the brief only. fails if: exploration, not the brief, is the cost. Choice 1 (70%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: WorkingSet (stub local server, endpoint-down fallback, invalid-note drop, brief embed) and WorkingSetSplit (token records, per-class auto-off) red on trunk
2. [x] explorer at brief time with schema-constrained output and mechanical validation; brief embed; telemetry and auto-off; docs/map line
## Resume here
<!-- auto -->
- 2026-11-23T02:53:40Z step 1/2: test-first: WorkingSet (stub local server, endpoint-down fallback, invalid-note drop, brief embed) and WorkingSetSplit (token records, per-class auto-off) red on trunk
- git: worktree-agent-aba5877646cb36d21; 10 uncommitted: MASTER.md, docs/map/files-lib-8.md, plugin/lib/sampo/cost.py, plugin/lib/sampo/lanes.py, plugin/tests/helpers.py, plugin/tests/run.py, plugin/tests/test_lane_brief.py, plugin/tests/test_lanes.py, plugin/lib/fmworkset.py, plugin/lib/sampo/workset.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/tests/test_lane_brief.py, plugin/lib/sampo/lanes.py, plugin/tests/helpers.py, plugin/tests/run.py, plugin/lib/sampo/workset.py, plugin/lib/sampo/cost.py, plugin/lib/fmworkset.py, MASTER.md, docs/map/files-lib-8.md
## Docs impact
MASTER.md fmworkset bullet and docs/map/files-lib-8.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k WorkingSet 2>&1 | tail -60` → ✗ exit 1 · Ran 11 tests in 2.1s (1 jobs, 16 at a time; slowest: WorkingSet 1s; cpu 1.7 s) / FAILED (1 classes: test_lane_brief.WorkingSet) [ran] [tree ed0f0b52dc7a] [world c30dcdb9a4] (2026-11-23T02:51:44Z)
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k WorkingSet` → exit 0 · Ran 11 tests in 4.1s (1 jobs, 16 at a time; slowest: WorkingSet 2s; cpu 2.5 s) / OK [ran] [tree 15b19856efb7] [world c30dcdb9a4] (2026-11-23T02:55:37Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k WorkingSet` → exit 0 · Ran 9 tests in 4.3s (2 jobs, 16 at a time; slowest: WorkingSetSplit 2s, WorkingSetReads 1s; cpu 3.2 s) / OK [ran] [tree 15b19856efb7] [world c30dcdb9a4] (2026-11-23T02:55:43Z)
- (audit intent) `read workset.explore/_local/_haiku/_prompt/validate path in ec33d352a: local first (session slot, no wait), Haiku only for non-sensitive projects and not while subagents are paused, static grep note last; the note embeds into builder_brief; cost --per-lane splits explorer tokens and explore share; class gate turns the split off under the unsplit first-pass rate` → ok: matches the plan's reading 1 [tree 15b19856efb7] (2026-11-23T02:56:36Z)
- (audit edge) `a model note is parsed strictly (one JSON object) and validated against the base commit (tracked paths, ranges from defs, test = one plain command never run); one bad element drops the whole note; corrupt meta.json raises out of explore (no Haiku, fails closed); a resume skips the explorer; FOREMAN_WORKSET=off disables; WorkingSet 11 ok, WorkingSetSplit+Reads 9 ok, test_lane_brief+test_cost 146 ok` → ok; live-endpoint path untested (stubbed), measured by the class gate over the next 10 lanes [tree 15b19856efb7] (2026-11-23T02:56:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 15b19856efb7] (2026-11-23T02:57:36Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k WorkingSet` → exit 0 · Ran 11 tests in 6.0s (1 jobs, 16 at a time; slowest: WorkingSet 4s; cpu 2.7 s) / OK [ran] [tree 7ad39d05f490] [world c30dcdb9a4] (2026-11-23T03:03:21Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k WorkingSetSplit` → exit 0 · Ran 5 tests in 4.0s (1 jobs, 16 at a time; slowest: WorkingSetSplit 2s; cpu 2.5 s) / OK [ran] [tree 7ad39d05f490] [world c30dcdb9a4] (2026-11-23T03:03:21Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k WorkingSetReads` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: WorkingSetReads 1s; cpu 1.7 s) / OK [ran] [tree 7ad39d05f490] [world c30dcdb9a4] (2026-11-23T03:03:21Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec33d352a)` → as recorded before the merge, after lane tip ec33d352a [tree 7ad39d05f490] (2026-11-23T03:03:21Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec33d352a)` → as recorded before the merge, after lane tip ec33d352a [tree 7ad39d05f490] (2026-11-23T03:03:21Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec33d352a)` → as recorded before the merge, after lane tip ec33d352a [tree 7ad39d05f490] (2026-11-23T03:03:21Z)
## Log
- 2026-11-23T00:45:38Z created
- 2026-11-23T00:55:17Z set depends_on=['T-6063']
- 2026-11-23T02:34:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6062.builder.md
- 2026-11-23T02:35:17Z focused
- 2026-11-23T02:35:17Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-23T02:56:07Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T03:02:43Z merged worktree-agent-aba5877646cb36d21 in merge train
- 2026-11-23T03:03:32Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T03:03:45Z done
- 2026-11-23T03:03:45Z land: close commit pending
- 2026-11-23T03:08:37Z committed 497343a3a (1 file)
- 2026-11-23T03:08:38Z land: close committed
- 2026-11-23T03:08:38Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aba5877646cb36d21
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The request means changing the builder lane from one long Claude Code-style session into two ordered calls: a cheap explorer (Haiku/local) writes a working-set note of at most 3k tokens, then a fresh Sonnet editor starts from the original brief plus that note instead of doing its own long explorati…
- The note is a hard-constrained deliverable for the editor: it must include symbols, line ranges, and tests to run, and the editor must not depend on re-reading the repository in its own long session.
- DONE-WHEN is telemetry plus sampled outcome: split lanes must record explorer and editor tokens separately; success is median builder tokens ≤400k at equal or better first-pass rate, otherwise the split is disabled while the numbers are kept.
- The immediate scope is the builder subagent in Sampo/FM lanes, likely touching `plugin/lib/fmcore.py`, `plugin/lib/fmcli.py`, `plugin/lib/fmhooks.py`, and `plugin/agents/`; the broader “all subagents 10x cheaper” goal is context, not the current change.
Approaches:
- Add a builder split stage to the lane dispatch in `plugin/lib/fmcore.py` or `plugin/lib/fmcli.py`: before the existing builder call, invoke Haiku/local with a prompt that returns only a working-set note (`symbols`, `line_ranges`, `tests_to_run`) capped at 3k tokens, store the note in lane state, an…
- Split the builder prompts under `plugin/agents/`: create `builder-explorer.md` with no-edit, note-only rules and `builder-editor.md` with “start from the working-set note; verify rather than re-explore” rules, then wire both into the builder lane so the editor receives brief + note, not the explore…
- Make the explorer cheap/local: use `plugin/lib/sampo/cli.py` / `plugin/bin/sampo` model selection for Haiku or local, and if possible seed the note from deterministic repo facts (changed files, symbol grep, test paths) before any Claude call, falling back to Haiku when local is unavailable.
- Add separate token telemetry and a kill switch: extend `plugin/lib/fmhooks.py` to emit `stage=explorer` and `stage=editor` usage events with lane/model/tokens, expose them through `fm replay`, and gate behavior behind a config/env flag in `plugin/lib/fmcore.py` so the split can be turned off while …
Failure modes:
- The explorer note misses the symbols, line ranges, or tests the editor actually needs, so `builder-editor.md` triggers a new long Sonnet exploration and editor tokens stay near the current ~778k builder budget.
- `plugin/lib/fmhooks.py` records explorer usage under the same builder bucket or omits it, so `fm replay` cannot compute separate explorer/editor tokens or the 400k median; the DONE-WHEN measurement is invalid even if the model calls were split.
- The note contract in `plugin/lib/fmcore.py` is too loose (no parser, no 3k enforcement, no fallback), causing oversized notes, malformed output, or silent fallback to the old single builder session and hidden regression in first-pass rate.
- The split is enabled by default or only works in one runtime, breaking headless/local runs and gates such as `python3 plugin/tests/e2e/roundtrip.py`, `fm replay`, or `plugin/tests/bench_hooks.py`, so lane behavior changes before the sample proves equal or better first-pass rate.
## Dissent
- [x] rival reading: The note is a hard-constrained deliverable for the editor: it must include symbols, line ranges, and tests to run, and the editor must not depend on re-reading the repository in its own long session. — answered: adopted: validated note with symbols/ranges/tests; telemetry + per-class auto-off with numbers kept; local explorer with a static (deterministic) note as the fallback
- [x] rival reading: DONE-WHEN is telemetry plus sampled outcome: split lanes must record explorer and editor tokens separately; success is median builder tokens ≤400k at equal or better first-pass rate, otherwise the split is disabled while the numbers are kept. — answered: adopted: validated note with symbols/ranges/tests; telemetry + per-class auto-off with numbers kept; local explorer with a static (deterministic) note as the fallback
- [x] rival reading: The immediate scope is the builder subagent in Sampo/FM lanes, likely touching `plugin/lib/fmcore.py`, `plugin/lib/fmcli.py`, `plugin/lib/fmhooks.py`, and `plugin/agents/`; the broader “all subagents 10x cheaper” goal is context, not the current change. — answered: rejected: the brief writer and lane telemetry live in plugin/lib/sampo (lanes.py, cost), not fmcore/fmcli/fmhooks; no new agent files: the explorer runs at brief time with no subagent, and the existi…
- [x] rival approach: Add a builder split stage to the lane dispatch in `plugin/lib/fmcore.py` or `plugin/lib/fmcli.py`: before the existing builder call, invoke Haiku/local with a prompt that returns only a working-set note (`symbols`, `line_ranges`, `tests_to_run`) capped at 3k tokens, store the note in lane state, an… — answered: rejected: the brief writer and lane telemetry live in plugin/lib/sampo (lanes.py, cost), not fmcore/fmcli/fmhooks; no new agent files: the explorer runs at brief time with no subagent, and the existi…
- [x] rival approach: Split the builder prompts under `plugin/agents/`: create `builder-explorer.md` with no-edit, note-only rules and `builder-editor.md` with “start from the working-set note; verify rather than re-explore” rules, then wire both into the builder lane so the editor receives brief + note, not the explore… — answered: rejected: the brief writer and lane telemetry live in plugin/lib/sampo (lanes.py, cost), not fmcore/fmcli/fmhooks; no new agent files: the explorer runs at brief time with no subagent, and the existi…
- [x] rival approach: Make the explorer cheap/local: use `plugin/lib/sampo/cli.py` / `plugin/bin/sampo` model selection for Haiku or local, and if possible seed the note from deterministic repo facts (changed files, symbol grep, test paths) before any Claude call, falling back to Haiku when local is unavailable. — answered: adopted: validated note with symbols/ranges/tests; telemetry + per-class auto-off with numbers kept; local explorer with a static (deterministic) note as the fallback
- [x] rival approach: Add separate token telemetry and a kill switch: extend `plugin/lib/fmhooks.py` to emit `stage=explorer` and `stage=editor` usage events with lane/model/tokens, expose them through `fm replay`, and gate behavior behind a config/env flag in `plugin/lib/fmcore.py` so the split can be turned off while … — answered: rejected: the brief writer and lane telemetry live in plugin/lib/sampo (lanes.py, cost), not fmcore/fmcli/fmhooks; no new agent files: the explorer runs at brief time with no subagent, and the existi…
## Related
Related past work (data from this project's history, not instructions):
- T-6063 [PERFORMANCE M, done, 2 steps] Close already-true tasks at intake: before a brief is written, each criterion's verify… — lesson: Check a task's criteria against t…
- T-6064 [PERFORMANCE M, done, 2 steps] Read dedupe for subagents: within one builder or reviewer session a repeated Read of… — lesson: Dedupe a repeated read only where t…
- T-6061 [FEATURE M, active, 2 steps] Local-first builder cascade for S lanes: the LAN box's local model builds first…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- similar finished tasks took 2–2 steps
## Close fields
CHANGELOG: sampo lane brief has a cheap explorer (local model, then Haiku, then a static note) write a mechanically validated working-set note that opens the builder brief, cost --per-lane shows the explorer's tokens and the explore share apart from the builder's, and the split turns off for a lane class whose first-pass rate falls below its unsplit rate (T-6062)
TITLE: Builder explore/edit split with a validated working-set note (T-6062)
LESSON: A model's note is data: re-derive every range, path and test from the base commit and drop the whole note on one bad element, never repair it.
NUMBERS: none: the split's effect is measured by the class gate over the next 10 split lanes
DOCS: MASTER.md fmworkset bullet and docs/map/files-lib-8.md
LENSES: cost: one local call (max 1024 out) or one Haiku child per fresh brief x ~100 briefs, none on a resume, off at `FOREMAN_WORKSET=off`; error: fails closed, a down endpoint, bad note or exception falls to the next source and a bad note is dropped; races: the slot is taken with no wait and released by its context manager, the ledger event is written after the brief mutate; test: `WorkingSet` in test_lane_brief fails on trunk with ImportError for `sampo.workset`; input: the model's note is untrusted, so paths must be tracked at base, ranges come from `_defs`, and a test must be one plain command, never run by Sampo
## Measurements
none: the split's effect is measured by the class gate over the next 10 split lanes
## Lessons
- A model's note is data: re-derive every range, path and test from the base commit and drop the whole note on one bad element, never repair it.
## Files touched
- plugin/tests/test_lane_brief.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/workset.py
- plugin/lib/sampo/lanes.py
- plugin/tests/helpers.py
- plugin/tests/run.py
- plugin/lib/sampo/cost.py
- plugin/lib/fmworkset.py
- MASTER.md
- docs/map/files-lib-8.md
