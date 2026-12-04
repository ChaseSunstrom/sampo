---
id: T-9657
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T19:56:17Z
updated: 2026-12-03T18:44:39Z
asked: derived
---
# Cost fixes close only on a measured drop in the all-in bill. Found 2026-12-01: of 93…
## Raw request
> FEATURE: cost fixes close only on a measured drop in the all-in bill. Found 2026-12-01: of 93 closed tasks since 2026-11-22 touching cost, tokens or models, 6 recorded a measured before/after; the meter omits the runner's headless lanes (USD 221/day) and mis-assigns lead spend, so per-unit wins (builder 0.97x native) hid a total that rose (1 day 7.3x vs 7 days 4.1x native per landed lane). (1) sampo cost --all-in: every transcript (lead, its subagents, runner lanes, lane subagents, agent worktrees), deduped by message id, priced by model-prices.json, per landed lane and per day; fold with T-6071 if it lands first. (2) A cost or token task's close needs a before/after from it (a test passing is not enough). (3) A daily ratchet: all-in USD per landed lane rising 20% over the 7-day median files a FIX naming the bucket that grew.
## Interpretation
Reading 1 (chosen): three linked pieces that make the cost meter the all-in bill and make cost work answer to it. (1) `sampo cost --all-in`: a new reader over EVERY transcript family (the lead's folder, its subagents, the runner's headless lanes, lane subagents, agent and wf worktrees, and the /tmp session families), one usage row per message id (a message id seen in two files counts once), each row priced by model family from plugin/data/model-prices.json, rolled up per landed lane (trunk `Merge T-X` commits, as per_lane counts them) and per day, with a bucket split (lead, builder, reviewer, fixer, runner headless, subagents, unattributed) so a rise names its bucket. It reuses cost.per_lane and cost.vs_native pricing and folds in T-6071 (headless children) since the all-in walk covers them. (2) A close gate: a task that touches cost, token or model files (cost.py, eco.py, models.py, model-prices.json, targets.json cost rows) or is typed by its title as cost work cannot close without a measured all-in before/after in its Measurements section (the same before/after-with-regain mechanism measure.gain/regain gives pipeline tasks: before = the days ahead of creation, after = from the landing day on; a task not landed yet closes with the pending line the regain fills in at landing). A passing test is not enough. (3) A daily ratchet: the targets machinery gets one row whose actual is all-in USD per landed lane over the last day and whose bar is 1.2 times the 7-day median; a breach files the usual `Outcome target regressed:` FIX whose note names the bucket that grew most. Reading 2 (ruled out): only report the all-in figure and leave gates alone, because the finding is that per-unit wins hid a rising total, so a meter nobody is made to read changes nothing. Reading 3 (ruled out): changing how lanes are run to cut cost, because that is the work this gate polices, not this task.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo cost --all-in prices every message once across the lead, subagent, runner headless lane and agent-worktree transcript families (a message id repeated in two files counts once, a model with no price is never $0) and rolls up USD per landed lane, per day and per bucket — verify with `python3 plugin/tests/run.py test_cost_allin.AllIn`
- [ ] a task touching cost, token or model files cannot close without an all-in before/after in its Measurements (a passing test alone is refused; a task not yet landed closes with the pending line, filled at landing) — verify with `python3 plugin/tests/run.py test_cost_allin.CloseGate`
- [ ] the daily ratchet files an Outcome target regressed FIX naming the bucket that grew when all-in USD per landed lane rises 20 percent over the 7-day median, and files nothing at 19 percent — verify with `python3 plugin/tests/run.py test_cost_allin.Ratchet`
- [ ] the sampo cost --all-in verb prints (text and --json) the all-in USD per landed lane, its bucket split and the days covered, and refuses an unpriced model rather than printing $0 — verify with `python3 plugin/tests/run.py test_cost_allin.Cli`
## Non-goals
## Approach (options → choice → why)
Option 1: one new module plugin/lib/sampo/allin.py holding the transcript walk, dedupe by message id, pricing and per-lane/per-day/per-bucket rollup, wired as `sampo cost --all-in [--days N] [--json]`; the close gate as one blocker in core.done_blockers that reads measure.gain-style before/after from allin; the ratchet as one targets.json row plus a heavy reader in targets.py. Likely outcome: three small seams on existing machinery, each testable with synthetic transcript folders; the walk is the only heavy part and runs under the heavy-reader deadline. Option 2: use-what-exists: extend cost.per_lane and vs_native with the missing folders and headless children and add no module. Likely outcome: per_lane keys lanes by task from lane events and a lead share by time overlap, so a runner headless lane with no lane event would stay unattributed and the dedupe by message id would still be missing; fine for a per-role median, wrong for a total that must equal the bill. Option 3: do-less: only the --all-in report (piece 1) and file the gate and ratchet as follow-ups. Fails if: the user's finding repeats, a cost task closing on a green test while the total rises, which is exactly the miss this captured. Option 4: price from the provider's usage export instead of transcripts. Fails if: no such export exists offline here and the lane transcripts are the only per-lane record. Choice 1 (70%): a new reader keeps per_lane's per-role medians untouched (many callers and tests) while the all-in total gets its own dedupe and full folder coverage; the gate and ratchet reuse gain/regain and targets, so no new mechanism is invented.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: test_cost_allin with AllIn, CloseGate and Ratchet classes over synthetic transcript folders (lead, subagent, runner lane, agent worktree, a duplicated message id, an unpriced model) and a synthetic ledger of landings; all three fail today because plugin/lib/sampo/allin.py and the flag do not exist  <- CURRENT
2. [ ] Build allin.py: walk every transcript family (reuse cost.project_folders plus the runner's lane folders and the /tmp session families, found by measuring which folders hold the headless spend), dedupe by message id, price through cost.prices/usd, roll up per landed lane, per day and per bucket; wire `sampo cost --all-in` with --json and --days, and fold T-6071's headless children into it (note it on T-6071)
3. [ ] Close gate: a cost, token or model task needs an all-in before/after line in Measurements (before = the days ahead of its creation, after = from its landing day, filled by regain at landing); done_blockers names the missing line and the command that writes it; docs and the lane brief text say so
4. [ ] Ratchet: a targets.json row with a heavy reader (all-in USD per landed lane, last day) against 1.2 times the trailing 7-day median, its note naming the bucket with the largest rise; the existing self-check files the FIX; a breach test and a below-bar test
5. [ ] Measure the real meter once (before this lands there is no all-in figure: record the first reading and the gap against the old per-lane meter, including the runner's headless dollars per day) in Measurements; update the docs map for cost; run the full gates and one review pass
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost_allin.AllIn` → ✗ exit 1 · run.py: no test matches test_cost_allin.AllIn [ran] [world c30dcdb9a4] (2026-12-03T18:44:39Z)
- (ac 2) `python3 plugin/tests/run.py test_cost_allin.CloseGate` → ✗ exit 1 · run.py: no test matches test_cost_allin.CloseGate [ran] [world c30dcdb9a4] (2026-12-03T18:44:39Z)
- (ac 3) `python3 plugin/tests/run.py test_cost_allin.Ratchet` → ✗ exit 1 · run.py: no test matches test_cost_allin.Ratchet [ran] [world c30dcdb9a4] (2026-12-03T18:44:39Z)
- (ac 4) `python3 plugin/tests/run.py test_cost_allin.Cli` → ✗ exit 1 · run.py: no test matches test_cost_allin.Cli [ran] [world c30dcdb9a4] (2026-12-03T18:44:39Z)
## Log
- 2026-12-01T19:56:17Z created
## Follow-ups captured
