---
id: T-6601
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/traces.py, plugin/tests/test_batch.py, plugin/tests/test_traces.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/wired.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/train.py, site/forge.css, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:26Z
updated: 2026-11-30T03:29:56Z
asked: derived
batch: [T-3025, T-4745, T-4762, T-4772, T-4790, T-5310, T-5311, T-5312]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_batch, python3 plugin/tests/run.py test_traces]
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-30T01:44:25Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/traces.py, plugin/tests/test_batch.py, plugin/tests/test_traces.py]
builder_model: haiku
review_tree: e415f50b9839
changes_asked: a91224c3b156cdee3
changes_asked_at: 2026-11-30T01:58:13Z
changes_asked_tree: eba97a48a591
ptier: normal
ptier_why: claimed M; 4 files; 200 changed lines; no linked test for plugin/lib/sampo/lanes.py, plugin/lib/sampo/wired.py, site/forge.css
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T02:28:26Z
returned_tip: d2cca5915a6494460466e6ec2fe8f03371353bcf
deferred_to: T-8518
deferred_tree: e415f50b9839
reviewed_tip: 8c0a590aaf3fb2c3843007a1295b7d0243d33723
accepted_tip: 8c0a590aaf3fb2c3843007a1295b7d0243d33723
accepted_at: 1796005940.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T03:29:35Z
---
# Batch: --export` and `--traces` can be passed …; - `announce` is a side effect inside th…; _cant_fail` runs only on cri…
## Raw request
> T-3025: --export` and `--traces` can be passed together, and `--traces` is then silently ignored (`louhi.py:4246-4254`)
> (noticed by an agent; research T-2995-review)
> T-4745: - `announce` is a side effect inside the read function `core.state_dict`, so reading state can send a notification
> (noticed by an agent; research T-4742-review)
> T-4762: _cant_fail` runs only on criteria added in `_piece`. The first plan's `check_plan` is a separate path and may not share the same gaps
> (noticed by an agent; research T-4292-review)
> T-4772: _held_paths` (lanes.py:4318) ignores the `PROC` constant at line 113 and duplicates the `/proc` logic that `_busy_dirs` already handles for macOS. A single shared helper would fix both
> (noticed by an agent; research T-4764-review)
> T-4790: - `_plan` at 7533-7539: if `_whole` returns an answer plan, `_plan_problem` reads `run.plan["criteria"]` and raises `KeyError`. This predates the commit
> (noticed by an agent; research T-4293-review)
> T-5310: _first_state` has no way to say "held by its check", so any held lane named `--first` gets the generic catch-all line
> (noticed by an agent; research T-4767-recheck)
> T-5311: forge.css x135–x142 and x169–x172 may be orphaned rules
> (noticed by an agent; research T-4842-review)
> T-5312: from sampo.core import(write_meta as w); w(p,1)` and `from sampo.core import set_panic` already passed before this change (the `import\s+` requirement and the bare-`sampo` lookahead), so the guard ha…
> (noticed by an agent; research T-4893-review)
## Interpretation
Reading 1: do T-3025, T-4745, T-4762, T-4772, T-4790, T-5310, T-5311, T-5312 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6601. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3025: --export` and `--traces` can be passed together, and `--traces` is then silently ignored… works — verify with `python3 plugin/tests/run.py test_serve -k ExportTracesConflict`
- [x] T-4745: - `announce` is a side effect inside the read function `core.state_dict`, so reading… works — verify with `python3 plugin/tests/run.py test_serve -k ReadStateSilent`
- [x] T-4762: _cant_fail` runs only on criteria added in `_piece`. The first plan's `check_plan` is a… works — verify with `python3 plugin/tests/run.py test_serve -k CantFailFirstPlan`
- [x] T-4772: _held_paths` (lanes.py:4318) ignores the `PROC` constant at line 113 and duplicates the… works — verify with `python3 plugin/tests/run.py test_serve -k HeldPathsProc`
- [x] T-4790: - `_plan` at 7533-7539: if `_whole` returns an answer plan, `_plan_problem` reads… works — verify with `python3 plugin/tests/run.py test_serve -k PlanAnswerNoKeyError`
- [x] T-5310: _first_state` has no way to say "held by its check", so any held lane named `--first`… works — verify with `python3 plugin/tests/run.py test_serve -k FirstStateHeldByCheck`
- [x] T-5311: forge.css x135–x142 and x169–x172 may be orphaned rules works — verify with `python3 plugin/tests/run.py test_serve -k ForgeCssOrphans`
- [x] T-5312: From sampo.core import(write_meta as w); w(p,1)` and `from sampo.core import set_panic`… works — verify with `python3 plugin/tests/run.py test_serve -k ImportGuardWriteMeta`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add one new `-k` selector per member to `plugin/tests/run.py test_serve`, write each test first so it fails on the current code, then fix each bug until its selector passes. fails if: the runner exits 0 when a selector matches no tests, so a missing test would pass the gate. 2. do less: fix only T-3025, T-4745, T-4762, T-4772, T-4790, T-5310 and T-5312 now, and leave T-5311 (CSS) for a later batch. likely outcome: the batch closes with one member unfinished, which Reading 1 does not allow. 3. separate helper: write the shared `/proc` helper for T-4772 first, then build the other members on it. fails if: the helper changes macOS `_busy_dirs` behaviour, which the T-4772 brief says must stay the same. Choice 1 (60%): it matches Reading 1 and keeps the batch to one gate run, with the new tests written before any fix. The main risk is the zero-match case in option 1, so the close step must confirm each selector ran at least one test.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6896, T-7297, T-7702.
## Execution prompt
## Steps
1. [x] T-3025: --export` and `--traces` can be passed together, and `--traces` is then silently ignored…
2. [x] T-4745: - `announce` is a side effect inside the read function `core.state_dict`, so reading…
3. [x] T-4762: _cant_fail` runs only on criteria added in `_piece`. The first plan's `check_plan` is a…
4. [x] T-4772: _held_paths` (lanes.py:4318) ignores the `PROC` constant at line 113 and duplicates the…
5. [x] T-4790: - `_plan` at 7533-7539: if `_whole` returns an answer plan, `_plan_problem` reads…
6. [x] T-5310: _first_state` has no way to say "held by its check", so any held lane named `--first`…
7. [x] T-5311: forge.css x135–x142 and x169–x172 may be orphaned rules
8. [x] T-5312: From sampo.core import(write_meta as w); w(p,1)` and `from sampo.core import set_panic`…
## Resume here
<!-- auto -->
- 2026-11-30T01:58:13Z steps 8/8 done
- git: foreman/T-6601; 4 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/wired.py, plugin/tests/test_serve.py, site/forge.css
- failures met: 0: arithmetic syntax error in expression (error token is "0"); train.py:0: print(f"sampo lane land: --first {t}: " + _first_state(by_id.get(t), t, why, …
## Docs impact
none: internal tests and code; no user docs beyond the changelog line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_serve -k ExportTracesConflict` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 7 at a time; slowest: ExportTracesConflict 0s; cpu 1.3 s) / OK [ran] [tree eba97a48a591] [world c30dcdb9a4] (2026-11-30T01:48:15Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k ReadStateSilent` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 7 at a time; slowest: ReadStateSilent 0s; cpu 1.3 s) / OK [ran] [tree eba97a48a591] [world c30dcdb9a4] (2026-11-30T01:48:18Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k CantFailFirstPlan` → exit 0 · Ran 2 tests in 2.0s (1 jobs, 7 at a time; slowest: CantFailFirstPlan 0s; cpu 1.2 s) / OK [ran] [tree eba97a48a591] [world c30dcdb9a4] (2026-11-30T01:48:21Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k HeldPathsProc` → exit 0 · Ran 1 tests in 9.9s (1 jobs, 7 at a time; slowest: HeldPathsProc 0s; cpu 1.2 s; waited 8 s of 10 s wall for a slot (78%), 8 s summed over jobs) / OK [ran] [tree eba97a48a591] [world c30dcdb9a4] (2026-11-30T01:48:32Z)
- (step 5) `python3 plugin/tests/run.py test_serve -k PlanAnswerNoKeyError` → exit 0 · Ran 1 tests in 7.4s (1 jobs, 7 at a time; slowest: PlanAnswerNoKeyError 6s; cpu 4.8 s) / OK [ran] [tree eba97a48a591] [world c30dcdb9a4] (2026-11-30T01:48:41Z)
- (step 6) `python3 plugin/tests/run.py test_serve -k FirstStateHeldByCheck` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 7 at a time; slowest: FirstStateHeldByCheck 0s; cpu 1.2 s) / OK [ran] [tree eba97a48a591] [world c30dcdb9a4] (2026-11-30T01:48:44Z)
- (step 7) `python3 plugin/tests/run.py test_serve -k ForgeCssOrphans` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 7 at a time; slowest: ForgeCssOrphans 0s; cpu 1.2 s) / OK [ran] [tree eba97a48a591] [world c30dcdb9a4] (2026-11-30T01:48:47Z)
- (step 8) `python3 plugin/tests/run.py test_serve -k ImportGuardWriteMeta` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 7 at a time; slowest: ImportGuardWriteMeta 0s; cpu 1.2 s) / OK [ran] [tree eba97a48a591] [world c30dcdb9a4] (2026-11-30T01:48:50Z)
- (audit intent) `reviewer: read the criteria against the diff, and each member's code path` → 4 findings, all fixed: forge.css cue rules and keyframes removed and the test asserts none survive (T-5311); import lists read every name (T-5312); two lanes.py /proc sites routed through PROC; ReadStateSilent runs the real step_down (T-4745). T-3025, T-4762, T-4790, T-5310 pinned by tests (code already on base). [tree c456412726a7] (2026-11-30T02:08:24Z)
- (audit adversary) `reviewer: looked for destructive sinks and unsafe reads reachable from the diff` → clean: kill_group refuses non-plain pids (killsafe.py:98-104); the handoff unlink runs after the pid match (serve.py:1918-1949). The import guard only changes which names count as references; it deletes nothing. [tree c456412726a7] (2026-11-30T02:08:25Z)
- (audit edge) `reviewer: looked for edges at the PROC routing and the import regexes` → PROC routing: on Linux PROC is /proc, so behaviour is unchanged; a host with another PROC is now read through it. Multi-name and multi-line import lists are tested. live.py has its own /proc reads: captured in T-5165's follow-ups. [tree c456412726a7] (2026-11-30T02:08:25Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k ExportTracesConflict` → exit 0 · Ran 1 tests in 4.5s (1 jobs, 16 at a time; slowest: ExportTracesConflict 0s; cpu 1.3 s) / OK [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:08:44Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k ReadStateSilent` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: ReadStateSilent 0s; cpu 1.3 s) / OK [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:08:47Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k CantFailFirstPlan` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: CantFailFirstPlan 0s; cpu 1.3 s) / OK [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:08:50Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k HeldPathsProc` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: HeldPathsProc 0s; cpu 1.3 s) / OK [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:08:52Z)
- (step 5) `python3 plugin/tests/run.py test_serve -k PlanAnswerNoKeyError` → exit 0 · Ran 1 tests in 5.9s (1 jobs, 16 at a time; slowest: PlanAnswerNoKeyError 5s; cpu 4.8 s) / OK [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:08:59Z)
- (step 6) `python3 plugin/tests/run.py test_serve -k FirstStateHeldByCheck` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: FirstStateHeldByCheck 0s; cpu 1.4 s) / OK [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:09:02Z)
- (step 7) `python3 plugin/tests/run.py test_serve -k ForgeCssOrphans` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: ForgeCssOrphans 0s; cpu 1.3 s) / OK [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:09:05Z)
- (step 8) `python3 plugin/tests/run.py test_serve -k ImportGuardWriteMeta` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: ImportGuardWriteMeta 0s; cpu 1.3 s) / OK [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:09:07Z)
- (step 7) `sampo shot site/index.html --out ~/.cache/claude-ops/t6601-shot --width 1280` → exit 0 · poster.png (frame-00.png: the most painted of 5) / note: console: 1 logged error: "Failed to load resource: net::ERR_FAILED" (failed) [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:10:06Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ExportTracesConflict` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:08:44Z [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:10:12Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ReadStateSilent` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:08:47Z [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:10:12Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k CantFailFirstPlan` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:08:50Z [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:10:12Z)
- (ac 4) `python3 plugin/tests/run.py test_serve -k HeldPathsProc` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:08:52Z [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:10:12Z)
- (ac 5) `python3 plugin/tests/run.py test_serve -k PlanAnswerNoKeyError` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:08:59Z [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:10:12Z)
- (ac 6) `python3 plugin/tests/run.py test_serve -k FirstStateHeldByCheck` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:09:02Z [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:10:12Z)
- (ac 7) `python3 plugin/tests/run.py test_serve -k ForgeCssOrphans` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:09:05Z [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:10:12Z)
- (ac 8) `python3 plugin/tests/run.py test_serve -k ImportGuardWriteMeta` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:09:07Z [ran] [tree c456412726a7] [world c30dcdb9a4] (2026-11-30T02:10:12Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ExportTracesConflict` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: ExportTracesConflict 0s; cpu 1.2 s) / OK [ran] [tree ce96c8d9182446c578697f66af1f98d726c2594f] [world c30dcdb9a4] (2026-11-30T02:28:48Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ReadStateSilent` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: ReadStateSilent 0s; cpu 1.2 s) / OK [ran] [tree ce96c8d9182446c578697f66af1f98d726c2594f] [world c30dcdb9a4] (2026-11-30T02:28:48Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k CantFailFirstPlan` → exit 0 · Ran 2 tests in 1.4s (1 jobs, 16 at a time; slowest: CantFailFirstPlan 0s; cpu 1.1 s) / OK [ran] [tree ce96c8d9182446c578697f66af1f98d726c2594f] [world c30dcdb9a4] (2026-11-30T02:28:48Z)
- (ac 4) `python3 plugin/tests/run.py test_serve -k HeldPathsProc` → exit 0 · Ran 2 tests in 1.4s (1 jobs, 16 at a time; slowest: HeldPathsProc 0s; cpu 1.2 s) / OK [ran] [tree ce96c8d9182446c578697f66af1f98d726c2594f] [world c30dcdb9a4] (2026-11-30T02:28:48Z)
- (ac 5) `python3 plugin/tests/run.py test_serve -k PlanAnswerNoKeyError` → exit 0 · Ran 1 tests in 5.7s (1 jobs, 16 at a time; slowest: PlanAnswerNoKeyError 4s; cpu 4.7 s) / OK [ran] [tree ce96c8d9182446c578697f66af1f98d726c2594f] [world c30dcdb9a4] (2026-11-30T02:28:48Z)
- (ac 6) `python3 plugin/tests/run.py test_serve -k FirstStateHeldByCheck` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: FirstStateHeldByCheck 0s; cpu 1.2 s) / OK [ran] [tree ce96c8d9182446c578697f66af1f98d726c2594f] [world c30dcdb9a4] (2026-11-30T02:28:48Z)
- (ac 7) `python3 plugin/tests/run.py test_serve -k ForgeCssOrphans` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: ForgeCssOrphans 0s; cpu 1.2 s) / OK [ran] [tree ce96c8d9182446c578697f66af1f98d726c2594f] [world c30dcdb9a4] (2026-11-30T02:28:48Z)
- (ac 8) `python3 plugin/tests/run.py test_serve -k ImportGuardWriteMeta` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: ImportGuardWriteMeta 0s; cpu 1.2 s) / OK [ran] [tree ce96c8d9182446c578697f66af1f98d726c2594f] [world c30dcdb9a4] (2026-11-30T02:28:48Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ce96c8d91824] (2026-11-30T02:30:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ce96c8d91824] (2026-11-30T02:30:50Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e415f50b9839] (2026-11-30T02:32:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e415f50b9839] (2026-11-30T02:32:15Z)
- (audit edge) `fm audit run (findings deferred to T-8518)` → ok [tree e415f50b9839] (2026-11-30T02:32:16Z)
## Log
- 2026-11-26T01:49:26Z created
- 2026-11-29T14:48:16Z planning pass: fill refused: the reply has no entry for it
- 2026-11-29T15:18:45Z planning pass: fill refused: verify `python3 -I -m pytest -q -k 'export and traces'` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T17:14:35Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T17:14:43Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/traces.py, plugin/tests/test_batch.py, plugin/tests/test_traces.py
- 2026-11-30T01:44:22Z lane: ~/.claude/foreman.lanes/T-6601 on foreman/T-6601
- 2026-11-30T01:44:25Z focused
- 2026-11-30T01:44:25Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-30T01:47:12Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/traces.py', 'plugin/tests/test_batch.py', 'plugin/tests/test_traces.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/wired.py', 'plugin/lib/sampo/smith.py', 'plugin/lib/sampo/train.py', 'site/forge.css', 'plugin/tests/test_serve.py']
- 2026-11-30T01:47:15Z scope widened to the files the eight members' bugs live in (lanes.py _busy_dirs/_held_paths T-4772, wired.py import regex T-5312, site/forge.css .cue orphan T-5311, and the test file the criteria verify through, test_serve.py); the brief named only cli/traces, but the members' code is elsewhere
- 2026-11-30T02:10:28Z done
- 2026-11-30T02:10:38Z committed d5dd28d2bc (5 files)
- 2026-11-30T02:28:26Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:35Z merged foreman/T-6601 in merge train
- 2026-11-30T03:29:56Z lane removed: ~/.claude/foreman.lanes/T-6601
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6746 [FIX M, blocked, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-6622 [FIX M, blocked, 8 steps] Batch: test_bench_hooks Modules (T-3139) is fl…; - plugin/tests/test_lane_land.py:27 set…; test_board_verbs release_che…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Measurements
none: lanes.py hot path gets the same syscalls on Linux (PROC is /proc); the change is path joins and a helper call, no new reads
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A pin test that mocks the code it checks, or checks one selector of several, passes on the bug: exercise the real call chain and every sibling form (the .cue rules; the second name of an import list)
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/wired.py
- site/forge.css
- plugin/tests/test_serve.py
