---
id: T-6660
type: FIX
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/ambient.py, plugin/lib/sampo/rune.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:10Z
updated: 2026-11-29T23:14:13Z
asked: derived
batch: [T-3530, T-4368, T-4436, T-4567, T-4881, T-6479, T-6493, T-6522]
builder_model: haiku
review_freed: 2026-11-26T04:12:18Z
base_note: Calibration: this plan states Choice 65% where FIX M closes (348) held on the first finish 91% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
---
# Batch: models.extract_json drops a valid text-…; FIX: sampo code's closing look (T-4295)…; FIX: sampo code: a done refu…
## Raw request
> T-3530: FIX: models.extract_json drops a valid text-mode action whose string holds an invalid JSON escape (\' from code like name.replace('\'', ...)): retry the decode with lone backslashes doubled. Seen T-2878 step 1, exam s28-020 slow-rust-602726: jarvis-nothink's {"action": "done"} refused 5 turns running as 'No action found'
> T-4368: FIX: sampo code's closing look (T-4295), two leftovers its builder named: a failed gap task's restore leaves the empty directories the gap created; smithbench's reader of a run's terminal event has no test for a 'closed' with more:true followed by nothing (a run killed during the look), though why, code_line and smith.unfinished do
> T-4436: FIX: sampo code: a done refused over an unparsable file can carry on up to 4 times past the turn cap (80+ turns); cap parse refusals like EARLY_DONE_REFUSALS (noticed by the T-4426 builder)
> T-4567: FIX: a Smith run's events.jsonl can hold a line that is not valid JSON (Invalid \escape; seen 2026-11-13 in cascade10l conc-work-queue line 1 and cascade6 sec-team-files line 1, the start event), so a reader of the events fails on the whole file
> T-4881: ambient.py's stale run.pid takeover races: two runs can each unlink a stale pid file and both start (pre-existing; seen by the T-3277 reviewer). Take it over with an atomic rename or O_EXCL create
> T-6479: FIX: adopt checks the exam run id by shape only; confirm the run exists in the bench results before it writes model-live
> T-6493: FIX: run id checks are format-only: models.EXAM_RUN and placebench RUN accept any id in the right shape, so a made-up exam id can cite a live use; verify the id against a recorded exam run
> T-6522: FIX: long_row picks the newest exam pair by file position, but sync.py merges exam.jsonl line by line across machines, so the newest pair can be an older run (T-5323 review)
## Interpretation
Reading 1: do T-3530, T-4368, T-4436, T-4567, T-4881, T-6479, T-6493, T-6522 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6660. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3530: extract_json keeps a valid text-mode action with an invalid JSON escape works :: python3 -m pytest plugin/tests/test_t6660_batch.py -k t3530 -q - [ ] T-4368: a failed gap restore removes the empty directories it created, and a closed look with more true and nothing after reads as closed works :: python3 -m pytest plugin/tests/test_t6660_batch.py -k t4368 -q - [ ] T-4436: a done refused over an unparsable file is capped like EARLY_DONE_REFUSALS works :: python3 -m pytest plugin/tests/test_t6660_batch.py -k t4436 -q - [ ] T-4567: a Smith events.jsonl line that is not valid JSON is skipped by readers works :: python3 -m pytest plugin/tests/test_t6660_batch.py -k t4567 -q - [ ] T-4881: two runs racing on a stale run.pid cannot both start works :: python3 -m pytest plugin/tests/test_t6660_batch.py -k t4881 -q - [ ] T-6479: adopt confirms the exam run id exists in the bench results before it writes model-live works :: python3 -m pytest plugin/tests/test_t6660_batch.py -k t6479 -q - [ ] T-6493: models.EXAM_RUN and placebench RUN reject an id no recorded exam run has works :: python3 -m pytest plugin/tests/test_t6660_batch.py -k t6493 -q - [ ] T-6522: long_row takes the newest exam pair by run time, not file position works — verify with `python3 -m pytest plugin/tests/test_t6660_batch.py -k t6522 -q`
## Non-goals
## Approach (options → choice → why)
1) Prove each member first, then fix only what is red, grouped into lanes by file cluster; a red member gets a failing test first, then its fix. fails if: a fix is applied to a file that does not hold the bug (the cold read found T-6522 lives in rune.py long_row, not sync.py), so every member is re-mapped by a failing test before any edit. 2) Split into 8 lanes, one per member. likely outcome: each fix is about 10-30 lines, so 8 lane starts, gate runs and reviews cost more than the code; same result, slower. 3) use what exists: the T-3530 escape fix already exists (plugin/lib/sampo/models.py:1648-1651, extract_json). likely outcome: T-3530 closes on a pinning test alone, with no new code. fails if: that existing fix is removed before the lane runs. 4) do less: fix only the proven-red members (T-4881 run.pid race at ambient.py:73-74, T-6479 and T-6493 shape-only EXAM_RUN at models.py:1801 and 1864, T-6522 long_row at rune.py:2429-2442), and capture T-4436 and T-4567 with why, since their gaps are not traced. likely outcome: 3-4 fixes land and 2-3 are recorded with proof. Choice 1 (65%): one batch lane per file cluster with per-member proof avoids blind edits; the 35 percent is that the untraced T-4436 and T-4567 gaps turn out to be in files not yet read. Cold rival read (sampo:fm-recon, request-only brief): it confirmed option 1 and the file cluster method; it corrected T-6522's file and the absent placebench.py, and said do-less is premature for T-4436 and T-6479/T-6493, where the code shows a live gap, so T-6479 and T-6493 are kept as fixes. Why not 4 alone: the stale members still need a recorded verdict, and a pinning test is cheap.
## Risks and rollback
Risk: a member's symbol is absent in this tree, so its fix is blind; the proof step (test red first) stops that before any edit. Rollback: each member is its own commit on the lane branch; a bad member is reverted alone, and a member with no red test is closed as stale, not fixed. Risk: the extract_json change alters hot-path parsing; the change is one retry path, measured by the existing extract_json tests.
## Execution prompt
## Steps
1. [ ] T-3530: models.extract_json drops a valid text-mode action whose string holds an invalid JSON…  <- CURRENT
2. [ ] T-4368: FIX: sampo code's closing look (T-4295), two leftovers its builder named: a failed gap…
3. [ ] T-4436: FIX: sampo code: a done refused over an unparsable file can carry on up to 4 times past…
4. [ ] T-4567: FIX: a Smith run's events.jsonl can hold a line that is not valid JSON (Invalid \escape;…
5. [ ] T-4881: ambient.py's stale run.pid takeover races: two runs can each unlink a stale pid file and…
6. [ ] T-6479: Adopt checks the exam run id by shape only; confirm the run exists in the bench results…
7. [ ] T-6493: Run id checks are format-only: models.EXAM_RUN and placebench RUN accept any id in the…
8. [ ] T-6522: FIX: long_row picks the newest exam pair by file position, but sync.py merges exam.jsonl…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:10Z created
- 2026-11-26T02:41:57Z lane: ~/.claude/foreman.lanes/T-6660 on foreman/T-6660
- 2026-11-26T02:43:46Z lane removed: ~/.claude/foreman.lanes/T-6660
- 2026-11-26T02:43:50Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-26T04:12:29Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-26T04:30:08Z lane: ~/.claude/foreman.lanes/T-6660 on foreman/T-6660
- 2026-11-26T04:34:12Z blocked: plan gate deadlock: lane start needs a cold rival read recorded by 'sampo second rival T-6660', and every Bash call (including that command) is refused by the lane-start hook until the lane starts. Approach is filled (4 options, choice 1 at 65%, cold rival read done via sampo:fm-recon and recorded in Approach). Criteria: 8 items written, but the section parsed as one criterion with 8 verify lines; needs one criterion per item. No code was edited. Next: a human or a working second-rival path, then sampo lane start T-6660.
- 2026-11-29T23:14:13Z lane removed: ~/.claude/foreman.lanes/T-6660
## Follow-ups captured
