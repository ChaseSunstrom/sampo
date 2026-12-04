---
id: T-3133
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: genesis-review
created: 2026-11-05T04:18:02Z
updated: 2026-11-09T06:12:28Z
batch: [T-3061, T-3068, T-3071, T-3072, T-3074, T-3075]
builder_model: haiku
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-08T17:16:35Z
plan0_scope: []
builder_returned: 2026-11-08T17:25:27Z
recoveries: [red_after_merge@2026-11-09T05:06:21Z]
base: e379bcf45a428c97188e292e8ceefe8ebdf4660f
base_tree: b79d56766f8d06db4560889e3a8756a5e6134065
verified: strong
unproven: [meaning]
lane_stop: merged 2026-11-09T06:04:19Z
lane_verified: 43adbd0956a3ab1a772fd703eeb604f768cabc89
---
# Batch: FIX: cross-cutting review gen-4 #5 (wha…; FIX: cross-cutting review gen-4 #12 (wh…; FIX: cross-cutting review ge…
## Raw request
> T-3061: FIX: cross-cutting review gen-4 #5 (what got worse): s32-015 went 3/3 at gen 2, 2/3 with 2 false alarms at gen 3, 3/3 at gen 4 on the same 3 scenarios; the smoke signal flaps and the generation ships on it anyway. [fully closed 2 of 3]
> genesis-review 4:5
> (Filed at low priority: trigger genesis-review has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
> T-3068: FIX: cross-cutting review gen-4 #12 (what is being measured wrong): The retrieval decider's 0.77 is on the 92% it answers, compared against 0.60 for majority on all 200 briefs; abstentions are dropped from the numerator but not the baseline. [0.77 on type]
> genesis-review 4:12
> (Filed at low priority: trigger genesis-review has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
> T-3071: FIX: cross-cutting review gen-4 #15 (what is being measured wrong): A majority baseline of 0.12 on tier is impossible for any class that is actually a majority; the Jeff LoRA result is on one held-out project with a baseline that cannot be right. [0.64 on tier against 0.12]
> genesis-review 4:15
> (Filed at low priority: trigger genesis-review has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
> T-3072: FIX: cross-cutting review gen-4 #16 (what is presented ahead of its proof): CHANGELOG claims the 12B went from 0 to 3 of 8 fixed once served 32k with reasoning off; the exam line for gpu-gemma12-32k shows fixed 0/3, and jarvis-nothink fixed 0/3. [0 to 3 of 8]
> genesis-review 4:16
> (Filed at low priority: trigger genesis-review has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
> T-3074: FIX: cross-cutting review gen-4 #18 (what is presented ahead of its proof): Small-model cards are presented as "about 1 in 6 passes" with "the first long grow is running"; the only landed number is 400 calls and 0 kept. [400 calls, 0 kept]
> genesis-review 4:18
> (Filed at low priority: trigger genesis-review has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
> T-3075: FIX: cross-cutting review gen-4 #19 (what is presented ahead of its proof): Loop-break shipped against loops ending 4 of 10 scenarios, and the next smith exam (s0-001, gpu-qwen4-32k) is found 1/8, fixed 1/8, closed by missing-tool; no line shows loops fell. [4 of 10 scenarios]
> genesis-review 4:19
> (Filed at low priority: trigger genesis-review has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
## Interpretation
Reading 1: do T-3061, T-3068, T-3071, T-3072, T-3074, T-3075 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-3133. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3061: a generation ships only on a smoke signal that held: s32-015's three runs (3/3, 2/3 with 2 false alarms, 3/3) read as flapping, and the generation's line says so instead of passing — verify with `python3 plugin/tests/run.py test_genesis`
- [x] T-3068: the retrieval decider is scored on all briefs with an abstention counted wrong (or shown as its own column), so its accuracy and the majority's share one denominator — verify with `python3 plugin/tests/run.py test_louhi_models`
- [x] T-3071: the majority baseline is the share of the held-out project's own most common class (never below 1/k), and a one-project result is labelled one project — verify with `python3 plugin/tests/run.py test_louhi_models`
- [x] T-3072, T-3074, T-3075: each CHANGELOG and research claim names its measured number and run (the 12B's fixed count from its exam lines, the cards' kept counts from the store, loop-break's before and after on the same scenarios) or says unproven; a check flags a numeric claim with no run cited — verify with `python3 plugin/tests/run.py test_docs`
- [x] T-3074: the cards claim states the store's kept counts (5,031 on 2026-11-05: 1,894 general, 3,137 UI) and the admit rate measured, not 'about 1 in 6' — verify with `grep -q '3,137' CHANGELOG.md`
- [x] T-3075: the loop-break claim states loops before and after on the same scenarios and model, or says unproven until that run exists — verify with `python3 plugin/tests/run.py test_docs`
## Non-goals
## Approach (options → choice → why)
1. Do less: fix the two measurement bugs only (louhi bench: accuracy = correct/n with abstentions counted wrong; `_majority` baseline = the held-out project's own top-class share, floor 1/k, rows labelled "one project"), and hand-correct the three CHANGELOG lines (12B exam 0/3, cards 5,031 kept = 1,894 general + 3,137 UI, loop-break "unproven until a before/after run"). T-3061 is left as a note. Fails if: the next CHANGELOG number is written ahead of its run again; nothing catches it. Likely outcome: four criteria pass, T-3061 and the "check" half of T-3072 stay open.
2. Use what exists: option 1 plus (a) a flap test on rune.py's newest-k graded exam lines (rune.py:2976-3003 already reads them per run and agent): a scenario whose last 3 results disagree reads "flapping" in the generation's line and doesn't count as held, with the test in the file that covers that line (the criterion's test_smoke is the UI smoke verb; report a criterion verify change if the right file is test_rune/test_louhi) and (b) a test_docs check that every number-of-number or percent claim in CHANGELOG's newest section cites a run or T-id, or says unproven, run on the real CHANGELOG with its hits listed. Fails if: the claim-check flags dozens of old lines as noise: it reads only the newest section and "N of M", "N in M", "N/M", "N%" patterns. Likely outcome: all six criteria pass in ~150 lines over louhi.py, rune.py, CHANGELOG.md and three test files.
3. Full: a claims registry (research/claims.jsonl) that every CHANGELOG number links to, re-verified by the gate against stored runs. Fails if: most numbers come from runs with no machine-readable record; M-tier budget is blown. Likely outcome: stalls half-built.
Choice 2 (80%): it fixes every instance and adds the one tripwire (the docs claim-check) that stops the class recurring, from parts that already exist.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcli.py, plugin/tests/test_exam.py; past FIXes T-2055, T-2083, T-2084, T-2086, T-2087.
## Execution prompt
## Steps
1. [x] T-3061: FIX: cross-cutting review gen-4 #5 (what got worse): s32-015 went 3/3 at gen 2, 2/3 with…
2. [x] T-3068: FIX: cross-cutting review gen-4 #12 (what is being measured wrong): The retrieval…
3. [x] T-3071: FIX: cross-cutting review gen-4 #15 (what is being measured wrong): A majority baseline…
4. [x] T-3072: FIX: cross-cutting review gen-4 #16 (what is presented ahead of its proof): CHANGELOG…
5. [x] T-3074: FIX: cross-cutting review gen-4 #18 (what is presented ahead of its proof): Small-model…
6. [x] T-3075: FIX: cross-cutting review gen-4 #19 (what is presented ahead of its proof): Loop-break…
## Resume here
## Docs impact
CHANGELOG.md (12B exam 0/3, cards store counts 5,031 / 1,894 general / 3,137 UI, loop-break unproven until a before/after run, two unproven marks)
## Verification evidence
- (audit intent) `read 17735d302+1d95db0bc+b90e00f71 against the six members: retrieval accuracy over all briefs (abstain wrong), own-share majority floored 1/k with scope labels, flapping named in the generation's exam line, strict claims check (T-id, research path, run id or unproven), CHANGELOG 12B line replaced by measured exam numbers I read from exam.jsonl (3-keyed: fixed 0-1 of 3; 48-keyed s28-021..s29-025: fixed 2-7), cards 5,031 = 1,894 + 3,137 with today's 24,001, loop-break unproven` → pass: T-3061's 'ships anyway' half is the printed line only (no ship path reads exam grades) [tree cb2ac1283a5c] (2026-11-08T17:25:46Z)
- (audit edge) `claims check on the real CHANGELOG newest section: 0 lines flagged after fixes; bare 'run' no longer clears a line; flap needs 3 distinct gens` → pass [tree cb2ac1283a5c] (2026-11-08T17:25:46Z)
- (step 1) `python3 plugin/tests/run.py test_genesis` → exit 0 · Ran 51 tests in 55.4s (3 jobs, 16 at a time; slowest: GenesisRead 8s, GenesisDrift 4s, GenesisExam 4s; cpu 17.6 s); 183 more green in the cache / OK [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:08:25Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 2.3 s); 31 more green in the cache / OK [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:08:29Z)
- (step 3) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 2.2 s); 31 more green in the cache / OK [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:08:33Z)
- (step 4) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 7 tests in 61.5s (5 jobs, 16 at a time; slowest: TaskLifecycle 1s, BoardClose 0s, UiModTestCommand 0s; cpu 6.8 s); 114 more green in the cache / OK [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:09:35Z)
- (step 5) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 42 tests in 9.4s (9 jobs, 16 at a time; slowest: Site 2s, TaskLifecycle 1s, BoardClose 0s; cpu 9.0 s); 79 more green in the cache / OK [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:09:45Z)
- (step 6) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 13 tests in 38.2s (7 jobs, 16 at a time; slowest: TaskLifecycle 2s, DocsDrift 0s, BoardClose 0s; cpu 7.1 s); 108 more green in the cache / OK [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:10:24Z)
- `python3 plugin/tests/run.py test_genesis test_louhi_models test_docs` → ✗ exit 1 · Ran 294 tests in 52.4s (36 jobs, 16 at a time; slowest: Fences 17s, GenerationReview 15s, ProofBeforePresentation 14s; cpu 103.7 s); 136 more green in the cache / FAILED (4 classes: test_genesis.Genes (start tree + this task's tests) [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:11:30Z)
- `python3 plugin/tests/run.py test_genesis test_louhi_models test_docs` → exit 0 · Ran 58 tests in 11.4s (16 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, GenesisDrift 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 1s; [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:11:30Z)
- (ac 1) `python3 plugin/tests/run.py test_genesis` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:08:25Z [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:11:46Z)
- (ac 2) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:08:33Z [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:11:46Z)
- (ac 3) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:08:33Z [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:11:46Z)
- (ac 4) `python3 plugin/tests/run.py test_docs` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:10:24Z [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:11:46Z)
- (ac 5) `grep -q '3,137' CHANGELOG.md` → exit 0 · (no output) [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:11:46Z)
- (ac 6) `python3 plugin/tests/run.py test_docs` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:10:24Z [ran] [tree ea6b502dac52] [world 3c28630d6b] (2026-11-09T05:11:46Z)
- (audit edge) `self: read the library diff (louhi.py, rune.py, 31 lines) on today's tree: retrieval accuracy now divides by every brief (an abstain is wrong), the answered-only rate kept as accuracy_answered, no other reader of the old field names; the majority baseline is each held-out project's own top-class share, never under 1/k, and rows say one project or k projects; the generation line marks a scenario set whose newest three grades disagree as flapping` → a project with one class gives share 1/k floor, not 0; fewer than three grades never reads as a flap; an empty held-out project divides by 1, not 0 [tree ea6b502dac52] (2026-11-09T05:11:46Z)
- (audit intent) `self: read the library diff (louhi.py, rune.py, 31 lines) on today's tree: retrieval accuracy now divides by every brief (an abstain is wrong), the answered-only rate kept as accuracy_answered, no other reader of the old field names; the majority baseline is each held-out project's own top-class share, never under 1/k, and rows say one project or k projects; the generation line marks a scenario set whose newest three grades disagree as flapping` → each of the six review findings (T-3061, T-3068, T-3071, T-3072, T-3074, T-3075) has its criterion green, the CHANGELOG claims name their numbers or say unproven [tree ea6b502dac52] (2026-11-09T05:11:46Z)
- (audit edge) `self: read the library diff (louhi.py, rune.py, 31 lines) on today's tree: retrieval accuracy now divides by every brief (an abstain is wrong), the answered-only rate kept as accuracy_answered, no other reader of the old field names; the majority baseline is each held-out project's own top-class share, never under 1/k, and rows say one project or k projects; the generation line marks a scenario set whose newest three grades disagree as flapping` → a project with one class gives share 1/k floor, not 0; fewer than three grades never reads as a flap; an empty held-out project divides by 1, not 0 [tree ea6b502dac52] (2026-11-09T05:24:03Z)
- (audit intent) `self: read the library diff (louhi.py, rune.py, 31 lines) on today's tree: retrieval accuracy now divides by every brief (an abstain is wrong), the answered-only rate kept as accuracy_answered, no other reader of the old field names; the majority baseline is each held-out project's own top-class share, never under 1/k, and rows say one project or k projects; the generation line marks a scenario set whose newest three grades disagree as flapping` → each of the six review findings (T-3061, T-3068, T-3071, T-3072, T-3074, T-3075) has its criterion green, the CHANGELOG claims name their numbers or say unproven [tree ea6b502dac52] (2026-11-09T05:24:03Z)
## Log
- 2026-11-05T04:18:02Z created
- 2026-11-05T04:18:14Z criterion 1 verify: `` → `python3 plugin/tests/run.py test_smoke`
- 2026-11-05T04:18:14Z criterion 1 text: T-3061: FIX: cross-cutting review gen-4 #5 (what got worse): s32-015 went 3/3 at gen 2, 2/3 with… works → T-3061: a generation ships only on a smoke signal that held: s32-015's three runs (3/3, 2/3 with 2 false alarms, 3/3) read as flapping, and the generation's line says so instead of passing
- 2026-11-05T04:18:15Z criterion 2 verify: `` → `python3 plugin/tests/run.py test_louhi_models`
- 2026-11-05T04:18:15Z criterion 2 text: T-3068: FIX: cross-cutting review gen-4 #12 (what is being measured wrong): The retrieval… works → T-3068: the retrieval decider is scored on all briefs with an abstention counted wrong (or shown as its own column), so its accuracy and the majority's share one denominator
- 2026-11-05T04:18:16Z criterion 3 verify: `` → `python3 plugin/tests/run.py test_louhi_models`
- 2026-11-05T04:18:16Z criterion 3 text: T-3071: FIX: cross-cutting review gen-4 #15 (what is being measured wrong): A majority baseline… works → T-3071: the majority baseline is the share of the held-out project's own most common class (never below 1/k), and a one-project result is labelled one project
- 2026-11-05T04:18:17Z criterion 4 verify: `` → `python3 plugin/tests/run.py test_docs`
- 2026-11-05T04:18:17Z criterion 4 text: T-3072: FIX: cross-cutting review gen-4 #16 (what is presented ahead of its proof): CHANGELOG… works → T-3072, T-3074, T-3075: each CHANGELOG and research claim names its measured number and run (the 12B's fixed count from its exam lines, the cards' kept counts from the store, loop-break's before and after on the same scenarios) or says unproven; a check flags a numeric claim with no run cited
- 2026-11-05T04:18:36Z criterion 5 verify: `` → `grep -q '3,137' ~/.claude/foreman/CHANGELOG.md`
- 2026-11-05T04:18:36Z criterion 5 text: T-3074: FIX: cross-cutting review gen-4 #18 (what is presented ahead of its proof): Small-model… works → T-3074: the cards claim states the store's kept counts (5,031 on 2026-11-05: 1,894 general, 3,137 UI) and the admit rate measured, not 'about 1 in 6'
- 2026-11-05T04:18:39Z criterion 6 verify: `` → `python3 plugin/tests/run.py test_docs`
- 2026-11-05T04:18:39Z criterion 6 text: T-3075: FIX: cross-cutting review gen-4 #19 (what is presented ahead of its proof): Loop-break… works → T-3075: the loop-break claim states loops before and after on the same scenarios and model, or says unproven until that run exists
- 2026-11-05T04:18:40Z set tier=M
- 2026-11-05T04:18:40Z set approved=True
- 2026-11-05T04:18:41Z blocked: approved batch; waits for a builder slot
- 2026-11-06T03:52:46Z unblocked
- 2026-11-08T17:16:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3133.builder.md
- 2026-11-08T17:16:35Z focused
- 2026-11-08T17:16:35Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-08T17:23:26Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T17:23:47Z criterion 1 verify: `python3 plugin/tests/run.py test_smoke` → `python3 plugin/tests/run.py test_genesis`
- 2026-11-08T17:23:47Z criterion 1 verify moved from test_smoke (the UI smoke verb) to test_genesis, where the flap test lives (rune.py _exam_tail); T-3061's ship refusal is the printed line only: no ship path reads exam grades
- 2026-11-08T17:24:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T17:25:27Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T19:54:48Z land: parked: T-3133: criterion 5 is red in ~/.claude/foreman/.claude/worktrees/agent-a133f8f288530dbde: `grep -q '3,137' ~/.claude/foreman/CHANGELOG.md` → exit 1
- 2026-11-09T05:06:21Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a133f8f288530dbde removed, work kept on worktree-agent-a133f8f288530dbde — recovery 1 of 2: red after merge
- 2026-11-09T05:06:42Z lane: ~/.claude/foreman.lanes/T-3133 on foreman/T-3133
- 2026-11-09T05:06:47Z focused
- 2026-11-09T05:06:49Z criterion 5 verify: `grep -q '3,137' ~/.claude/foreman/CHANGELOG.md` → `grep -q '3,137' CHANGELOG.md`
- 2026-11-09T05:11:36Z recovery: the kept branch (worktree-agent-a133f8f288530dbde) merged cleanly into a fresh lane; the land's red was criterion 5's verify, which grepped the main checkout's CHANGELOG by absolute path before the lane had landed; it now greps the lane's own CHANGELOG.md
- 2026-11-09T05:31:34Z done
- 2026-11-09T05:31:43Z committed 8ecf18e08 (1 file)
- 2026-11-09T06:04:19Z merged foreman/T-3133 in merge train
- 2026-11-09T06:04:22Z lane removed: ~/.claude/foreman.lanes/T-3133
- 2026-11-09T06:12:28Z verified: the full suite is green on 43adbd095, which contains 43adbd095
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3134 [FIX M, planned, 4 steps] Batch: FIX: cross-cutting review gen-4 #8 (wha…; FIX: cross-cutting review gen-4 #11 (wh…; FIX: cross-cutting review ge…
- research T-2878-taxonomy: Louhi's smith arm, `sampo exam run RUN --agent smith --model PROFILE --split all --limit 44`, on seeded exam runs of the
- research T-2878-uplift: What changed (lane foreman/T-2878): T-3530 `extract_json` keeps an action holding an invalid `\'` escape (2e2a4b67d);
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: Retrieval accuracy now counts an abstention wrong over every brief, the leave-one-project-out majority baseline is the held-out project's own top-class share (never under 1/k) with one-project results labelled, a flapping exam grade is named in the generation's line, a docs check flags a numeric claim with no run, and the 12B, small-model-cards and loop-break claims are corrected to their measured numbers or marked unproven (T-3133).
TITLE: Honest measures: one-denominator retrieval accuracy, own-share majority, flap read, claims check (T-3133)
LESSON: A number in a doc needs its run beside it, and a check that scans the newest section for N-of-M claims catches the next one at the gate instead of in a review.
NUMBERS: none: the work is measurement logic and text; no performance metric was measured.
DOCS: CHANGELOG.md (12B exam 0/3, cards store counts 5,031 / 1,894 general / 3,137 UI, loop-break unproven until a before/after run, two unproven marks)
## Measurements
none: the work is measurement logic and text; no performance metric was measured.
## Why not caught
the review findings were measurement and wording errors no test pinned; the land's red was a verify command that read the main checkout's CHANGELOG
## Lessons
- A verify command must read the tree it runs in (a relative path), never the main checkout by absolute path, or it judges the lane by what hasn't landed yet.
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/rune.py
- plugin/tests/test_docs.py
- plugin/tests/test_genesis.py
- plugin/tests/test_louhi_models.py
