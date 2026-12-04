---
id: T-6718
type: FIX
tier: L
status: done
priority: normal
scope: [plugin/lib/sampo/update.py, plugin/lib/sampo/plugins.py, plugin/lib/fmguard.py, plugin/tests/test_update.py, plugin/tests/test_plugins.py, plugin/tests/test_ship_refusal_names.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/tests/test_supply_delta.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py]
depends_on: []
source: user
created: 2026-11-26T01:50:41Z
updated: 2026-11-30T03:59:46Z
asked: derived
batch: [T-4164, T-4539]
planned_by: run-plan
rival_at: 2026-11-29T14:32:47Z
rival_split: true
plan_verify: [python3 -m pytest plugin/tests/test_update.py -q, python3 -m pytest plugin/tests/test_plugins.py -q, python3 -m pytest plugin/tests/test_ship_refusal_names.py -q]
lane_branch: foreman/T-6718
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 74
predict_attempts: 2
plan0_at: 2026-11-30T00:43:34Z
plan0_scope: [plugin/lib/sampo/update.py, plugin/lib/sampo/plugins.py, plugin/lib/fmguard.py, plugin/tests/test_update.py, plugin/tests/test_plugins.py, plugin/tests/test_ship_refusal_names.py]
builder_model: haiku
review_tree: 352a8f130326
changes_asked: aa8c6c5473fe52291
changes_asked_at: 2026-11-30T01:21:30Z
changes_asked_tree: 598e56e54e9e
ptier: risky
ptier_why: claimed L
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T01:32:06Z
returned_tip: d6e6945a77f20969007628d982100e07385776bc
deferred_to: T-8496
deferred_tree: 352a8f130326
reviewed_tip: 3fcecd7ab850793f540413f5dfad5a9da81d8f6b
accepted_tip: 3fcecd7ab850793f540413f5dfad5a9da81d8f6b
accepted_at: 1796003485.5
pilot_outcome: accepted
pilot_reason: 
lane_stop: refused 2026-11-30T03:29:54Z
lane_stop_tip: 3fcecd7ab850793f540413f5dfad5a9da81d8f6b
---
# Batch: A refusal that names its own rewrite is…; FIX: a third-party plugin auto-update t…
## Raw request
> T-4164: FIX: a refusal that names its own rewrite is hit again and again (the self-matching pgrep/pkill refusal: 106 lines in one session, 3 more in the next session's first 2 minutes, T-4157): where the passing form is mechanical, rewrite the command in the hook (updatedInput) or learn it per session so the second hit can't happen
> T-4539: FIX: a third-party plugin auto-update turns sampo doctor's supply-chain check red, and every train then refuses ('the base is red') with the reason only in the train's own output: on 2026-11-12 a nine-lane train spent 27 minutes re-running criteria before saying so, and the land loop would have refused every cycle silently. The train checks the base (doctor) before any criteria re-run; a base refusal goes to land.log and the session's Next line; the supply-chain message names what changed against the accepted baseline (here: one added matcher running an already accepted command) so the review is minutes
## Interpretation
Reading 1: do T-4164, T-4539 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6718. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4164: A refusal that names its own rewrite is hit again and again (the self-matching… works — verify with `python3 -I plugin/tests/run.py -k t4164`
- [x] T-4539: FIX: a third-party plugin auto-update turns sampo doctor's supply-chain check red, and… works — verify with `python3 -I plugin/tests/run.py -k t4539`
## Non-goals
## Approach (options → choice → why)
1. use what exists: rewrite the self-matching pgrep/pkill command through updatedInput in the existing hook, and add the base check to the existing doctor call in the train; fails if: the rewrite matches a different process than the refused command meant to target. 2. do less: add only a clearer refusal note for T-4164 and a base check ahead of criteria for T-4539; likely outcome: the second hit still happens whenever the note is ignored. 3. learn the accepted rewrite per session in stored state so the second hit is skipped; fails if: the state is lost across sessions, as happened between T-4157 sessions. Choice 1 (60%): the mechanical rewrite removes the repeat without depending on memory, and the base check is a small, separate change.
## Risks and rollback
If the pgrep/pkill rewrite is wrong, it may match or kill a process the user did not intend, and if the base check is wrong, a red base could be accepted silently and the land loop would proceed. Undo: revert the batch commit; the hook goes back to refusing without a rewrite and the train goes back to re-running criteria before the base check.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard_sampo.py, plugin/tests/test_guard.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_guard_overrefusal.py; past FIXes T-3538, T-6689.
## Execution prompt
## Steps
1. [x] T-4164: A refusal that names its own rewrite is hit again and again (the self-matching…
2. [x] T-4539: FIX: a third-party plugin auto-update turns sampo doctor's supply-chain check red, and…
## Resume here
<!-- auto -->
- 2026-11-30T01:20:38Z steps 2/2 done
- git: foreman/T-6718; 7 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/tests/test_hooks.py, plugin/tests/test_lane_train.py, plugin/tests/test_supply_delta.py
## Docs impact
none: guard internals and the supply-chain hold; no user-facing doc describes the refusal rewrite or the hold
## Verification evidence
- (ac 1) `timeout 600 python3 -I plugin/tests/run.py -k t4164 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 7.9s (1 jobs, 7 at a time; slowest: PreToolUse 1s; cpu 5.8 s) / FAILED (1 classes: test_hooks.PreToolUse) [ran] [tree 64279ab7788e] [world c30dcdb9a4] (2026-11-30T00:46:14Z)
- (ac 1) `timeout 600 python3 -I plugin/tests/run.py -k t4164 2>&1 | tail -25` → exit 0 · Ran 2 tests in 3.7s (1 jobs, 7 at a time; slowest: PreToolUse 2s; cpu 2.1 s) / OK [ran] [tree 720b07cd5e8d] [world c30dcdb9a4] (2026-11-30T00:46:35Z)
- (step 1) `timeout 600 python3 -I plugin/tests/run.py -k t4164 2>&1 | tail -25` → exit 0 · Ran 2 tests in 3.7s (1 jobs, 7 at a time; slowest: PreToolUse 2s; cpu 2.1 s) / OK [ran] [tree 720b07cd5e8d] [world c30dcdb9a4] (2026-11-30T00:46:35Z)
- (ac 1) `timeout 580 python3 -I plugin/tests/run.py -k t4164 2>&1 | tail -n 30` → exit 0 · Ran 2 tests in 5.0s (1 jobs, 7 at a time; slowest: PreToolUse 2s; cpu 2.5 s) / OK [ran] [tree 5f7e80ec094b] [world c30dcdb9a4] (2026-11-30T01:00:03Z)
- (step 2) `timeout 580 python3 -I plugin/tests/run.py -k t4164 2>&1 | tail -n 30` → exit 0 · Ran 2 tests in 5.0s (1 jobs, 7 at a time; slowest: PreToolUse 2s; cpu 2.5 s) / OK [ran] [tree 5f7e80ec094b] [world c30dcdb9a4] (2026-11-30T01:00:03Z)
- (ac 2) `timeout 580 python3 -I plugin/tests/run.py -k t4539 2>&1 | tail -n 30` → exit 0 · Ran 3 tests in 2.5s (2 jobs, 7 at a time; slowest: Train 1s, SupplyDelta 0s; cpu 1.7 s) / OK [ran] [tree 3cdf1c5cfe31] [world c30dcdb9a4] (2026-11-30T01:01:03Z)
- (step 1) `python3 -I plugin/tests/run.py -k t4164` → exit 0 · Ran 2 tests in 3.8s (1 jobs, 7 at a time; slowest: PreToolUse 2s; cpu 2.1 s) / OK [ran] [tree 3cdf1c5cfe31] [world c30dcdb9a4] (2026-11-30T01:01:10Z)
- (step 2) `python3 -I plugin/tests/run.py -k t4539` → exit 0 · Ran 3 tests in 2.7s (2 jobs, 7 at a time; slowest: Train 1s, SupplyDelta 0s; cpu 1.7 s) / OK [ran] [tree 3cdf1c5cfe31] [world c30dcdb9a4] (2026-11-30T01:01:14Z)
- (step 1) `python3 -I plugin/tests/run.py -k t4164` → exit 0 · Ran 2 tests in 3.2s (1 jobs, 7 at a time; slowest: PreToolUse 1s; cpu 2.1 s) / OK [ran] [tree 598e56e54e9e] [world c30dcdb9a4] (2026-11-30T01:17:32Z)
- (step 2) `python3 -I plugin/tests/run.py -k t4539` → exit 0 · Ran 3 tests in 3.0s (2 jobs, 7 at a time; slowest: Train 1s, SupplyDelta 0s; cpu 1.7 s) / OK [ran] [tree 598e56e54e9e] [world c30dcdb9a4] (2026-11-30T01:17:37Z)
- (ac 1) `timeout 300 python3 -I plugin/tests/run.py -k t4164 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)|cmd=" | head -n 20` → ✗ exit 1 · Ran 2 tests in 7.9s (1 jobs, 7 at a time; slowest: PreToolUse 3s; cpu 2.3 s) / FAILED (1 classes: test_hooks.PreToolUse) [ran] [tree a6dde2c420d7] [world c30dcdb9a4] (2026-11-30T01:22:20Z)
- (ac 1) `timeout 300 python3 -I plugin/tests/run.py -k t4164 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)|cmd=" | head -n 20` → exit 0 · Ran 2 tests in 5.4s (1 jobs, 7 at a time; slowest: PreToolUse 3s; cpu 2.3 s) / OK [ran] [tree 54edbb728e6b] [world c30dcdb9a4] (2026-11-30T01:22:35Z)
- (step 1) `python3 -I plugin/tests/run.py -k t4164` → exit 0 · Ran 2 tests in 5.7s (1 jobs, 7 at a time; slowest: PreToolUse 3s; cpu 2.3 s) / OK [ran] [tree 993d49d17f47] [world c30dcdb9a4] (2026-11-30T01:26:22Z)
- (audit intent) `sampo:fm-reviewer` → MEDIUM, kept by decision: the hold pre-check runs only the supply check, so other doctor FAILs still reach the criteria re-run; T-4539 names the supply-chain FAIL (decision recorded, follow-up for the rest) [tree 993d49d17f47] (2026-11-30T01:26:39Z)
- (audit adversary) `sampo:fm-reviewer, 2 passes` → pass 1: two HIGH bypasses in the wait-chain gate (double-quoted $( and an escaped quote hid live text from the masker); fixed by a quote-aware scan with both cases in the refused test; pass 2 on the fixed gate: no verified bypass; LOW hardening applied (blank-only word split, name() definitions refused) [tree 993d49d17f47] (2026-11-30T01:26:40Z)
- (audit edge) `sampo:fm-reviewer` → no verified findings; not traced: a corrupt supply.json on the write=False path (doctor.py supply_hold) [tree 993d49d17f47] (2026-11-30T01:26:41Z)
- (audit operator) `sampo:fm-reviewer` → LOW: NUMBERS was empty; the train now hashes the plugin tree once per train start, not measured (see NUMBERS line) [tree 993d49d17f47] (2026-11-30T01:26:42Z)
- (audit maintainer) `sampo:fm-reviewer` → MEDIUM fixed: the refused test lacked double-quote substitution and escaped-quote cases, now added; LOW matcher wording left as is (it names the event and says matcher) [tree 993d49d17f47] (2026-11-30T01:26:43Z)
- (step 1) `python3 -I plugin/tests/run.py -k t4164` → ✗ exit 1 · Ran 2 tests in 18.3s (1 jobs, 7 at a time; slowest: PreToolUse 4s; cpu 7.2 s) / FAILED (1 classes: test_hooks.PreToolUse) (start tree + this task's tests) [ran] [tree 993d49d17f47] [world c30dcdb9a4] (2026-11-30T01:26:59Z)
- (step 1) `python3 -I plugin/tests/run.py -k t4164` → exit 0 · Ran 2 tests in 5.6s (1 jobs, 7 at a time; slowest: PreToolUse 3s; cpu 2.2 s) / OK [ran] [tree 993d49d17f47] [world c30dcdb9a4] (2026-11-30T01:26:59Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t4164` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T01:26:59Z [ran] [tree 993d49d17f47] [world c30dcdb9a4] (2026-11-30T01:30:57Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t4539` → exit 0 · Ran 3 tests in 3.2s (2 jobs, 7 at a time; slowest: Train 1s, SupplyDelta 0s; cpu 1.8 s) / OK [ran] [tree 993d49d17f47] [world c30dcdb9a4] (2026-11-30T01:30:57Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t4164` → exit 0 · Ran 2 tests in 4.5s (1 jobs, 7 at a time; slowest: PreToolUse 2s; cpu 2.2 s) / OK [ran] [tree 80892b0459fcf9ad1d3cc9b52caba8def1f7a9f8] [world c30dcdb9a4] (2026-11-30T01:32:17Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t4539` → exit 0 · Ran 3 tests in 2.8s (2 jobs, 7 at a time; slowest: Train 1s, SupplyDelta 0s; cpu 1.7 s) / OK [ran] [tree 80892b0459fcf9ad1d3cc9b52caba8def1f7a9f8] [world c30dcdb9a4] (2026-11-30T01:32:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 80892b0459fc] (2026-11-30T01:39:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 80892b0459fc] (2026-11-30T01:39:39Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 352a8f130326] (2026-11-30T01:51:20Z)
- (audit adversary) `fm audit run (findings deferred to T-8496)` → ok [tree 352a8f130326] (2026-11-30T01:51:20Z)
- (audit edge) `fm audit run (findings deferred to T-8496)` → ok [tree 352a8f130326] (2026-11-30T01:51:21Z)
- (audit operator) `fm audit run (findings deferred to T-8496)` → ok [tree 352a8f130326] (2026-11-30T01:51:22Z)
- (audit maintainer) `fm audit run (findings deferred to T-8496)` → ok [tree 352a8f130326] (2026-11-30T01:51:22Z)
## Log
- 2026-11-26T01:50:41Z created
- 2026-11-29T14:30:33Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T15:01:31Z planning pass: wrote dissent from one model call
- 2026-11-29T15:01:39Z planning pass: scope plugin/lib/sampo/update.py, plugin/lib/sampo/plugins.py, plugin/lib/fmguard.py, plugin/tests/test_update.py, plugin/tests/test_plugins.py, plugin/tests/test_ship_refusal_names.py
- 2026-11-30T00:43:31Z lane: ~/.claude/foreman.lanes/T-6718 on foreman/T-6718
- 2026-11-30T00:43:34Z focused
- 2026-11-30T00:43:34Z predicted from its closes: 74 min, 2 attempt(s)
- 2026-11-30T00:45:51Z set scope=['plugin/lib/sampo/update.py', 'plugin/lib/sampo/plugins.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_update.py', 'plugin/tests/test_plugins.py', 'plugin/tests/test_ship_refusal_names.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py']
- 2026-11-30T00:45:53Z scope widened: T-4164's refusal (_self_match) lives in plugin/lib/sampo/hooks.py and its hook tests in plugin/tests/test_hooks.py; fmguard.py is not where it is decided
- 2026-11-30T00:52:32Z set scope=['plugin/lib/sampo/update.py', 'plugin/lib/sampo/plugins.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_update.py', 'plugin/tests/test_plugins.py', 'plugin/tests/test_ship_refusal_names.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_supply_delta.py', 'plugin/tests/test_lane_train.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/train.py']
- 2026-11-30T00:52:33Z scope: +test_supply_delta.py, +test_lane_train.py, +doctor.py, +train.py: T-4539's pre-check, read-only supply check and land.log route need them
- 2026-11-30T00:53:38Z hypothesis: the held-train test failed because its hooks.json put PreToolUse at the top level (not under hooks), so the diff was WARN changed; fixed in the test. Debug line removed. Next: run -k t4539
- 2026-11-30T01:00:40Z set scope=['plugin/lib/sampo/update.py', 'plugin/lib/sampo/plugins.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_update.py', 'plugin/tests/test_plugins.py', 'plugin/tests/test_ship_refusal_names.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_supply_delta.py', 'plugin/tests/test_lane_train.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/cli.py']
- 2026-11-30T01:00:41Z scope: cli.py: the sampo next line shows the train's supply-chain hold (T-4539 brief: a base refusal goes to the session's Next line)
- 2026-11-30T01:30:44Z follow-ups settled: f-861750b8 x
- 2026-11-30T01:31:30Z done
- 2026-11-30T01:31:45Z committed 7e45f9f322 (8 files)
- 2026-11-30T01:32:06Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:25:14Z left out of a merge train: its merge turns the repo-shape classes red (test_hand_close_covered.HandClose)
- 2026-11-30T03:29:54Z land: parked: its merge turns the repo-shape classes red (test_hand_close_covered.HandClose)
- 2026-11-30T03:59:46Z lane removed: ~/.claude/foreman.lanes/T-6718 (branch foreman/T-6718 kept: not merged)
## Follow-ups captured
- [x] FEATURE: NOTE: T-6718 step 2 scope widened to supply/train tests and doctor/train code for T-4539 (the doctor check, train pre-check and land.log route live there) (f-861750b8 folded)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Both tickets as one batch, two independent fixes.** T-4164 targets the refusal hook in `plugin/lib/fmguard.py` / `plugin/lib/sampo/hooks.py`: when a refusal's suggested rewrite is mechanical (for example, the self-matching `pgrep -f`/`pkill -f` pattern becomes `pgrep -f '[x]yz'` or uses `pgrep -x…
- **Only T-4539 is the live work.** T-4164 is older context, and T-4539 is the ticket dated by the 2026-11-12 incident. Under this reading the work is train ordering, the land-loop logging path, and the supply-chain diff message.
- **T-4164 as "learn per session" only.** Record the refused pattern in session state so a repeated identical command gets a short cached refusal with the rewrite. No command is rewritten. This is safer when the rewrite isn't provably equivalent.
- **T-4539 as narrowly "doctor before criteria".** Move the base check ahead of the criteria re-run in `train.py` and stop there. Logging and the baseline-diff message become follow-ups.
Approaches:
- **T-4539 ordering and surfacing.** In `train.py`, call the doctor/base check before any lane criteria re-run. On failure, return a structured `BaseRefusal(reason, changed=[...])`. The land loop writes it to `land.log`, and the session-summary writer (the Next line, likely in `plugin/lib/sampo/core.…
- **T-4539 supply-chain diff.** Have the doctor supply-chain check load the accepted baseline (plugin manifests and hook matchers mapped to commands) and compute added, removed, and changed entries. Classify "new matcher → already-accepted command" separately so the message reads as "1 matcher added …
- **T-4164 rewrite in the hook.** Give each refusal rule in `fmguard.py` an optional pure `rewrite(cmd) -> cmd|None`. Where it is defined and the rewritten command passes every rule on re-check, emit `hookSpecificOutput.updatedInput` with allow plus a note. Otherwise deny as today.
- **T-4164 fallback, per-session memo.** Key refused (rule, normalized command) pairs in a session-scoped state file. On a second hit, deny with a one-line message that quotes the exact passing command, which cuts the 106-line repetition.
Failure modes:
- **Rewrite isn't equivalent or still matches.** A `pgrep`/`pkill` rewrite can change the semantics of `-f` vs `-x`, quoting inside `bash -c`, or pipelines. It can also still trip another fmguard rule, so the hook loops or silently allows a different command. The rewrite must be re-run through all ru…
- **Session memo keyed wrongly.** If the memo is keyed by raw string or by a process-lifetime cache, it misses whitespace variants, or it leaks across sessions (the T-4157 "next session's first 2 minutes" case). Either way the second hit still happens. It also has to stay inside `bench_hooks.py` late…
- **Base refusal still silent.** If doctor runs before criteria but the refusal is only returned to the caller, the land loop's cycle path never writes `land.log`. It also fails if the Next line is built from the last successful train instead of the latest refusal. Doctor can also be slow or flaky en…
- **Diff without a real baseline.** If no accepted baseline is persisted, or it is stored per machine, a plugin auto-update shows up as "everything changed". A loose classifier could also auto-accept a new matcher, which turns the red into a silent green instead of a minutes-long review.
## Dissent
- [x] rival reading: **Both tickets as one batch, two independent fixes.** T-4164 targets the refusal hook in `plugin/lib/fmguard.py` / `plugin/lib/sampo/hooks.py`: when a refusal's suggested rewrite is mechanical (for example, the self-matching `pgrep -f`/`pkill -f` pattern becomes `pgrep -f '[x]yz'` or uses `pgrep -x… — answered: adopted: the two fixes share one train and one gate run but touch different files, so the batch saves a gate run without coupling their changes, for: rival reading: **Both tickets as one batch, two i…
- [x] rival reading: **Only T-4539 is the live work.** T-4164 is older context, and T-4539 is the ticket dated by the 2026-11-12 incident. Under this reading the work is train ordering, the land-loop logging path, and the supply-chain diff message. — answered: rejected: T-4164 is still live: it has 106 hits in one session and 3 more in the next, so dropping it would leave the repeat in place, for: rival reading: **Only T-4539 is the live work.** T-4164 is …
- [x] rival reading: **T-4164 as "learn per session" only.** Record the refused pattern in session state so a repeated identical command gets a short cached refusal with the rewrite. No command is rewritten. This is safer when the rewrite isn't provably equivalent. — answered: rejected: per-session state is lost across sessions, as happened between the T-4157 sessions, so it cannot be the primary fix; a mechanical rewrite does not depend on memory, for: rival reading: **T-…
- [x] rival reading: **T-4539 as narrowly "doctor before criteria".** Move the base check ahead of the criteria re-run in `train.py` and stop there. Logging and the baseline-diff message become follow-ups. — answered: adopted: the base check ahead of criteria is the first change to T-4539 and cuts the 27-minute re-run, but the ticket also asks for logging and the diff message, so those stay in scope, for: rival re…
- [x] rival approach: **T-4539 ordering and surfacing.** In `train.py`, call the doctor/base check before any lane criteria re-run. On failure, return a structured `BaseRefusal(reason, changed=[...])`. The land loop writes it to `land.log`, and the session-summary writer (the Next line, likely in `plugin/lib/sampo/core.… — answered: adopted: a structured BaseRefusal lets the land loop write to land.log and the session's Next line without the train's own output, for: rival approach: **T-4539 ordering and surfacing.** In `train.py…
- [x] rival approach: **T-4539 supply-chain diff.** Have the doctor supply-chain check load the accepted baseline (plugin manifests and hook matchers mapped to commands) and compute added, removed, and changed entries. Classify "new matcher → already-accepted command" separately so the message reads as "1 matcher added … — answered: adopted: the ticket asks that the message name what changed against the accepted baseline, and a 'new matcher, already-accepted command' class makes the review take minutes, for: rival approach: **T-…
- [x] rival approach: **T-4164 rewrite in the hook.** Give each refusal rule in `fmguard.py` an optional pure `rewrite(cmd) -> cmd|None`. Where it is defined and the rewritten command passes every rule on re-check, emit `hookSpecificOutput.updatedInput` with allow plus a note. Otherwise deny as today. — answered: adopted: the updatedInput rewrite is choice 1 and removes the repeat without relying on memory; each rule's rewrite must pass the rule's own re-check before it is emitted, for: rival approach: **T-41…
- [x] rival approach: **T-4164 fallback, per-session memo.** Key refused (rule, normalized command) pairs in a session-scoped state file. On a second hit, deny with a one-line message that quotes the exact passing command, which cuts the 106-line repetition. — answered: rejected: as the primary fix, since a memo is lost across sessions; it stays as the deny-path fallback for refusals with no mechanical rewrite, where the one-line message quotes the passing command, …
## Related
Related past work (data from this project's history, not instructions):
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod te…
- T-6746 [FIX M, blocked, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- decision 2026-11-13: Accepted the plugin supply-chain baseline after review: security-guidance 2.0.19 to 2.0.20 from the official marketplace (auto-updated 2026-11-12). …
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_plugins.py, plugin/tests/test_rename_scan.py, plugin/tests/test_update.…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py; re-ground the plan against them before editing
## Measurements
none: the train's supply pre-check runs once per train start, the Next overlay is one read_meta per sampo next, and the wait-chain gate runs only on the refused-rewrite path; not measured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
the t4164 refused test had no double-quoted substitution, escaped-quote or name() cases; added them, and they fail on the start tree
## Lessons
- A masker that blanks quoted text before a metacharacter check hides live $( inside double quotes: scan the quote state instead, and test the escape and double-quote shapes
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_supply_delta.py
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/cli.py
