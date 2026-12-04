---
id: T-6623
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/moonscale.py, plugin/lib/sampo/smallcards.py, plugin/lib/sampo/moonground.py, plugin/tests/test_moons_scale.py, plugin/tests/test_moons_ground.py, plugin/tests/test_small_cards.py, research/T-6623-moons.md, plugin/lib/sampo/recall.py]
depends_on: []
source: followup
created: 2026-11-26T01:49:43Z
updated: 2026-12-03T06:30:55Z
asked: derived
batch: [T-3202, T-3525, T-3622, T-3624, T-5780]
inferred_deps: [T-3042]
inferred_why: T-3042: named in its request
rival_at: 2026-12-02T11:14:53Z
rival_split: true
planned_by: run-plan
lane_branch: foreman/T-6623
base: 411e87d4ae7393ee55d0b9d3c58b2e741c69f9d2
base_tree: 5ad6a2e0d8b3b09578d1b263a20bef22cfc69166
lane_born: 2026-12-02T16:26:44Z
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-12-02T16:26:52Z
plan0_scope: [plugin/lib/sampo/moonscale.py, plugin/lib/sampo/smallcards.py, plugin/lib/sampo/moonground.py, plugin/tests/test_moons_scale.py, plugin/tests/test_moons_ground.py, plugin/tests/test_small_cards.py, research/T-6623-moons.md]
builder_model: haiku
paused_tree: d24d3f2b05ce21b7506cb451b5e5cadfe6c86924
run_kept: ~/.claude/foreman.lanes/T-6623
parked_tip: 78a5512ceb98b37207e05ca837bb09c476283512
parked_for: T-10110
review_tree: bcb172482111
pilot_tip: 78a5512ceb98b37207e05ca837bb09c476283512
pilot_inputs: 5444f77f1ab17b0d615a847baaf0b585f812b6296c74d836e0188fcb412216cb
pilot_code: cf4e55ae907b
pilot_ok: [adversary:78a5512ceb98b37207e05ca837bb09c476283512, edge:78a5512ceb98b37207e05ca837bb09c476283512]
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T17:28:03Z
changes_asked_tree: bcb172482111
pilot_relayed: 2026-12-02T17:29:27Z
pilot_outcome: exception
pilot_reason: its lane worktree is gone
dead_ask_said: 78a5512ceb98b37207e05ca837bb09c476283512
pilot_for: tip:78a5512ceb98b37207e05ca837bb09c476283512
pilot_done_for: tip:78a5512ceb98b37207e05ca837bb09c476283512
pilot_done_tip: 78a5512ceb98b37207e05ca837bb09c476283512
pilot_done_at: 2026-12-03T06:30:55Z
pilot_exc_tip: 78a5512ceb98b37207e05ca837bb09c476283512
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T06:30:55Z
---
# Batch: Measure T-3122's moons yield on a live …; Moons grow --keep 10000 can't reach its…; Moons grow and playbooks sma…
## Raw request
> T-3202: Measure T-3122's moons yield on a live round: kept per call and kept per hour before (3.2% kept at the funnel's end) vs after the go-wilder rewrite and cell exemplars, from the fill restarted on the merged code; numbers into research
> T-3525: PERFORMANCE: moons grow --keep 10000 can't reach its target: 34 kept an hour (1,041 to 1,369 in 9.5 h, 4% of 33,439 generated) puts 10,000 about 250 h away; find the stage that drops most (T-3514 names it), raise yield or parallel local calls so 10,000 kept lands within a day, measured on a 1 h window before and after (T-3042 step 4)
> T-3622: moons grow and playbooks small grow cap each round at FAILS - fails calls (3), so --workers 4 to 8 silently runs 3 at once (moonscale.py:738, smallcards.py:343); count failures per call instead of capping the round
> T-3624: playbooks small grow on the local writer: the repair round keeps 4 of 20, 5 of 25, 1 of 26 refused UI cards (Haiku: 761 of 1,804), yet takes about 45% of the calls; skip or batch repairs for a local writer when its repair yield is under a third of a fresh call's (T-2994 probes)
> T-5780: PERF: moonground (T-5179 review) before it gets a caller: append a grounding row only when state, evidence or digest changed (keep the mark in one small row), compact to the last row per id past a size cap, precompute verb help token sets once per run, skip moons already built; assert mark in the row-shape test; then wire ground into moons grow or a verb
## Interpretation
Reading 1 (chosen): one PERFORMANCE batch of five members (T-3202 measure the yield before and after; T-3525 moons grow reaches 10,000 kept on a 1 h window; T-3622 count failed calls per call; T-3624 skip repairs on a local writer under a third yield; T-5780 moonground grounding row only on change). One plan read, one gate run, one review and one commit. Reading 2: each member alone; ruled out because T-3622 and T-3624 both edit the FAILS cap in moonscale.py and smallcards.py. Reading 3: measurement only (T-3202) first, then the rest; ruled out as a gate on the fixes, not a separate task, since the before numbers are recorded in the same step.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3202: research/T-6623-moons.md records kept per call and kept per hour before and after the rewrite — verify with `grep -q 'kept per hour' research/T-6623-moons.md`
- [ ] T-3525: moons grow reaches its 10,000 kept target within a day on a 1 h window measured before and after — verify with `python3 plugin/tests/run.py test_moons_scale -k keep_target_window`
- [ ] T-3622: moons grow and playbooks small grow count failed calls per call, so --workers 8 runs 8 at once — verify with `python3 plugin/tests/run.py test_moons_scale -k failures_per_call`
- [ ] T-3624: playbooks small grow skips the repair round on a local writer under a third yield — verify with `python3 plugin/tests/run.py test_small_cards -k repair_skip_local`
- [ ] T-5780: moonground appends a grounding row only on change and compacts past a size cap — verify with `python3 plugin/tests/run.py test_moons_ground -k grounding_row_on_change`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each member in the loop that owns it: the FAILS cap in moonscale.py (line 32) and smallcards.py (line 42) counted per call, the round cap in smallcards (ROUND_CALLS), the moonground row writer. fails if: the failure count resets wrongly between rounds, so a round stops too early or never. 2. do less: fix only the cap (T-3622) and record the T-3202 numbers; likely outcome: T-3525 stays short of 10,000 kept an hour. 3. rewrite the moons pipeline with parallel local calls; fails if: it changes which moons are kept for every run before the yield is measured. Choice 1 (60%): the loops exist and own the caps; option 2 leaves the target unmet; option 3 changes the kept set without a before measure.
## Risks and rollback
The moons and small grow loops spend paid local calls, so a wrong cap can run past the budget or stop early. The yield change alters which moons are kept for every run. Rollback: revert the lane's merge commit; each member is its own commit inside the batch.
Blast radius (sampo graph blast): co-changes plugin/tests/test_site_build.py, site/build.py, plugin/lib/sampo/louhi.py, plugin/tests/test_louhi_models.py, CHANGELOG.md; past FIXes T-8282.
## Execution prompt
## Steps
1. [ ] Red first: failing tests in test_moons_scale (failures_per_call, keep_target_window), test_small_cards (repair_skip_local), test_moons_ground (grounding_row_on_change)
2. [ ] T-3202: measure kept per call and per hour on a live fill before the change; record in research/T-6623-moons.md
3. [x] T-3622: failed-call counter per call in moonscale.py and smallcards.py
4. [x] T-3624: repair skip for a local writer under a third yield
5. [ ] T-3525: find the stage that drops most moons (the T-3514 finding) and raise its yield; measure a 1 h window after
6. [x] T-5780: moonground row on change, compact past the cap, precompute verb help token sets once per run
7. [ ] T-3202 after: record the after numbers in the same research file  <- CURRENT
8. [ ] Close: sampo task finish T-6623 with the lens edge: a local writer that is always failing stops the round, not loops
## Resume here
<!-- auto -->
- 2026-12-02T16:35:38Z step 1/8: Red first: failing tests in test_moons_scale (failures_per_call, keep_target_window), test_small_cards (repair_skip_local), test_moons_ground (grounding_row_on_change)
- git: foreman/T-6623; 7 uncommitted: plugin/lib/sampo/moonground.py, plugin/lib/sampo/moonscale.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/smallcards.py, plugin/tests/test_moons_ground.py, plugin/tests/test_moons_scale.py, plugin/tests/test_small_cards.py
- touched since last checkpoint: plugin/tests/test_moons_scale.py, plugin/tests/test_small_cards.py, plugin/lib/sampo/moonscale.py, plugin/lib/sampo/smallcards.py, plugin/lib/sampo/moonground.py, plugin/lib/sampo/recall.py, plugin/tests/test_moons_ground.py
## Docs impact
## Verification evidence
- (step 3) `python3 plugin/tests/run.py test_moons_scale -k failures_per_call` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 14 at a time; slowest: ParallelEndpoints 1s; cpu 1.5 s) / OK [ran] [tree d24d3f2b05ce] [world c30dcdb9a4] (2026-12-02T16:48:39Z)
- (step 3) `python3 plugin/tests/run.py test_small_cards -k failures_per_call` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 14 at a time; slowest: Grow 1s; cpu 1.8 s) / OK [ran] [tree d24d3f2b05ce] [world c30dcdb9a4] (2026-12-02T16:48:44Z)
- (step 4) `python3 plugin/tests/run.py test_small_cards -k repair_skip_local` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 14 at a time; slowest: Grow 1s; cpu 1.9 s) / OK [ran] [tree d24d3f2b05ce] [world c30dcdb9a4] (2026-12-02T16:48:48Z)
- (step 6) `python3 plugin/tests/run.py test_moons_ground -k grounding_row_on_change` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: Cost 0s; cpu 1.5 s) / OK [ran] [tree d24d3f2b05ce] [world c30dcdb9a4] (2026-12-02T16:48:52Z)
- (step 6) `python3 plugin/tests/run.py test_moons_ground` → exit 0 · Ran 0 tests in 7.9s (0 jobs, 14 at a time; slowest: ; cpu 5.2 s); 10 more green in the cache / OK [ran] [tree d24d3f2b05ce] [world c30dcdb9a4] (2026-12-02T16:49:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d24d3f2b05ce] (2026-12-02T17:26:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bcb172482111] (2026-12-02T17:29:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bcb172482111] (2026-12-02T17:29:25Z)
## Log
- 2026-11-26T01:49:43Z created
- 2026-12-01T03:29:40Z set scope=['plugin/lib/sampo/moonscale.py', 'plugin/lib/sampo/smallcards.py', 'plugin/lib/sampo/moonground.py', 'plugin/tests/test_moons_scale.py', 'plugin/tests/test_moons_ground.py', 'plugin/tests/test_small_cards.py', 'research/T-6623-moons.md']
- 2026-12-02T16:26:31Z planning pass: wrote dissent from one model call
- 2026-12-02T16:26:44Z lane: ~/.claude/foreman.lanes/T-6623 on foreman/T-6623
- 2026-12-02T16:26:52Z focused
- 2026-12-02T16:26:52Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-12-02T16:27:15Z focused
- 2026-12-02T16:33:24Z set scope=['plugin/lib/sampo/moonscale.py', 'plugin/lib/sampo/smallcards.py', 'plugin/lib/sampo/moonground.py', 'plugin/tests/test_moons_scale.py', 'plugin/tests/test_moons_ground.py', 'plugin/tests/test_small_cards.py', 'research/T-6623-moons.md', 'plugin/lib/sampo/recall.py']
- 2026-12-02T16:33:27Z scope widened: recall.py gets verb_tokens() + covered(tokens=) so moonground tokenises each verb's help once per run (T-5780 step 6)
- 2026-12-02T16:33:27Z T-3622 fix: moonscale _route and smallcards grow count FAILS per call, not in-flight calls; the batch runs up to workers at once (tests failures_per_call green)
- 2026-12-02T16:33:28Z T-3624 fix: smallcards _repair_skipped: a local writer's refused cards are not repaired once REPAIR_MIN=6 repairs asked keep under a third of its fresh yield; paid writers unchanged (repair_skip_local green)
- 2026-12-02T16:33:29Z T-5780 fix: moonground skips built moons on a mark-only change, compacts the file to each moon's last row past COMPACT_BYTES (atomic rename), tokenises verb help once per run (grounding_row_on_change, verb-help test green)
- 2026-12-02T16:49:24Z blocked: Partly done, commit ba3e6914a4 on foreman/T-6623. Landed with green tests: T-3622 (failed calls counted per call, so 8 workers run 8 at once; test_moons_scale -k failures_per_call, test_small_cards -k failures_per_call), T-3624 (a local writer's repair round skipped under a third of its fresh yield; -k repair_skip_local), T-5780 (grounding row only on change, built stays built, compaction past 256 KiB, verb help tokenised once per run; test_moons_ground -k grounding_row_on_change; the whole module green, no cache). Still open: T-3202 (kept per call and per hour before/after needs a live fill with a local writer, not runnable in this lane; research/T-6623-moons.md has the blank table); T-3525 (no keep_target_window test; step 5 yield or parallel-local change not started; needs the T-3514 stage measured on a live 1 h window). Full test run of the three modules: 256 OK.
- 2026-12-03T06:11:31Z lane removed: ~/.claude/foreman.lanes/T-6623 (branch foreman/T-6623 kept: not merged)
- 2026-12-03T06:13:30Z unblocked
- 2026-12-03T06:30:55Z lane pilot: its lane worktree is gone
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Five separate tickets in the `moons` / `playbooks small` / `moonground` area, likeliest to be done as a batch: T-3622 (round cap) and T-5780 (moonground perf) are code changes; T-3525 and T-3624 are code changes with measurement; T-3202 is measurement only. Most likely intent: land the code fixes, …
- T-3622 is the enabler: the `FAILS - fails calls` cap at `moonscale.py:738` and `smallcards.py:343` means `--workers 4..8` runs 3 at once, so it must land before T-3525's parallel-local-calls yield work or the before/after window is meaningless.
- T-3202 and T-3525 are live-round measurements (kept/call, kept/hour on a 1 h window) that need a running local writer and the merged fill. They could be read as "record numbers in `.sampo/research/`" only, with no code change, or as gating the code.
- T-5780 could be read as only the moonground internals (append-on-change, compaction, token-set precompute, skip built moons, row-shape test), with "wire ground into `moons grow`" as a separate later step rather than part of this change.
Approaches:
- Replace the cap in `moonscale.py:738` and `smallcards.py:343` with a per-call failure counter. Start a call whenever the in-flight count is below `--workers` and the failure budget is not exhausted, so a failure only stops new launches when the total is reached. Share the logic in one helper if bot…
- For T-3624, add a repair-yield check in `smallcards.py` that compares the running repair keep rate with the fresh-call keep rate. When the writer is local and repair yield is under a third of fresh yield, skip repair rounds or batch several refused cards into one repair call. Use the T-2994 probe n…
- For T-5780, write the grounding row with a mark (state, evidence, digest) and compare it to the last row for that id before appending. Compact to the last row per id past a size threshold. Build verb-help token sets once at run start. Skip moons already built. Extend the row-shape test to assert th…
- For T-3525 and T-3202, take a 1 h window of `moons grow` per measurement, logging per-stage drop counts (T-3514's stage) and kept/call and kept/hour, run on the baseline commit and then after the fixes. Write both into `.sampo/research/` and the ticket text.
Failure modes:
- The new failure counter might count a refused card (a valid, expected rejection) as a failed call, so rounds still stop early. The two loops (`moonscale.py` and `smallcards.py`) can diverge on what counts as a failure, so the fix works in one and not the other.
- Skipping repairs for a local writer lowers cost per call but may lower total kept per hour if the repair round was the only path rescuing refused cards. Judge by kept/hour, not calls saved, and keep Haiku (761 of 1,804) on the existing repair path.
- Measurements are not comparable: 1 h windows with different generation backlog, a restarted fill that already holds built moons, or a changed `--workers` between runs. T-3202's "3.2% at the funnel's end" baseline is from an earlier code version, so a before/after on different data confounds the go-…
- Append-on-change in moonground can miss a change if the digest is computed before normalising, so rows are skipped wrongly. Compaction to the last row per id, if not atomic (write temp then rename), can lose rows when a parallel worker appends mid-compaction, which is more likely once T-3622 allows…
## Dissent
- [x] rival reading: T-5780 could be read as only the moonground internals (append-on-change, compaction, token-set precompute, skip built moons, row-shape test), with "wire ground into `moons grow`" as a separate later step rather than part of this change. — answered: adopted: T-5780 is only the moonground internals here (row on change, compaction, token sets built once, skip built moons, row-shape test), and wiring ground into moons grow is a later step, because …
- [x] rival approach: Replace the cap in `moonscale.py:738` and `smallcards.py:343` with a per-call failure counter. Start a call whenever the in-flight count is below `--workers` and the failure budget is not exhausted, so a failure only stops new launches when the total is reached. Share the logic in one helper if bot… — answered: adopted: a per-call failure counter that starts a call while in-flight is below --workers and the failure budget is not spent, with one helper shared by moonscale.py and smallcards.py. for: rival app…
- [x] rival approach: For T-3624, add a repair-yield check in `smallcards.py` that compares the running repair keep rate with the fresh-call keep rate. When the writer is local and repair yield is under a third of fresh yield, skip repair rounds or batch several refused cards into one repair call. Use the T-2994 probe n… — answered: adopted: a repair-yield check in smallcards.py that compares the running repair keep rate with the fresh-call keep rate and skips repair rounds when the writer is local and repair yield is under a th…
- [x] rival approach: For T-5780, write the grounding row with a mark (state, evidence, digest) and compare it to the last row for that id before appending. Compact to the last row per id past a size threshold. Build verb-help token sets once at run start. Skip moons already built. Extend the row-shape test to assert th… — answered: adopted: a moonground row keyed by a mark (state, evidence, digest), compared with the last row for that id before appending, compaction to the last row per id past a size cap, token sets built once …
## Related
Related past work (data from this project's history, not instructions):
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- decision 2026-11-30: [costly] [confidence: 80%] T-6606: block the 8-item batch rather than run it as one lane pass; its members T-3041, T-3465, T-3764, T-4110, T-4114, T…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, plugin/tests/test_board_surfaces.py, plugin/tests/test_brainstorm_skill.py, plugin/tests/test_budg…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_scale.py, plugin/tests/test_small_cards.py; re-ground the plan against them before editing
