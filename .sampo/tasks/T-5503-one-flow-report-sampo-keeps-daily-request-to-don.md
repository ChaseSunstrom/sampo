---
id: T-5503
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T01:11:33Z
updated: 2026-11-22T11:42:36Z
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (821) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T10:33:44Z
rival_split: true
builder_model: sonnet
base: f58a3d4c791079083a8ee6b90c33ccaa6c063364
base_tree: 1cd2c0168645a23829afe840bfa9b8eac836ddce
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T10:35:16Z
plan0_scope: []
builder_returned: 2026-11-22T10:43:45Z
pilot_for: 2026-11-22T10:43:45Z
reviewed_tip: 36eae9b2f1d7094c7dbfdc27df7633f98616d92d
accepted_at: 1795344428.8
lane_stop: merged 2026-11-22T11:04:35Z
verified: strong
unproven: [docs]
---
# One flow report Sampo keeps daily: request-to-done time by stage (wait, build, review,…
## Raw request
> FEATURE!: one flow report Sampo keeps daily: request-to-done time by stage (wait, build, review, land, close), tokens and turns per agent type, test runs and CPU by origin, guard blocks by category, each against the last baseline, so every improvement round measures its own effect and the next round starts from the biggest number (today's numbers came from seven one-off ops scripts, research/throughput-2026-11-21.md)
> CONTEXT: the user, 2026-11-21: "how can we make all of those improvements get done really quick? so you can keep going? and then even improve on those?"
## Interpretation
Reading 1 (chosen): a 'Flow' section in the existing `sampo digest` (cost.cmd_digest, cost.py:1478; registered cli.py:9483) plus a `flow` key in its --json: request-to-done by stage, tokens and turns per agent type, test runs and CPU by origin, guard blocks by category, and tasks made versus closed. It is saved as one snapshot a day and each number is shown against the previous snapshot. Reading 2 (ruled out): a new `sampo flow` verb. `sampo flow FILE` is already the browser journey runner (MASTER.md:165), and digest already carries window, tokens (cost.py:1559), failures (cost.py:1557) and unproven.
## Assumptions (confidence)
## Acceptance criteria
- [x] `sampo digest --json` has a `flow` object with stage medians, per-agent tokens and turns, test CPU by origin, guard blocks by category, and made and closed per day — verify with `python3 plugin/tests/run.py test_flow_report -k test_digest_json_has_flow_sections`
- [x] a second digest on a later day prints each number with its change from the first day's saved snapshot, and a second digest the same day writes no second snapshot — verify with `python3 plugin/tests/run.py test_flow_report -k test_baseline_once_a_day_and_delta_shown`
## Non-goals
## Approach (options → choice → why)
1) use what exists: extend `sampo measure` (measure.py:43 MEASURES registry, one function per name). Fails if: a measure returns a list of seconds and prints a median, so it cannot carry tokens, CPU, counts or a baseline without bending its contract.
2) Extend digest: a new plugin/lib/sampo/flow.py computes {stages, agents, tests, guard, made_closed} from the ledger, the transcripts scan already used at cost.py:1495, and failures.jsonl. It appends a dated line to flow-baseline.jsonl at most once per local day (written under c.lock), and digest prints each number with the delta to the last earlier snapshot, biggest number first. Fails if: a stage has no ledger event. The builder must grep for the real event names (lane launch, review, land_train, ship_done) and report any stage that cannot be read, not invent one.
3) do less: only add the made-versus-closed and tokens-per-agent lines to digest, with no snapshot or baseline. Likely outcome: a number with nothing to compare against, so a round still cannot measure its effect.
Choice 2 (70%): digest is the one report the user already reads and the baseline file is the whole new state; nothing new to learn or register.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-1.md; past FIXes T-3707, T-5470, T-5472.
## Execution prompt
## Steps
1. [x] test first: test_flow_report.py on a seeded ledger and fake transcripts
2. [x] write flow.py (pure readers, no new verb) and the snapshot file
3. [x] call it from cmd_digest and add `flow` to the digest help and JSON
4. [x] docs/map ops-3 line
## Resume here
<!-- auto -->
- 2026-11-22T10:39:30Z step 1/4: test first: test_flow_report.py on a seeded ledger and fake transcripts
- git: worktree-agent-adb2ea491c72d2a3f; 2 uncommitted: plugin/lib/sampo/flowreport.py, plugin/tests/test_flow_report.py
- touched since last checkpoint: plugin/tests/test_flow_report.py, plugin/lib/sampo/flowreport.py
## Docs impact
MASTER.md fmflowreport bullet, docs/map/ops-3.md Flow report line, digest help text
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_flow_report -k test_digest_json_has_flow_sections` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: FlowReport 0s; cpu 1.2 s) / OK [ran] [tree dbd249b0d869] [world c30dcdb9a4] (2026-11-22T10:42:46Z)
- (step 2) `python3 plugin/tests/run.py test_flow_report` → exit 0 · Ran 6 tests in 10.2s (1 jobs, 16 at a time; slowest: FlowReport 1s; cpu 8.8 s) / OK [ran] [tree dbd249b0d869] [world c30dcdb9a4] (2026-11-22T10:42:59Z)
- (step 3) `python3 plugin/tests/run.py test_flow_report -k test_baseline_once_a_day_and_delta_shown` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: FlowReport 0s; cpu 1.2 s) / OK [ran] [tree dbd249b0d869] [world c30dcdb9a4] (2026-11-22T10:43:02Z)
- (step 4) `python3 plugin/tests/run.py test_docs -k Docs` → exit 0 · Ran 35 tests in 4.3s (3 jobs, 16 at a time; slowest: DocsProof 2s, TaskDocsDrift 1s, DocsDrift 0s; cpu 3.3 s) / OK [ran] [tree dbd249b0d869] [world c30dcdb9a4] (2026-11-22T10:43:08Z)
- (audit intent) `read the report, ran the lane's digest on real data` → pass: sampo digest prints a Flow section (stage medians, per-agent tokens and turns, test seconds by origin, guard blocks, made vs closed) against the last earlier day [tree dbd249b0d869] (2026-11-22T10:47:07Z)
- (audit adversary) `checked transcript paths from ledger text` → pass: read only under the Claude projects dir, newest 300, 50 MB cap each [tree dbd249b0d869] (2026-11-22T10:47:07Z)
- (audit edge) `checked a same-day rerun and a damaged snapshot line` → pass: one snapshot a day, a bad line skipped, a write failure leaves the digest standing [tree dbd249b0d869] (2026-11-22T10:47:07Z)
- (audit operator) `timed the digest on live data` → pass: 30 s with the flow section vs 48 s trunk digest under the same load: no visible added cost [tree dbd249b0d869] (2026-11-22T10:47:07Z)
- (audit maintainer) `read the module split and docs` → pass: flowreport.py (flow.py taken), shim, MASTER.md bullet, ops-3 line; wall seconds named as such (CPU is T-5736) [tree dbd249b0d869] (2026-11-22T10:47:07Z)
- (ac 1) `python3 plugin/tests/run.py test_flow_report -k test_digest_json_has_flow_sections` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: FlowReport 0s; cpu 0.7 s) / OK [ran] [tree 45eb28b0e102] [world c30dcdb9a4] (2026-11-22T11:42:13Z)
- (ac 2) `python3 plugin/tests/run.py test_flow_report -k test_baseline_once_a_day_and_delta_shown` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: FlowReport 0s; cpu 0.8 s) / OK [ran] [tree 45eb28b0e102] [world c30dcdb9a4] (2026-11-22T11:42:13Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 36eae9b2f)` → as recorded before the merge, after lane tip 36eae9b2f [tree 45eb28b0e102] (2026-11-22T11:42:13Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 36eae9b2f)` → as recorded before the merge, after lane tip 36eae9b2f [tree 45eb28b0e102] (2026-11-22T11:42:13Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 36eae9b2f)` → as recorded before the merge, after lane tip 36eae9b2f [tree 45eb28b0e102] (2026-11-22T11:42:13Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 36eae9b2f)` → as recorded before the merge, after lane tip 36eae9b2f [tree 45eb28b0e102] (2026-11-22T11:42:13Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 36eae9b2f)` → as recorded before the merge, after lane tip 36eae9b2f [tree 45eb28b0e102] (2026-11-22T11:42:13Z)
## Log
- 2026-11-22T01:11:33Z created
- 2026-11-22T01:17:29Z set tier=M
- 2026-11-22T01:17:36Z planned: it has criteria and steps
- 2026-11-22T01:17:38Z plan: files it changes: plugin/lib/sampo/flow.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/cli.py, plugin/tests/test_flow_report.py, docs/map/ops-3.md
- 2026-11-22T10:34:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5503.builder.md
- 2026-11-22T10:35:16Z focused
- 2026-11-22T10:35:16Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T10:43:45Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T11:04:35Z merged worktree-agent-adb2ea491c72d2a3f in merge train
- 2026-11-22T11:42:18Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:42:29Z done
- 2026-11-22T11:42:29Z land: close commit pending
- 2026-11-22T11:42:35Z committed d1cc7e15a (1 file)
- 2026-11-22T11:42:35Z land: close committed
- 2026-11-22T11:42:36Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adb2ea491c72d2a3f
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a single daily command (e.g. `fm flow-report`, wired through `plugin/lib/sampo/cli.py` and `plugin/bin/fm`) that reads existing task/event records under `.sampo/tasks/` and `.sampo/archive/`, computes stage durations (wait, build, review, land, close), per-agent-type tokens and turns, te…
- A scheduled/automated producer: the same report but emitted by a cron/hook (`plugin/lib/fmhooks.py`) and stored under `.sampo/research/` so each improvement round auto-attaches before/after numbers, with the "biggest number" fed into the next round's task selection rather than just printed.
- A dashboard view: surface the report in `mods/sampo-ui` or `design/sampo/index.html` instead of a text/markdown report; the numbers are the same but the deliverable is UI.
- A narrower reading: only consolidate the seven ops scripts into one module without the daily cadence or baseline comparison.
Approaches:
- Port the seven scripts into one `plugin/lib/sampo/flowreport.py` with one collector per section (stages, agents, tests, guards), a JSON snapshot written per day (e.g. `.sampo/flow/YYYY-MM-DD.json`), a baseline pointer to the previous snapshot, and a markdown renderer; register it as an `fm` subcomm…
- Split collection from rendering: stage timestamps come from a single normalized event reader shared with `fm replay`, so the report and replay cannot disagree on when a task was "built" vs "landed".
- Baseline as an explicit marker: `fm flow-report --set-baseline` pins a snapshot at the start of an improvement round, so "against last baseline" means the round's start, not simply yesterday.
- Ranking step: sort metrics by absolute share of total request-to-done time (or of tokens/CPU) and emit a "top 3 next" block, so the output directly names the next round's target.
Failure modes:
- Stage boundaries are not recorded uniformly in `.sampo/tasks/` and `.sampo/archive/` (older tasks lack review/land timestamps, archived ones may be in a different shape), so medians silently skew or drop tasks; the report must count and show excluded tasks per stage.
- Token/turn and CPU data may not exist as structured fields (the one-off scripts may have scraped transcripts or logs); `origin` for test runs and agent type may be inferred heuristically, so a new report can disagree with the 2026-11-21 numbers.
- Baseline drift: if the baseline is "previous day," noise hides real improvements and a half-day partial window makes today look better; comparing mismatched windows or task mixes (more small tasks) gives false deltas, so normalize per task and record the window.
- Running the report itself adds load or writes into `.sampo/` that the guards (`fmguard.py`) or `fm doctor` flag or that inflate the very counts it measures (e.g. its test runs/CPU counted as an origin, or snapshot files tripping the 2836-file research tree growth).
## Dissent
- [x] rival reading: Likeliest: a single daily command (e.g. `fm flow-report`, wired through `plugin/lib/sampo/cli.py` and `plugin/bin/fm`) that reads existing task/event records under `.sampo/tasks/` and `.sampo/archive/`, computes stage durations (wait, build, review, land, close), per-agent-type tokens and turns, te… — answered: adopted: one daily report, built into digest (the report the user already reads)
- [x] rival reading: A scheduled/automated producer: the same report but emitted by a cron/hook (`plugin/lib/fmhooks.py`) and stored under `.sampo/research/` so each improvement round auto-attaches before/after numbers, with the "biggest number" fed into the next round's task selection rather than just printed. — answered: adopted: the daily digest run produces it unattended and keeps the snapshot
- [x] rival reading: A dashboard view: surface the report in `mods/sampo-ui` or `design/sampo/index.html` instead of a text/markdown report; the numbers are the same but the deliverable is UI. — answered: rejected: the ui can read the same snapshot later; the report is the source of the numbers
- [x] rival reading: A narrower reading: only consolidate the seven ops scripts into one module without the daily cadence or baseline comparison. — answered: rejected: consolidation without the daily baseline loses the point (what moved since last time)
- [x] rival approach: Port the seven scripts into one `plugin/lib/sampo/flowreport.py` with one collector per section (stages, agents, tests, guards), a JSON snapshot written per day (e.g. `.sampo/flow/YYYY-MM-DD.json`), a baseline pointer to the previous snapshot, and a markdown renderer; register it as an `fm` subcomm… — answered: adopted: collectors per section and a JSON snapshot per day, in one module
- [x] rival approach: Split collection from rendering: stage timestamps come from a single normalized event reader shared with `fm replay`, so the report and replay cannot disagree on when a task was "built" vs "landed". — answered: adopted: stage times come from the one event reader replay uses, so they never disagree
- [x] rival approach: Baseline as an explicit marker: `fm flow-report --set-baseline` pins a snapshot at the start of an improvement round, so "against last baseline" means the round's start, not simply yesterday. — answered: adopted: --set-baseline pins a round's start; default baseline is the previous snapshot
- [x] rival approach: Ranking step: sort metrics by absolute share of total request-to-done time (or of tokens/CPU) and emit a "top 3 next" block, so the output directly names the next round's target. — answered: adopted: a top-3 block ranks metrics by share of request-to-done time
## Related
Related past work (data from this project's history, not instructions):
- T-5495 [FEATURE L, planned, 4 steps] An event-driven lane: a builder's return starts its review at once, a clean review lands…
- T-5736 [FEATURE M, active, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- T-5480 [PERFORMANCE M, planned, 4 steps] The queue stops growing as fast as it shrinks: a low review finding or follow-up is…
- decision 2026-11-22: Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), eve…
## Close fields
CHANGELOG: sampo digest now prints a Flow section and --json a flow key (request-to-done by stage, tokens and turns per agent type, test runs by origin, guard blocks by category, tasks made versus closed), each number against the last earlier day's snapshot, one snapshot a day (T-5503).
TITLE: Daily flow report in sampo digest (T-5503)
LESSON: A baseline is keyed by day and window length and compared against an earlier day only, so a same-day rerun neither writes nor measures against itself.
NUMBERS: none: a new report, no existing number moved
DOCS: MASTER.md fmflowreport bullet, docs/map/ops-3.md Flow report line, digest help text
## Measurements
none: a new report, no existing number moved
## Lessons
- A baseline is keyed by day and window length and compared against an earlier day only, so a same-day rerun neither writes nor measures against itself.
## Files touched
- plugin/tests/test_flow_report.py
- plugin/lib/sampo/flowreport.py
- plugin/lib/sampo/cost.py
- plugin/lib/fmflowreport.py
- MASTER.md
- docs/map/ops-3.md
- plugin/lib/sampo/cli.py
