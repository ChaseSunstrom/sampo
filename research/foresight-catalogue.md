# Foresight catalogue (T-10631)

Brief, verbatim (2026-12-03): "And way better foresight, knowledge about the codebase, side effects, etc." This catalogue covers three subjects: foresight (seeing a change's effects before it lands), codebase knowledge (hidden rules a change can break), and side-effect prediction (what a change reaches beyond its own files).

Scope: research only. No repository code was edited. Lane worktree: foreman/T-10631. Slate rows are filed by the lead, which replaces the T-NEW-n ids.

Method: ledger counts were taken from `ledger.jsonl` (live, 2026-11-01 onward) plus `archive/ledger-2026-09.jsonl` and `archive/ledger-2026-10.jsonl`, read-only, with scripts. Logs read: `failures.jsonl`, `predictions.jsonl`, `misses.cache.json`, `foresight-warn.json`. The join of left-outs to what the builder ran uses task id and time order only. Nothing in the ledger records that pairing, so every join below is heuristic and flagged as such.

## Mining

### Counts by ledger kind

| Kind | Events | Distinct tasks | Notes |
|---|---|---|---|
| lane_train_red (merge-train left-outs) | 450 | 330 | 316 in Nov, 134 in Dec 1-13 |
| capability_miss | 92 | 55 | module 77, command 7, none 7, plugin 1; name `pytest` 48 on 26 tasks |
| miss_resolved | 1 | 1 | the only one in the whole ledger |
| tool_proved | 0 | 0 | never logged (also grant_queued 0) |
| gate_refused | 12,617 | 1,429 | land 5,569, finish 4,832, accept 2,216 |
| lane_train_shape_cull | 182 | | 48 carry `files` |
| trunk_red_sighting | 189 | | all in Dec |
| trunk_red_shape | 90 | | 0 carry `files` |
| lane_red_after_merge | 22 | | |
| lane_revert_conflict | 40 | | lane_reopened_by_revert 6 |
| lane_leftover | 885 | | unlanded 554, awaiting-land 217, kept 114 |
| ran_red (what each builder ran) | 33,917 | | only since 2026-12-04 (10 days) |
| foresight_meter | 1 | | 2026-12-08 row only, no writer in plugin/ |
| miss (user-steer misses) | 193 | | Nov 96, Dec 97 |
| failures.jsonl rows | 4,326 | 1,205 | 1,073 with no task |
| predictions warning rows | 69 | | date 59, cochange 10 |

Git: 37 commits since 2026-11-01 have a subject starting "Revert" on this lane's history.

### Top recurring causes (counts and example task ids)

1. **Merge-train left-outs.** 450 lane_train_red events on 330 tasks. 240 were blamed on "shape bisection" (188 tasks, e.g. T-5838, T-5766, T-3360). The failing class `test_fast_equiv` appears in 98 red lists on 42 tasks (e.g. T-3906, T-3843, T-3842). The events carry no `rule` for 443 of 450 (only 7 are stamped `stale-hand-typed-list`).
   - Join, Dec 4-13 only (ran_red starts 2026-12-04): of 63 left-outs with a named class, 33 had a full `run.py` in the task's own ran_red rows before the red, and the class was still red at the train. That points at combined-lane interaction, not a lane's own failure. 24 had the failing module named in a ran command. 4 had no ran_red rows. 2 had only narrower runs that never named the module.
2. **Close-gate refusals.** 12,617 rows on 1,429 tasks, about 8.8 refusals per task. By gate: close:fields 2,150 (90 tasks, about 24 rows per task), accept:gaps 1,525 (592 tasks), close:changelog 1,051 (727 tasks), close:lesson 703, close:docs 625, close:run 898, close:other 1,177, close:why_not_caught 356, close:commit 349.
   - Repeats: the top five tasks account for 685 refusals (5.4%): T-5909 173, T-6609 133, T-5907 127, T-5841 126, T-5880 126. In T-5909, 125 of 173 are the same refusal, "its audits predate the lane tip 939b865ca: review it again".
   - Rate: Nov 23-30 had 5,039 rows and Dec 1-13 had 7,578, about 600 a day in both. The series is spiky (Dec 9: 1,257). It is not growing.
3. **Capability misses that never resolve.** 92 capability_miss rows on 55 tasks (e.g. pytest misses on T-2413, T-5686, T-5584). miss_resolved: 1. tool_proved: 0. Code: the PostToolUse path that resolves a miss only runs for the main thread (`mine = p and not pl.get("agent_id") and not _oneoff()`, hooks.py:8957), and miss.on_pass (miss.py:113) is called only from there. Builders run as subagents, so their passing runs cannot resolve a miss. This is the likely cause and is not yet verified in a run. Confidence: medium-high.
4. **Commands that fail the same way.** failures.jsonl: "command timed out after N s" 327 rows, "python3: can't open file 'run.py'" 228 (a wrong working directory), "cat: T-N.builder.md: no such file" 136, "fm doctor: failed" 42, and 38 sed expression errors. Most concentrated tasks: T-6231 34 rows, T-5960 29. ran_red rows carry no duration, so a timeout cannot be predicted from history.
5. **Trunk reds after merge and reverts.** trunk_red_sighting 189, all in Dec, led by `test_fast_equiv` (187 mentions) and `test_lanes` (178). lane_red_after_merge 22 (test_board_verbs 7). lane_revert_conflict 40 (test_guard 15, test_docs 15; e.g. T-3398, T-2282). 37 Revert commits on this lane's history.

### Foresight recall and precision (the foresight's own numbers)

- foresight_meter, one row on 2026-12-08: left_out 302, caught 46, recall 15.2%, cards shown 3, all 3 false (rate 1.0). The row is not written by any code in plugin/ (grep finds the name nowhere under plugin/), so the meter is not running.
- Warnings (predictions.jsonl): date warnings 59 filed, 54 scored, 40 hit (74%). Cochange warnings 10 filed, 9 hit of 10 scored.
- Warning skips: 46 in all. 35 are rate caps ("rate: # of its captures dropped since one was confirmed"), 11 are "probe: the code shows no link". The rate cap binds more often than the signal is weak.
- Known-gap table: escape-gaps.json name patterns match 230 of 2,771 red-class mentions (8%) (escapegap.py:59, rule_of). escapegap.py:20 (LOOKBACK_D = 7) reads only the last week of escapes, so the 330 left-out tasks are mostly out of its reach.

### User-steer misses (misses.cache.json, 30-day report, total 555)

R8 "not visible" 87, R7 "runs is not done" 75, R1 "read alone" 73, R3 "stopped to ask" 71, R2 "symptom only" 24, R6 "internal work first" 19, R4 "assumed state" 16, R5 "ignored a redirect" 7. Unrooted: other 63, dead 62, unreachable 15, stalled 14, closed 14, unmeasured 8. The "other" bucket is 11% of the total; the user-miss events (193) show "other" as the largest class at 69 of 193 (36%).

### Ledger size (mining cost)

- ledger.jsonl is 309 MB and 850,315 lines after about 6 weeks. `touched` is 164,310 rows / 54 MB. `ran_red` is 33,917 rows / 33 MB in 10 days, about 3.3 MB a day.
- lane_precheck: 6,060 rows with empty data (lanes.py:12123 writes them with no verdict), so the precheck cannot be measured.
- The per-kind mining scans the whole file each time. No index or per-kind rollup exists for the live file.

### Where the joins are weak (caveats)

- No field links a left-out to the class that caught it, or to the builder's ran rows. The join is by task id and time order, and only from 2026-12-04 because ran_red started then.
- `files` is on only 62 of 450 lane_train_red rows, every one dated 2026-12-05 or later. trunk_red_shape has no `files` on any of its 90 rows.
- hazards.json does not exist in the project state dir, so the foresight-mine routine (plugin/macros/foresight-mine.json, `sampo hazards --mine`) has not produced a card set.

## Brainstorm

Each idea is checked against the code. Status is one of: built (exists and works as described), partial (exists but a key input or output is missing), missing (nothing found). Where I did not search exhaustively, I say so.

### Round 1: one cluster at a time

**Cluster A, merge-train left-outs (450 events, 330 tasks)**

- A1. Pre-train pair precheck: test a lane's changed classes against its queued neighbours' combined tree before the train. Status: partial. precheck_cached and precheck_store exist (train.py:3135, train.py:3141), and lanes.py:12123 logs lane_precheck, but with empty data, so no verdict is measurable. _clean_first (train.py:1027) only checks file overlap (T-10474), not test interaction.
- A2. Red-history edges: map a changed file to the test classes that went red after it. Status: partial, built but starved. hazards.py (T-10642) does this: _reds (hazards.py:59) and mine (hazards.py:117). Its inputs are missing: 62 of 450 lane_train_red rows carry `files`, trunk_red_shape has none, and hazards.json is absent.
- A3. Feed the escape-gap text-sweep modules into the static reach graph. escape-gaps.json lists test_fast_equiv among its text_sweep_modules. Status: partial. graph.py has _text_edges (graph.py:101) and text_tests (graph.py:126, T-10648), but graph.py does not read escape-gaps.json (grep finds it only in hazards.py and escapegap.py).
- A4. Predict shape-bisection culls from the shape rules before the train. Status: partial. rules_and_shape (graph.py:385) and _shape_class_hits (graph.py:342) compute the shape. Nothing feeds them into the train's pre-merge decision. budget_left_out (train.py:647) covers only map files.
- A5. Combined-tree precheck with the queued neighbours, because 33 of 63 Dec left-outs had a passing full run at the builder's tip. Status: missing. The train's combined-tree build (train.py:4618-4840) runs only at train time, after the lane is queued.

**Cluster B, close-gate refusals (12,617 rows, 1,429 tasks)**

- B1. Prefill the close fields (CHANGELOG line, docs impact, lesson, why-not-caught) from the diff and the evidence rows. Status: partial. handclose.py:73-75 names the audit and docs reasons. lanes.py:10553 lists the missing fields. Refusal text is at train.py:9172 (no audit) and train.py:9228-9235 (close:fields, close:changelog). Nothing prefills. The "no close fields" refusal (2,150 rows) appears when the builder's report did not parse.
- B2. Refusal-loop breaker: the same gate and reason refused 3 times on one task triggers an audit prep at the current tip, or a block with the reason. Status: missing on the refusal path as far as I read it (train.py:11370 logs accept:gaps, and I saw no repeat counter there). I did not search every gate. T-5909's 125 "predate the lane tip" refusals show it is needed.
- B3. Plan-time check of close fields in the brief. Status: partial. plan_gate_refused (709 events) runs at plan time, but close fields are not in its checks as far as I found.

**Cluster C, capability misses (92 misses, 1 resolved)**

- C1. Let a builder's passing run resolve its task's open misses. Status: missing. The main-thread guard at hooks.py:8957 and miss.on_pass (miss.py:113) exclude subagent sessions. The guard exists for a reason (a subagent's run is no task's), so the fix must bind a subagent pass to its own lane's task.
- C2. Check tool presence and the project's runner at brief time (pytest is not this repo's runner; run.py is). Status: partial. _capability_miss (hooks.py:9611) logs misses at run time. I found no brief-time check.

