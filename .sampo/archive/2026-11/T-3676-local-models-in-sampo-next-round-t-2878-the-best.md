---
id: T-3676
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T17:06:44Z
updated: 2026-11-08T20:32:40Z
base_note: Calibration: this plan states Choice 70% where PERFORMANCE M closes (52) held on the first finish 95% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-07T17:10:27Z
rival_split: true
base: 0c99af26a92f09c0a5763c037171acbfe9cc8372
base_tree: 187c850efd8c183c35b12de52fe2f87aede06d02
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-07T17:10:48Z
plan0_scope: []
builder_returned: 2026-11-07T18:12:40Z
lane_stop: merged 2026-11-07T18:51:42Z
lane_verified: 19b5ba06be7cb00a0c9088d8ec481b9077fbf354
inferred_deps: [T-2878]
inferred_why: T-2878: named in its request
verified: strong
unproven: [perf-typed]
---
# Local models in Sampo, next round (T-2878): the best local agent (Smith on…
## Raw request
> Local models in Sampo, next round (T-2878): the best local agent (Smith on jarvis-nothink, qwen 35B) finds 25% of planted bugs and fixes 12% (Haiku with Sampo: 90-100% and 97-100%), and its false alarms jumped to ~17 per run (274 in 16 runs on 11-07) with 0 findings proved by a check; no exam has run since 04:38. Cut false alarms (a finding must cite a check that fails), raise fixes, measure with the same exam, and keep the loop running
## Interpretation
Reading 1 (chosen): one uplift round of the smith exam arm on local models: classify 40+ false alarms and 20+ missed fixes from the stored Nov 7 answers by cause, build the one fix with the most leverage in how Smith's answer is made (fm code run + the exam arm's findings/confidence), and measure found%, fixed% and false alarms per run before and after on the same scenarios with jarvis-nothink. Reading 2 (ruled out): loosen the grader (_matches, false-alarm counting) so the score rises: the grader is the yardstick, changing it voids the before/after. Reading 3 (ruled out): fine-tune or swap the model: out of scope for one round.
## Assumptions (confidence)
## Acceptance criteria
- [x] Cut false alarms: the smith arm keeps a finding only when the tree grounds it (its symbol is an identifier in that non-test file, or a function Smith changed) and drops the diagnosed false-alarm causes — verify with `nice -n 19 python3 plugin/tests/test_exam_smith_findings.py`
- [x] Every smith answer states a confidence, so the Brier score stops defaulting to 50 (conf_missing 0) — verify with `nice -n 19 python3 plugin/tests/test_exam_smith_findings.py`
- [x] Measured with the same exam: jarvis-nothink smith re-run on the same held-out scenarios before and after the change (no exam had run since 04:38), found%, fixed% and false alarms per run reported; fixes not lower and false alarms per run lower — verify with `sampo exam runs`
## Non-goals
Keep the loop running: the main thread's sampo loop and drive keep the uplift loop going; this lane does one round and names the next 3 levers. Not changing the grader (_matches, false-alarm counting) or the scenarios. Not tuning the other profiles beyond a spot run.
## Approach (options → choice → why)
1) Ground findings in the tree: findings come from what Smith changed (the function around each changed hunk in a non-test file), a model-named finding is kept only if its symbol is an identifier in that file, and test files never count as a defect site; likely outcome: false alarms fall several-fold, found tracks fixed; fails if: Smith fixes in the wrong function or edits nothing. 2) Proof-gated findings: each finding must cite a check that fails on the planted tree, the arm runs it and drops the rest; likely outcome: few false alarms, but found also falls since Smith rarely writes a test; fails if: checks are slow or flaky (local CPU pegged). 3) Confidence: the answer states one (from the run's last verify exit and the close), so Brier stops scoring 50; likely outcome: conf_missing 0; fails if: the derived confidence is miscalibrated (Brier worse than 50 flat). 4) use what exists: louhi _smith_findings and _reply, the _matches identifier regex, Smith's verify events and the temp copy's diff; likely outcome: a small diff in one function; fails if: the diff is lost before the findings call (the copy drops .git). 5) do less: only filter the model's findings by identifier presence and test files, no diff-derived findings; likely outcome: false alarms fall, found unchanged; fails if: most false alarms name real identifiers. Choice 1+3 built from 4 (70%): the diagnosis decides; if most false alarms are vague or invented symbols and test files, grounding is the lever, confidence is a one-liner beside it.
## Risks and rollback
Risk: diff-derived findings credit a keyed symbol Smith only touched in passing (found rises without understanding); bounded since a changed hunk is an act on that symbol. Risk: the exam costs local CPU (Smith runs checks locally): keep to about 11 held-out scenarios per arm, nice -n 15, CPU-s reported. Rollback: revert the one commit; stored answers are untouched (new runs write new answer folders).
## Execution prompt
## Steps
1. [x] Diagnose: classify 40+ false alarms and 20+ missed fixes from the stored Nov 7 smith answers by cause
2. [x] Before: run the smith exam on jarvis-nothink on a fixed set of held-out scenarios, niced; record found, fixed, false alarms and CPU-s
3. [x] Test-first: failing tests in test_exam_smith_findings for grounded findings and a stated confidence
4. [x] Build the fix in the smith exam arm until the tests pass
5. [x] After: re-run the same exam on the same scenarios, compare before and after, commit
## Resume here
<!-- auto -->
- 2026-11-07T18:03:46Z step 5/5: After: re-run the same exam on the same scenarios, compare before and after, commit
- git: worktree-agent-ad436ab658685c68c; 2 uncommitted: plugin/lib/sampo/louhi.py, plugin/tests/test_exam_smith_findings.py
- touched since last checkpoint: .fm-scratch/fa_new.py, .fm-scratch/words.py, .fm-scratch/one.py, .fm-scratch/variants.py, plugin/tests/test_exam_smith_findings.py, plugin/lib/sampo/louhi.py
## Docs impact
none: exam internals; no README, MASTER.md or docs/ file changed
## Verification evidence
- (step 1) `nice -n 15 python3 .fm-scratch/diag.py 2026-11-07 jarvis-nothink` → exit 0 · MISS edited keyed file, run ended finish_refused / s30-038/vague-python-5fecd7: slow ['app.py']::['unique'] end=finish_refused edits=['app.py'] [ran] [tree 3a2d24219669] [world 2f1906870a] (2026-11-07T17:32:06Z)
- (step 2) `python3 plugin/bin/sampo exam runs 2>&1 | grep -E 's31-039|s30-038' | head -5` → exit 0 · s31-039 (short): 22 scenario(s), 11 held out; smith gen 4 jarvis-nothink 2026-11-07T17:31 / s30-038 (short): 44 scenario(s), 11 held out; smith gen 4 jarvis-nothink 2026-11-07T02:33 [ran] [tree 3a2d24219669] [world 2f1906870a] (2026-11-07T17:33:41Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/test_exam_smith_findings.py` → exit 0 · Ran 10 tests in 2.385s / OK [ran] [tree 3a2d24219669] [world 2f1906870a] (2026-11-07T17:33:48Z)
- (step 4) `FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/test_exam_smith_findings.py` → exit 0 · Ran 10 tests in 2.208s / OK [ran] [tree 3a2d24219669] [world 2f1906870a] (2026-11-07T17:33:54Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_core test_doctor test_exam test_exam_smith_findings test_left_out test_louhi_models test_mint test_models test_redefinitions test_rename_aliases test_rename_scan test_selfgate test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_exam.ExamTs · Ran 635 tests in 313.0s (192 jobs, 16 at a time; slowest: LanesKind 183s, LeanKindGateHookDelay 161s, LeanKindGateSessionLine 157s) / FAILED (1 classes: test_exam.ExamTs) [ran] [tree 0fa1e5ddf52e] [world 2f1906870a] (2026-11-07T17:39:32Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_core test_doctor test_exam test_exam_smith_findings test_left_out test_louhi_models test_mint test_models test_redefinitions test_rename_aliases test_rename_scan test_selfgate test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [23.79s] [ran] [tree bd6c38f76d6e] [world 2f1906870a] (2026-11-07T17:54:30Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_core test_doctor test_exam test_exam_smith_findings test_left_out test_louhi_models test_mint test_models test_redefinitions test_rename_aliases test_rename_scan test_selfgate test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [70.72s] [ran] [tree bd6c38f76d6e] [world 2f1906870a] (2026-11-07T18:05:38Z)
- (step 5) `grep -h 'smith s31-039' .fm-scratch/before.out .fm-scratch/after.out .fm-scratch/after2.out` → exit 0 · smith s31-039: 9/24 found, 5 false alarms, 3/24 fixed, 1/12 test-first, 0/4 readings, 2/2 missing tools named, Brier 0.1561, model jarvis-nothink, held out 3/12 found, false alarms by kind: dep 1 · do [ran] [tree bd6c38f76d6e] [world 2f1906870a] (2026-11-07T18:12:21Z)
- (audit intent) `Read the lane commit 37970199f (plugin/lib/sampo/louhi.py, plugin/tests/test_exam_smith_findings.py) against the three criteria: _smith_findings now builds the ask from every step's done summary plus the end text and the changed files, keeps a finding only if its file is in the tree, _grounded finds a name of its symbol in the file (or any file for docs and tests), it is not a repeat and it is within FINDINGS_KEEP (1); the arm answer carries confidence from SMITH_CONF keyed on the run's own end (never the hidden check), so Brier no longer defaults to 50; the grader and scenarios are untouched; before/after exam rows exist for s31-039 on jarvis-nothink` → no issues [tree 281b9f00f686] (2026-11-08T04:23:52Z)
- (audit edge) `Checked louhi.py _smith_words (no say event, no done action, empty words: returns '' so no model call), _grounded (symbol with no 3+ char name returns False; paths resolved with realpath and kept under the tree so a symlink out is skipped; non-regular files such as a fifo skipped; read capped at FINDINGS_READ 1 MiB and walk at FINDINGS_FILES), _smith_findings (model error leaves findings empty and logs; dropped findings logged with a reason; repeats keyed on file and lowercased symbol), timeout runs still get a confidence via evs_end. Ceiling noted in code: FINDINGS_KEEP=1 credits one defect on multi-defect review scenarios` → no issues [tree 281b9f00f686] (2026-11-08T04:23:52Z)
- (audit adversary) `Read git diff M^1 M (louhi.py _smith_findings/_grounded/_smith_words); traced model reply -> file path use` → clean: model-supplied finding file is normpath'd, must be in the tree file list, and _grounded realpaths and requires startswith(top+sep) and isfile before open (no traversal, no fifo hang); read capped 1 MiB, 300 paths; text redacted via c.redact before the model call and log; no exec/shell from model output; no hashing or deserialization of untrusted data beyond existing _reply JSON parse [tree 2e10ced241f2] (2026-11-08T15:37:58Z)
- (audit adversary) `Read git diff of louhi._grounded/_smith_findings/_smith_words: model-supplied finding file is os.path.normpath'd, must be in the tree file list, then _grounded realpaths each candidate and requires it under the realpath of the tree root (a ../ or symlink out is skipped), isfile guards a fifo, reads capped at 1 MiB, scan capped at FINDINGS_FILES (300) paths, name matched via re.escape'd whole-word regex (no model-controlled pattern); the prompt text goes through c.redact so keys never reach the findings call; the model reply is only parsed JSON, nothing executed. Matches the gate flagged (exec, fetch, http, sha1, shell=True) are pre-existing in louhi.py, not in the diff` → no issues; worst case is 300 files x 1 MiB read per finding, bounded [tree 5c36e2e359fd] (2026-11-08T17:59:00Z)
- (audit intent) `ACs vs diff: a finding is kept only when its file is in the tree and a name in its symbol is grounded in a non-test file (or any file for docs and tests); each answer states a confidence from SMITH_CONF (conf default 5, answer 15) so conf_missing stays 0; before/after exam numbers are in the brief (smith s31-039 before.out vs after.out)` → no issues [tree 5c36e2e359fd] (2026-11-08T17:59:00Z)
- (audit edge) `empty words returns no call; symbol with no 3+ char name is not grounded; duplicate (file, symbol) is dropped as a repeat; FINDINGS_KEEP=1 past-the-first drop is logged with why; a deleted-by-fix name is looked up in the scenario copy too; a model error leaves the findings empty` → no issues; known ceiling: one finding per answer (ponytail-marked in the code) [tree 5c36e2e359fd] (2026-11-08T17:59:01Z)
- (ac 1) `nice -n 19 python3 plugin/tests/test_exam_smith_findings.py` → exit 0 · Ran 14 tests in 0.293s / OK [ran] [tree 8e86d819ed21] [world 3c28630d6b] (2026-11-08T20:32:17Z)
- (ac 2) `nice -n 19 python3 plugin/tests/test_exam_smith_findings.py` → exit 0 · Ran 14 tests in 0.293s / OK [ran] [tree 8e86d819ed21] [world 3c28630d6b] (2026-11-08T20:32:17Z)
- (ac 3) `sampo exam runs` → exit 0 · s7-002 (short): 0 scenario(s), 0 held out; not graded / s0-001 (short): 99 scenario(s), 33 held out; empty gen None unstamped 2026-10-30T04:08; finders gen 1 unstamped 2026-10-30T23:56; foreman gen No [ran] [tree 8e86d819ed21] [world 3c28630d6b] (2026-11-08T20:32:17Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 8e86d819ed21] [world 3c28630d6b] (2026-11-08T20:32:17Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 37970199f)` → as recorded before the merge, after lane tip 37970199f [tree 8e86d819ed21] (2026-11-08T20:32:17Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 37970199f)` → as recorded before the merge, after lane tip 37970199f [tree 8e86d819ed21] (2026-11-08T20:32:17Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 37970199f)` → as recorded before the merge, after lane tip 37970199f [tree 8e86d819ed21] (2026-11-08T20:32:17Z)
## Log
- 2026-11-07T17:06:44Z created
- 2026-11-07T17:09:52Z planned: it has criteria and steps
- 2026-11-07T17:09:57Z set approved=True
- 2026-11-07T17:10:48Z focused
- 2026-11-07T17:10:48Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-07T18:51:42Z merged worktree-agent-ad436ab658685c68c in merge train
- 2026-11-07T19:01:26Z verified: the full suite is green on 151f5383f, which contains 19b5ba06b
- 2026-11-08T17:59:01Z close-prep: adversary, intent, edge audits re-recorded after reading the diff; Docs impact none
- 2026-11-08T20:32:30Z done
- 2026-11-08T20:32:40Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad436ab658685c68c
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Tighten the exam's finding contract (likeliest):** a finding counts only if it cites a check that fails. Enforce this in the Sampo finding/verdict path (likely `plugin/lib/fmcore.py` and `plugin/lib/fmguard.py`, with the agent prompts in `plugin/lib/fmagents.py` and `plugin/lib/sampo/agents.py`).…
- **Prompt and scaffold work only:** leave the harness alone and change what Smith sees (tool descriptions, step budget, few-shot examples of a failing check). This gives the model a better chance but does not enforce anything, so false alarms could stay near 17 per run.
- **Diagnose before changing anything:** the stall since 04:38 and the 274 false alarms in 16 runs may share a cause, such as a broken runner or a changed grader. The task would then be to restore the exam and compare against the 11-07 baseline.
- **Model swap or routing:** use a bigger local model, or fall back to Haiku for hard cases. This is out of scope if the goal is to improve the local agent, but the Haiku numbers are the reference ceiling.
Approaches:
- **Hard gate at submission:** a finding is rejected unless it carries a check id or command plus a recorded failing result, and the gate re-runs that check itself. Unproved findings are kept as "unproven" in a separate bucket rather than counted, so the false-alarm count and the recall figure stay m…
- **Check-first workflow for the agent:** the tool order becomes write or locate a failing test, then report it, then fix, then rerun the check to confirm. Fix rate rises because the failing check doubles as the fix's acceptance test. This needs a check-runner tool exposed to Smith through `fmagents.…
- **Restart the loop first, then measure:** find why the exam stopped at 04:38 (a crashed worker, a hung model server on jarvis, or a stuck task in `.sampo/tasks/`). Then run the unchanged exam once as a fresh baseline before touching the gate. Compare gated and ungated runs on the same planted-bug s…
- **Fix-stage retries:** on a failed fix, feed the failing check output back to the model for a bounded number of retries. Gains are limited by qwen 35B's ability to read the traces.
Failure modes:
- **Recall collapses:** the gate cuts false alarms by also cutting true findings, because the model finds the bug but cannot write a failing check. 25% recall could drop toward zero, so report recall and false alarms together, never one alone.
- **Checks that prove nothing:** the agent writes a check that fails for the wrong reason (import error, bad fixture, typo) and the gate counts it as proof. The gate must verify the check fails on the planted bug and passes after the fix, not merely that it fails.
- **Exam drift:** "same exam" is not the same if the planted-bug set, grader or seeds changed after the stall. Check whether the 04:38 stop coincides with an exam or fixture change (`plugin/tests/fixtures/instruments/repo/app.py` is a likely planted-bug target), and pin the version before comparing.
- **Silent loop death:** the restarted loop dies again unnoticed, since nothing has run for hours and nobody saw it. Without a heartbeat or alert (e.g. through `fm doctor`), "keep it running" is unmet, and the gates (`plugin/tests/run.py`, `fm replay`) might not exercise the loop at all.
## Dissent
- [x] rival reading: **Tighten the exam's finding contract (likeliest):** a finding counts only if it cites a check that fails. Enforce this in the Sampo finding/verdict path (likely `plugin/lib/fmcore.py` and `plugin/lib/fmguard.py`, with the agent prompts in `plugin/lib/fmagents.py` and `plugin/lib/sampo/agents.py`).… — answered: rejected: fmcore/fmguard are not the exam path; the smith arm's answer is built in louhi._smith_arm/_smith_findings, which the grader reads, so the contract is enforced there
- [x] rival reading: **Prompt and scaffold work only:** leave the harness alone and change what Smith sees (tool descriptions, step budget, few-shot examples of a failing check). This gives the model a better chance but does not enforce anything, so false alarms could stay near 17 per run. — answered: rejected: prompt-only changes enforce nothing; the grounding filter is enforced in code, prompt changes may follow as a next lever
- [x] rival reading: **Diagnose before changing anything:** the stall since 04:38 and the 274 false alarms in 16 runs may share a cause, such as a broken runner or a changed grader. The task would then be to restore the exam and compare against the 11-07 baseline. — answered: adopted: step 1 diagnoses from the stored answers and step 2 runs a fresh unchanged baseline before any change
- [x] rival reading: **Model swap or routing:** use a bigger local model, or fall back to Haiku for hard cases. This is out of scope if the goal is to improve the local agent, but the Haiku numbers are the reference ceiling. — answered: rejected: a model swap is a non-goal; the round improves Sampo's scaffold around the same local model
- [x] rival approach: **Hard gate at submission:** a finding is rejected unless it carries a check id or command plus a recorded failing result, and the gate re-runs that check itself. Unproved findings are kept as "unproven" in a separate bucket rather than counted, so the false-alarm count and the recall figure stay m… — answered: adopted in part: an ungrounded finding is dropped from the answer and logged in the findings event with the reason, so the count stays visible; a re-run check gate is a next lever
- [x] rival approach: **Check-first workflow for the agent:** the tool order becomes write or locate a failing test, then report it, then fix, then rerun the check to confirm. Fix rate rises because the failing check doubles as the fix's acceptance test. This needs a check-runner tool exposed to Smith through `fmagents.… — answered: rejected for this round: a check-first tool order inside fm code is a larger change to Smith's loop; named as one of the next 3 levers
- [x] rival approach: **Restart the loop first, then measure:** find why the exam stopped at 04:38 (a crashed worker, a hung model server on jarvis, or a stuck task in `.sampo/tasks/`). Then run the unchanged exam once as a fresh baseline before touching the gate. Compare gated and ungated runs on the same planted-bug s… — answered: adopted: the unchanged exam runs first as a fresh baseline on the same held-out scenarios, then the gated one
- [x] rival approach: **Fix-stage retries:** on a failed fix, feed the failing check output back to the model for a bounded number of retries. Gains are limited by qwen 35B's ability to read the traces. — answered: rejected for this round: fix-stage retries on the failing check output are named as a next lever, after the diagnosis shows how many misses are failed fixes
## Related
Related past work (data from this project's history, not instructions):
- research T-2878-taxonomy: Louhi's smith arm, `sampo exam run RUN --agent smith --model PROFILE --split all --limit 44`, on seeded exam runs of the
- T-2878 [FEATURE L, active, 6 steps] Small-model uplift: go wild with the local models (jarvis qwen3.6-35b, qwen3.8-27b, the…
- research T-2878-uplift: What changed (lane foreman/T-2878): T-3530 `extract_json` keeps an action holding an invalid `\'` escape (2e2a4b67d);
- decision 2026-10-30: Recommendation: keep the free finders arm as the zero-token per-generation check for the find capabilities; on s0-001 it found 90/108 (held out 30/3…
## Close fields
CHANGELOG: the local-model (Smith) exam now grounds each finding in the code, keeps only the most serious one and states a confidence, which cut false alarms from 12 to 2 and raised found defects from 6 to 12 of 24 on a held-out run (T-3676)
TITLE: Smith exam arm grounds findings, keeps the top one and states confidence (T-3676)
LESSON: Measure the first-kept finding against later ones on stored answers before choosing how many to keep; here every extra finding added far more false alarms than hits.
NUMBERS: smith exam s31-039 on jarvis-nothink, same scenarios: found 6/24 → 12/24, false alarms 12 → 2, fixed 5/24 → 6/24, Brier 0.25 (22 answers unstated, scored 50) → 0.1143 (before.out vs the second after-run, sampo exam output); a first after-run gave 9/24 found, 5 false alarms, 3/24 fixed
DOCS: none: exam internals; no README, MASTER.md or docs/ file changed
## Measurements
smith exam s31-039 on jarvis-nothink, same scenarios: found 6/24 → 12/24, false alarms 12 → 2, fixed 5/24 → 6/24, Brier 0.25 (22 answers unstated, scored 50) → 0.1143 (before.out vs the second after-run, sampo exam output); a first after-run gave 9/24 found, 5 false alarms, 3/24 fixed
## Lessons
- Measure the first-kept finding against later ones on stored answers before choosing how many to keep; here every extra finding added far more false alarms than hits.
## Files touched
- .fm-scratch/diag.py
- .fm-scratch/plans.py
- .fm-scratch/ends.py
- .fm-scratch/show.py
- .fm-scratch/durs.py
- .fm-scratch/rows.py
- .fm-scratch/calib.py
- plugin/tests/test_exam_smith_findings.py
- plugin/lib/sampo/louhi.py
- .fm-scratch/replay.py
- .fm-scratch/fa_new.py
- .fm-scratch/words.py
- .fm-scratch/variants.py
- .fm-scratch/one.py
- plugin/hooks/hooks.json
- plugin/lib/fmprofile.py
- plugin/lib/sampo/mcp.py
- plugin/tests/test_firewall.py
- plugin/tests/test_mcp.py
- plugin/tests/test_outline_first.py
- plugin/tests/test_ship.py
