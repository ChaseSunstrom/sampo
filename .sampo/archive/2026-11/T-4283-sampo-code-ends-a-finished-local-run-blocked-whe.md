---
id: T-4283
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T14:09:47Z
updated: 2026-11-16T02:13:16Z
builder_model: haiku
base: b8afc9c45938c020b8343370e54f8e72f6742a50
base_tree: d5aa0cdc81f53df7002e1e3171d54a753aafcd1c
predict_minutes: 76
predict_attempts: 1
plan0_at: 2026-11-15T21:31:58Z
plan0_scope: []
builder_returned: 2026-11-15T21:48:01Z
lane_stop: merged 2026-11-16T01:23:35Z
verified: strong
unproven: [docs]
lane_verified: 09c1d321b81da8de90fbd15fee1e586ddaad161d
---
# Sampo code ends a finished local run 'blocked' when the close gate names an audit the…
## Raw request
> sampo code ends a finished local run 'blocked' when the close gate names an audit the run never made: exam s8-043 resume-js-723802: 'fm task finish refused: audit missing: adversary (security-sensitive: package.json)'. The close in sampo code reads sampo gates for the task first and makes each audit it names as its own model turn (the lens, what it tried, what held), then finishes
## Interpretation
In the local-model coding harness (sampo code), a run that finished its work ended 'blocked' because the close refused: 'fm task finish refused: audit missing: adversary (security-sensitive: package.json)' (exam item s8-043). The harness closed without first asking which audits the gate requires for this task. Wanted: before finish, the harness reads the gates for the task (the same source sampo gates prints), and for each audit lens the gate names it runs one model turn of its own that asks for that lens (what it tried, what held), then passes each as a lens to finish; if finish still refuses naming a missing audit, that lens is asked once more and finish retried once; an empty or boilerplate audit reply is refused by the slot (the answer must name something tried against the change) and the run ends blocked with that reason, never closes with an empty audit. Reading two (ruled out): relax the gate for local runs; the audit is the point of the gate. Reading three (ruled out): have the harness write a fixed audit text; that is a fake audit.
## Assumptions (confidence)
## Acceptance criteria
- [x] an S run whose change touches a security-sensitive path (package.json) closes: the adversary audit is asked as its own model turn before finish and passed as a lens; a refusal naming a missing audit is retried once for that lens; an empty audit reply is refused by the slot — verify with `python3 plugin/tests/run.py test_smith_small -k close_audit`
## Non-goals
No gate is relaxed; no audit text is written by the harness itself; cloud-model closes are unchanged.
## Approach (options → choice → why)
Option A: use what exists: the harness's close path in plugin/lib/sampo/smith.py (grep finish and lens there), the gates reader behind sampo gates, the existing slot mechanism that refuses an empty reply (the criterion says 'refused by the slot'), plugin/tests/test_smith_small.py with its stub model. Failing test first (close_audit): a stub run touching package.json; today it ends blocked on the missing adversary audit; after the change the stub is asked one audit turn per named lens and the close passes; a stub that answers empty ends blocked with the reason; a refusal naming a lens is retried exactly once. Likely outcome: 60 to 100 lines in smith.py and the test. fails if: the gate's named audits can only be known by attempting finish (then parse the refusal's named lens from finish's structured result, not its wording, or add the field). Option B: always ask all three lenses on every local close. Likely outcome: simpler. fails if: three extra model turns on every small run cost local time for nothing. Option C: do less: only retry after a refusal. fails if: every sensitive-path run pays a failed finish first. Choice A (80%).
## Risks and rollback
Risk: a weak local model writes a thin audit that passes the slot (the slot requires the reply to name what was tried against this diff; the exam's close rate with and without is reported from the stub test only, since exam packs stay out of the repo and out of a builder's reach). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes docs/map/ops-3.md, plugin/tests/test_code.py, plugin/tests/test_smith_survey.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/models.py; past FIXes T-3016, T-3974, T-4284, T-4358, T-4363.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_smith_small.py with a fake model (names contain close_audit): the package.json case from exam s8-043 resume-js-723802; the retry; the empty reply; an M close asks no lens twice
2. [x] _audits_needed, _audit_slot and their use in _finish; the one retry on 'audit missing'
3. [x] one sentence in the docs/map entry for sampo code, on its own continuation line under 2000 characters; python3 plugin/bin/sampo doctor shows 0 fail
4. [x] failing close_audit test; read the gates before finish; one model turn per named lens; one retry on a named missing lens; empty reply ends blocked; test_smith_small green
## Resume here
<!-- auto -->
- 2026-11-15T21:36:17Z step 1/4: red tests in plugin/tests/test_smith_small.py with a fake model (names contain close_audit): the package.json case from exam s8-043 resume-js-723802; the retry; the empty reply; an M close asks no lens twice
- git: worktree-agent-a0d9fba429956ca46; 2 uncommitted: plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py
- touched since last checkpoint: plugin/tests/test_smith_small.py, plugin/lib/sampo/smith.py
## Docs impact
docs/map/files-lib-1.md (the T-4381 line now T-4381, T-4283: lens flow, retry, hollow reply)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_smith_small -k close_audit` → ✗ exit 1 · Ran 7 tests in 17.5s (1 jobs, 8 at a time; slowest: CloseAudit 15s; cpu 15.2 s) / FAILED (1 classes: test_smith_small.CloseAudit) [ran] [tree cee2c5aa3cd8] [world c30dcdb9a4] (2026-11-15T21:34:22Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_small -k close_audit 2>&1 | tail -60` → ✗ exit 1 · Ran 7 tests in 16.4s (1 jobs, 8 at a time; slowest: CloseAudit 15s; cpu 14.1 s) / FAILED (1 classes: test_smith_small.CloseAudit) [ran] [tree 175d329365b3] [world c30dcdb9a4] (2026-11-15T21:37:13Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_small -k close_audit 2>&1 | tail -40` → exit 0 · Ran 8 tests in 12.5s (1 jobs, 8 at a time; slowest: CloseAudit 12s; cpu 10.6 s) / OK [ran] [tree 955fcc58d8cb] [world c30dcdb9a4] (2026-11-15T21:37:51Z)
- (step 1) `python3 plugin/tests/run.py test_smith_small -k close_audit 2>&1 | tail -40` → exit 0 · Ran 8 tests in 12.5s (1 jobs, 8 at a time; slowest: CloseAudit 12s; cpu 10.6 s) / OK [ran] [tree 955fcc58d8cb] [world c30dcdb9a4] (2026-11-15T21:37:51Z)
- (step 2) `python3 plugin/tests/run.py test_smith_small -k close_audit` → exit 0 · Ran 8 tests in 17.3s (1 jobs, 8 at a time; slowest: CloseAudit 16s; cpu 11.7 s) / OK [ran] [tree 955fcc58d8cb] [world c30dcdb9a4] (2026-11-15T21:39:16Z)
- (step 3) `python3 plugin/bin/sampo doctor` → exit 0 · WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md / fm doctor: OK (62 pass, 19 warn, 0 fail) [ran] [tree 1e2f8df9d347] [world c30dcdb9a4] (2026-11-15T21:43:55Z)
- (step 4) `python3 plugin/tests/run.py test_smith_adversary test_code_close_scaffold test_finish_refusal_round` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 8 at a time; slowest: ; cpu 2.4 s); 26 more green in the cache / OK [ran] [tree 1e2f8df9d347] [world c30dcdb9a4] (2026-11-15T21:47:07Z)
- (audit intent) `read check_lens, _audit_slot and _audits_needed in the lane myself (no reviewer agent: a harness-only change with stub tests)` → the close asks each gate-named lens as its own model turn before finish; a refusal naming a lens is retried once (mock-tested only); the harness writes no audit text [tree be8c846e66be] (2026-11-15T21:48:19Z)
- (audit adversary) `can the harness fake or skip an audit` → an empty, copied or under-four-word reply is refused and the run ends blocked; a weak model can still write a thin but passing line: the lens is worded as the run's own model's, not an independent review [tree be8c846e66be] (2026-11-15T21:48:20Z)
- (audit edge) `where the required audits come from` → read from audit_blockers' lines because the gate has no structured form yet (blocked on cli.py and core.py leases; noticed item) [tree be8c846e66be] (2026-11-15T21:48:20Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_small -k close_audit` → exit 0 · Ran 8 tests in 8.3s (8 jobs, 8 at a time; slowest: CloseAudit.test_close_audit_a_tier_m_close_asks_no_lens_twice 2s, CloseAudit.test_close_audit_a_hollow_reply_is_refused_by_the_slot_and_asked_again 2s, CloseAudit.test_close_audit_a_manifest_change_asks_the_adversary_lens_as_its_own_turn_and_passes_it 2s; cpu 11.7 s; waited 5 s of 8 s wall for a slot (61%), 18 s summed over jobs) / OK [ran] [tree 6fe59ff36d26] [world c30dcdb9a4] (2026-11-16T01:23:56Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0d4616795)` → as recorded before the merge, after lane tip 0d4616795 [tree 6fe59ff36d26] (2026-11-16T01:23:56Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0d4616795)` → as recorded before the merge, after lane tip 0d4616795 [tree 6fe59ff36d26] (2026-11-16T01:23:56Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0d4616795)` → as recorded before the merge, after lane tip 0d4616795 [tree 6fe59ff36d26] (2026-11-16T01:23:56Z)
## Log
- 2026-11-11T14:09:47Z created
- 2026-11-11T14:19:33Z set tier=M
- 2026-11-11T14:19:35Z planned: it has criteria and steps
- 2026-11-15T21:02:08Z planned 2026-11-15; not launched: both builder lanes are busy (T-4743, T-4154); T-4155 is ahead of it
- 2026-11-15T21:31:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4283.builder.md
- 2026-11-15T21:31:58Z focused
- 2026-11-15T21:31:58Z predicted from its closes: 76 min, 1 attempt(s)
- 2026-11-15T21:48:01Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T00:24:50Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 526 affected test module(s), failing test_close_gates.CloseGates; blamed: its diff touches what test_close_gates tests
      File "/tmp/sampo-train-_kovkhf_/plugin/tests/test_close_gates.py", line 139, in test_a_slow_close_names_its_slowest_run
        self.assertRegex(r.stdout, r"Slowest: sleep 1 \d+ s \(of \d+ s\)")
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: Regex didn't match: 'Slowest: sleep 1 \\d+ s \\(of \\d+ s\\)' not found in 'linked tests: no reusable gate pass: no full gate run is recorded\nT-0001 done (verification: ok — 2 ran, 0 typed).\nNothing needed from you: each criterion was proved by its own check.\nLedger: head f072ae9c86c47018 (13 chained lines)\nSlowest: python3 tests/run.py test_calc 2 s (of 3 s)\nClose steps (3.3 s): verify 1.0 s, record 0.0 s, affected 2.0 s (ran), advice 0.0 s, done 0.1 s, sentinel 0.0 s, landed 0.0 s, other 0.1 s\nLanded: not committed (1 file uncommitted)\n'
    
    ----------------------------------------------------------------------
    Ran 1 test in 3.777s
    
    FAILED (failures=1)
    
      failed class: test_close_gates.CloseGates.test_a_slow_close_names_its_slowest_run
    
    Ran 8700 tests in 1083.0s (3407 jobs, 8 at a time; slowest: Compare 111s, Worker 95s, KeptArmPairs 83s; cpu 5520.5 s; waited 1040 s of 1083 s wall for a slot (96%), 2104 s summed over jobs); 1856 more green in the cache; joined 8 (42 tests green in a run beside this one)
    
    FAILED (1 classes: test_close_gates.CloseGates.test_a_slow_close_names_its_slowest_run)
- 2026-11-16T00:26:54Z train 1115k blamed it for test_close_gates.CloseGates.test_a_slow_close_names_its_slowest_run; the class is green in the lane and on trunk at load 12: the test expects its 1 s sleep to be the slowest run and the linked tests took 2 s under load 28. A load-fragile test, not the lane's code
- 2026-11-16T01:23:35Z merged worktree-agent-a0d9fba429956ca46 in merge train
- 2026-11-16T01:24:15Z done
- 2026-11-16T01:24:20Z committed 90d072117 (1 file)
- 2026-11-16T01:24:23Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0d9fba429956ca46
- 2026-11-16T02:13:16Z verified: the full suite is green on 90d072117, which contains 09c1d321b
## Follow-ups captured
## Why not caught
The close was tested with changes to plain source files, so the gate never asked an S run for an audit; nothing asked what the done gate can require that the close does not bring, the question _gaps_needed answered for three fields and not for audits.
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4381 [FIX M, done, 3 steps] FIX: sampo code's close is blocked for a missing adversary audit ('audit missing:… — lesson: When a gate asks for something a run cannot gi…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
## Close fields
CHANGELOG: sampo code's close now reads the gate for the audits it still owes (a manifest change owes the adversary one), asks each lens as a model turn of its own, retries a lens the gate still names after a refusal once, and ends blocked on an empty or hollow reply instead of closing with no audit (T-4283).
TITLE: sampo code asks each audit lens the gate names as its own turn (T-4283)
LESSON: A gate's named requirements should be read from the gate's own groups before the close, not learned from a refusal's wording, and a retry on a refusal needs a mock-level test when the gate can't be made to refuse mid-run.
NUMBERS: none: behaviour fix, no metric measured (exam packs stay out of a builder's reach)
DOCS: docs/map/files-lib-1.md (the T-4381 line now T-4381, T-4283: lens flow, retry, hollow reply)
WHY-NOT-CAUGHT: T-4381 tested the manifest case with a Cargo.toml run only. No test covered a gate-named lens beyond adversary, a hollow reply, or a refusal after the first ask, and the S close only checked the files it knew were sensitive.
## Measurements
none: behaviour fix, no metric measured (exam packs stay out of a builder's reach)
## Lessons
- A gate's named requirements should be read from the gate's own groups before the close, not learned from a refusal's wording, and a retry on a refusal needs a mock-level test when the gate can't be made to refuse mid-run.
## Files touched
- plugin/tests/test_smith_small.py
- plugin/lib/sampo/smith.py
- docs/map/files-lib-1.md