**Cluster D, commands that fail the same way (327 timeouts, 228 wrong-cwd)**

- D1. Log elapsed seconds on each ran_red row (hooks.py:9584) and predict timeouts from each command's history. Status: missing. ran_red keys are cmd, key, piped, tree, world, env, result. Timeouts are set per call at more than 60 sites (for example core.py:3712, lanes.py:12102).
- D2. Brief path lint: relative paths named in a brief's commands must exist at the lane root. Status: partial. workflowlint.lint_text (workflowlint.py:763) lints brief text. I did not confirm that it checks path existence.

**Cluster E, trunk reds and reverts (189 sightings, 40 revert conflicts)**

- E1. Red-history attribution for trunk reds (A2 applied to trunk_red_shape). Status: partial. hazards.py maps the events, but trunk_red_shape rows carry no files (0 of 90), so no card can name a file.
- E2. Revert-conflict pre-check (test_guard and test_docs on a reverted commit's files). Status: missing. Low value on current counts (40 events).

**Cluster F, foresight's own measurement**

- F1. Run the recall meter every day. Status: missing as a writer. The one foresight_meter row has no code in plugin/. breakage_tick (foresight.py:993) is the daily hook it belongs in.
- F2. Apply the prediction-muting logic (prediction_kinds, foresight.py:535; muted_kinds, foresight.py:594) to warnings. Status: partial. Muting exists for next-request predictions. Warnings are capped by _rate_cap (foresight.py:919) only. 35 of 46 warning skips were rate caps while date warnings hit 74%.
- F3. Score the warnings at the target before a lane's train, not at the next tick. Status: partial. _score_warnings (foresight.py:967) scores each open warning once per tick.

**Cluster G, ledger growth and mining cost**

- G1. A per-kind index or monthly rollup of the live ledger, so a miner reads a slice. Status: partial. core.ledger_events (core.py:5721) reads the rolled archives plus the live file. The live file has no index.
- G2. Stop empty-data rows (lane_precheck: 6,060 rows with no verdict). Status: missing as a fix; the writer is at lanes.py:12123.

**Cluster H, the miss → fix loop itself**

- H1. Sampo already has a repeatable miner, `sampo do foresight-mine` (hazards.py, T-10642), and a steer-root classifier (steerrecur, steer-roots.json). Status: built, but the mining input is starved (see A2). This is the place to extend, not a new tool.

### Round 2: building on the best Round 1 ideas

- R2-1. Edit-time side-effect card. Combine A2, A3 and F1: a hazard card (file → classes that went red after it, gated by the meter) printed in the plan line by graph.blast_line (graph.py:274). This is the user's "side effects" ask in its most direct form, and it reuses hazards.py instead of adding a miner. It depends on fixing A2's input (T-NEW-5) and on the meter (T-NEW-1) to know whether it is right.
- R2-2. Close pre-flight. Combine B1 and B2: when a builder reports done, Sampo fills the close fields it can derive, then counts identical refusals per task and acts on the third. Target: about 8.8 refusals per task down to under 2. The biggest single cut in the ledger.
- R2-3. Plan-time brief lint. Combine C2, D1 and D2: check the commands a brief names (cwd, runner, tool presence, timeout history) before a builder starts. This would have caught most of the 228 wrong-cwd failures and the 48 pytest misses at plan time, without needing the runtime miss path.
- R2-4. Measure before building. The meter (F1) is the first step for every other idea. Without it, "better foresight" cannot be checked: today's only number is 15.2% recall with no writer.
- R2-5. Sequence the merge-train work. Cluster A is the biggest count (450 events), but the pair-precheck data (A5) is not recorded (A1: empty lane_precheck rows). Log the verdict first (G2), then design A5 against measured data.

## Slate

Scores: value H/M/L, effort S/M/L, risk L/M/H. The ids are placeholders for the lead to replace. Each row has a file:line anchor and criteria.

| Task id | Title | Value | Effort | Risk | Anchor | Evidence | Criteria |
|---|---|---|---|---|---|---|---|
| T-13307 | Write the foresight recall meter each day from breakage_tick | H | S | L | foresight.py:993 | 302 left-outs, 46 caught, 15.2% recall; no writer in plugin/ | breakage_tick writes one foresight_meter row per local day with recall = caught / left_out; a test asserts the formula |
| T-13308 | Let a builder's passing run resolve its task's open misses | H | S | L | hooks.py:8957; miss.py:113 | 92 capability_miss, 1 miss_resolved | a passing run in a subagent closes an open miss of its own lane's task only; a replay fixture moves miss_resolved from 0 to 1 |
| T-13309 | Break the close-refusal loop: the third identical refusal on a task triggers audit prep at the tip | H | S-M | M | train.py:11370; train.py:9172 | T-5909 173 refusals, 125 "predate the lane tip"; top five tasks 685 | the third identical refusal on one task runs audit prep at the current tip and says so; a fixture with a stale-tip lane passes in one close |
| T-11328 | Prefill close fields from the diff and evidence (CHANGELOG, docs, lesson, why-not-caught) | H | M | M | train.py:9228-9235; handclose.py:73-75 | 2,150 close:fields, 1,051 changelog, 703 lesson, 625 docs, 356 why-not-caught | on 20 replayed refused closes the prefilled fields are complete and derived from the diff; a builder's own field is never overwritten |
| T-13310 | Attribute trunk reds and lane reds to files so hazards.json gets cards | H | M | L | hazards.py:25-28 (SCHEMA); train.py (trunk_red_shape writer) | 62 of 450 lane_train_red carry files; 0 of 90 trunk_red_shape; no hazards.json | after one `sampo do foresight-mine` run hazards.json exists with at least one card; attribution share of red rows over a 14-day replay is 80% or more |
| T-13311 | Print the classes that went red after a lane's files in the plan line | H | M | M | graph.py:274 (blast_line) | 330 left-out tasks; the card needs T-13310 first | a replayed plan shows predicted classes for at least one of the 330 left-out tasks; its false-card rate is read from T-13307 |
| T-13312 | Widen escape-gap coverage: whole-window lookback and an unclassified row, not a drop | M | S | L | escapegap.py:20 (LOOKBACK_D); escapegap.py:59 (rule_of) | 230 of 2,771 mentions matched (8%) | unmatched classes are logged as unclassified with the class name, not dropped; the lookback covers the whole ledger window |
| T-13313 | Log elapsed seconds on ran_red and warn on a command whose history nears its timeout | M | S-M | L | hooks.py:9584 (ran_red writer); core.py:3712 | 327 timed-out rows in failures.jsonl | ran_red rows carry secs; a brief naming a command whose last five runs reach 90% of its timeout gets one warning line |
| T-13314 | Brief lint: relative paths and the project's runner must exist at the lane root | M | S | L | workflowlint.py:763 (lint_text) | 228 "run.py not found", 48 pytest misses on 26 tasks | a brief whose command names a path absent at the lane root is flagged at plan time; `pytest` in this repo's brief gets the run.py note |
| T-13315 | Apply prediction muting to warnings and let a kind with a high hit rate keep its cap | M | S | M | foresight.py:919 (_rate_cap); foresight.py:594 (muted_kinds) | 35 of 46 skips are rate caps; date warnings hit 74% (40 of 54) | a warning kind with a 70% or better hit rate over 30 scored rows keeps its cap; the rest mute; measured by warning-score rows |
| T-13316 | Stop empty lane_precheck rows: write the verdict and its inputs | M | S | L | lanes.py:12123 | 6,060 rows with empty data | every lane_precheck row carries a verdict; a count by verdict per month is readable from the ledger |
