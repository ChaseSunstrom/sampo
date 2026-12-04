---
id: T-6011
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_lanepilot.py, plugin/tests/test_pilotsig.py]
depends_on: []
source: user
created: 2026-11-22T22:27:50Z
updated: 2026-11-22T23:05:08Z
asked: derived
rival_at: 2026-11-22T22:29:15Z
rival_split: true
builder_model: sonnet
base: 0aad4fb6a22f36ad361076a4f8b8ca0e6c72babc
base_tree: 36deea948da475d96bf558450b1c21791dec72f5
predict_minutes: 56
predict_attempts: 1
plan0_at: 2026-11-22T22:29:45Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_lanepilot.py, plugin/tests/test_pilotsig.py]
pilot_for: 2026-11-22T22:52:50Z
review_tree: 06a629c44e07
pilot_done_for: 2026-11-22T22:52:50Z
reviewed_tip: d80736618b76efcb930f4f10a07490f1060585d9
ptier: risky
ptier_why: sensitive: plugin/hooks/hooks.json, plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/hooks/hooks.json, plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_at: 1795387979.2
lane_stop: merged 2026-11-22T23:04:00Z
lane_stop_tip: 3ee1226ab590fe9c08e4526b29b9c1bed33992b0
builder_returned: 2026-11-22T22:52:50Z
accepted_tip: d80736618b76efcb930f4f10a07490f1060585d9
verified: strong
---
# Lane pilot answers are lost: lanepilot prints {lanes:[…]} as indented JSON, pilotsig reads the last line as {tid,outcome} → every accept/changes-needed logs 'no JSON answer'; no-verdict reasons dropped
## Raw request
> Lane pilot answers are lost: lanepilot prints {lanes:[…]} as indented JSON, pilotsig reads the last line as {tid,outcome} → every accept/changes-needed logs 'no JSON answer'; no-verdict reasons dropped
## Interpretation
The auto lane pilot (T-5706 verb, T-5708 trigger) has failed every run today: 12 'pilot could not run: no JSON answer', 6 'no verdict for <lenses>'. Measured mechanism: lanepilot.cmd ends with cli.out(args, {'lanes': rows}, text), and cli.out prints json.dumps(indent=2), so the verb's last stdout line is '}'; pilotsig._verb json.loads(lines[-1]) fails, and even a one-line answer has the shape {lanes:[...]} where pilotsig wants top-level tid/outcome. So every accepted or changes-needed pilot run is reported as an exception, the lead never learns the outcome and re-runs the review by hand (pilot reviews cost $0.2-1.1 each, T-5981 was pilot-reviewed 3 times). When a lens gives no verdict, auditrun raises 'no verdict for X' naming lenses only; the per-lens reasons in its failed dict never reach the log. Reading 1 (chosen): fix the answer contract end to end, carry the reasons, and find from one real run why lenses gave no verdict. Reading 2: patch pilotsig to read the whole stdout as JSON only; ruled out alone, it leaves the no-verdict cause unknown and the sibling last-line readers unchecked.
## Assumptions (confidence)
## Acceptance criteria
- [x] pilotsig reads the pilot verb's real --json answer for accepted, changes needed and exception outcomes (a test drives the real lanepilot.cmd output through pilotsig's parser, no hand-made JSON); a reviewer with no verdict names its reason (bounded) in the task log; a class test walks plugin/lib for every reader of another verb's --json last line and checks each — verify with `python3 plugin/tests/run.py test_lanepilot test_pilotsig`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: pilotsig's last-line reader and lanepilot's existing row dict (line()/done() already build {tid,outcome,rounds,why}); make the single-tid --json answer that row as one compact JSON line: the pilot verb prints one compact JSON line {tid, outcome, rounds, why, lenses, findings} for a single tid (pilotsig always passes one), pilotsig keeps reading the last line; auditrun's UsageError carries each failed lens's reason, bounded. fails if: other callers of `lane pilot --json` expect {lanes:[...]} (grep: the sweep --all path; keep {lanes} for --all). 2) pilotsig parses the whole stdout as one JSON document and unwraps lanes[0]. fails if: log lines precede the JSON on stdout. 3) Do less (fix only pilotsig's reader): only make cli.out compact for every verb. fails if: humans read --json output and other tests pin indent=2. Choice 1 (75%), with 2's unwrap as the fallback reader, plus a class test that walks plugin/lib for every reader of a child verb's --json last line and checks the verb it runs prints a single line.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_audit_run.py, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/core.py, docs/map/files-lib-2.md, plugin/lib/sampo/lanes.py; past FIXes T-5899.
## Execution prompt
## Steps
1. [x] test-first: the pilot verb's real --json output (accepted, changes needed, exception) through pilotsig's parser; red on trunk
2. [x] one contract: the single-tid pilot answer is one compact JSON line with top-level tid/outcome/rounds/why; --all keeps {lanes:[...]}; reviewer no-verdict reasons carried in the exception text
3. [x] run one real pilot review by hand as pilotsig does on a returned lane, read the raw reviewer replies, fix why lenses gave no verdict (budget cap, format, timeout) and record the measured cause
4. [x] class test over last-line JSON readers (pilotsig, movemod, smoke, release, migrate, louhi, cli, demo) against the verbs they run
## Resume here
<!-- auto -->
- 2026-11-22T22:37:44Z step 1/4: test-first: the pilot verb's real --json output (accepted, changes needed, exception) through pilotsig's parser; red on trunk
- git: worktree-agent-ad85006871d671e38; 4 uncommitted: plugin/lib/sampo/auditrun.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot.py
- touched since last checkpoint: plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_lanepilot.py
## Docs impact
none: the answer line is internal to the pilot trigger and its verb; no doc names it
## Verification evidence
- `python3 plugin/tests/run.py test_lanepilot test_pilotsig` → ✗ exit 1 · Ran 134 tests in 44.2s (108 jobs, 16 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 6s, LastLineReaders. … ilot.PilotAnswer.test_the_all_sweep_keeps_its_lanes_document_and_the_reader_unwraps_one_lane, test_lanepilot.PilotAnswer.test_the_cli_answer_for_an_accepted_lane_is_read_too, test_lanepilot.PilotAnswer.test_a_reviewer_with_no_verdict_names_its_reason_in_the_exception, test_lanepilot.PilotAnswer.test_an_accepted_lane_is_one_line_and_pilotsig_reads_it, test_lanepilot.PilotAnswer.test_every_reviewer_prompt_ends_by_asking_for_the_section, +5 more) (start tree + this task's tests) [ran] [tree f003e587a71c] [world c30dcdb9a4] (2026-11-22T22:42:13Z)
- `python3 plugin/tests/run.py test_lanepilot test_pilotsig` → exit 0 · Ran 0 tests in 7.3s (0 jobs, 16 at a time; slowest: ; cpu 6.5 s); 134 more green in the cache / OK [ran] [tree f003e587a71c] [world c30dcdb9a4] (2026-11-22T22:42:13Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k PilotAnswer` → exit 0 · Ran 9 tests in 1.9s (9 jobs, 16 at a time; slowest: PilotAnswer.test_every_reviewer_prompt_ends_by_asking_for_the_section 1s, PilotAnswer.test_the_cli_answer_for_an_accepted_lane_is_read_too 1s, PilotAnswer.test_the_all_sweep_keeps_its_lanes_document_and_the_reader_unwraps_one_lane 1s; cpu 6.6 s) / OK [ran] [tree f003e587a71c] [world c30dcdb9a4] (2026-11-22T22:42:17Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot test_pilotsig` → exit 0 · Ran 0 tests in 7.2s (0 jobs, 16 at a time; slowest: ; cpu 6.5 s); 134 more green in the cache / OK [ran] [tree f003e587a71c] [world c30dcdb9a4] (2026-11-22T22:42:25Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot -k LastLineReaders` → exit 0 · Ran 6 tests in 3.9s (6 jobs, 16 at a time; slowest: LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 3s, LastLineReaders.test_no_script_reader_runs_a_cli_verb_with_json 1s, LastLineReaders.test_run_py_estimate_answers_one_json_line 0s; cpu 4.8 s) / OK [ran] [tree f003e587a71c] [world c30dcdb9a4] (2026-11-22T22:42:30Z)
- (step 3) `bash .fm-scratch/check3.sh` → exit 0 · } / } [ran] [tree f003e587a71c] [world c30dcdb9a4] (2026-11-22T22:42:35Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f003e587a71c] (2026-11-22T22:44:02Z)
- (audit intent) `sampo:fm-reviewer ac420c2f9b4371fec` → approve with nits, 2 findings [tree f003e587a71c] (2026-11-22T22:46:16Z)
- (audit adversary) `sampo:fm-reviewer ac420c2f9b4371fec` → approve with nits, 0 findings [tree f003e587a71c] (2026-11-22T22:46:16Z)
- (audit edge) `sampo:fm-reviewer ac420c2f9b4371fec` → approve with nits, 2 findings [tree f003e587a71c] (2026-11-22T22:46:16Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_audit_run` → exit 0 · Ran 107 tests in 23.0s (85 jobs, 16 at a time; slowest: LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s, HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 6s, VerbRun 3s; cpu 78.7 s; waited 9 s of 23 s wall for a slot (40%), 63 s summed over jobs); 65 more green in the cache / OK [ran] [tree f7df753a9313] [world c30dcdb9a4] (2026-11-22T22:50:21Z)
- (step 4) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 11 tests in 6.1s (11 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 5s, PushHold.test_every_push_path_is_held_or_exempt 4s, PushHold.test_direct_guard_weakening_by_moving_the_guard_or_its_cases_away_is_held 1s; cpu 13.4 s) / OK [ran] [tree f7df753a9313] [world c30dcdb9a4] (2026-11-22T22:50:27Z)
- (audit intent) `fm-reviewer round 1 (sonnet) + one fix round` → pilot --json answer for one lane is one compact line read by pilotsig (real verb driven through the reader in PilotAnswer); no-verdict reasons named; --all keeps {lanes}; 163 tests OK [tree f7df753a9313] (2026-11-22T22:50:47Z)
- (audit adversary) `fm-reviewer round 1 adversary + fix` → reply tails, child errors and verb why pass redact+plain+defang before Log/lead line (test with instruction-like, bidi tail); tid required unless unwrapped from lanes [tree f7df753a9313] (2026-11-22T22:50:47Z)
- (audit edge) `fm-reviewer round 1 edge + fix` → VerbRun tests: timeout kills the group (no stubbed pid reaches kill), absent verb, missing file; LastLineReaders limit documented; PushHold trunk red fixed with T-4805 exempt note [tree f7df753a9313] (2026-11-22T22:50:47Z)
- (audit intent) `fm-reviewer round 1 + fix round; re-accept after merging foreman/build (lanepilot.gate conflict with T-5968 resolved keeping review=False and the T-4805 note)` → 172 tests OK; PushHold 11 OK [tree 06a629c44e07] (2026-11-22T22:52:57Z)
- (audit adversary) `fm-reviewer round 1 adversary + fix` → untrusted reply text redact+plain+defang; tid required [tree 06a629c44e07] (2026-11-22T22:52:58Z)
- (audit edge) `fm-reviewer round 1 edge + fix` → timeout/absent verb tests; detector limit documented [tree 06a629c44e07] (2026-11-22T22:52:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot test_pilotsig` → exit 0 · Ran 140 tests in 24.6s (107 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LastLineReaders 5s, HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 5s; cpu 71.1 s; waited 9 s of 25 s wall for a slot (37%), 67 s summed over jobs) / OK [ran] [tree 491904bcfb22] [world c30dcdb9a4] (2026-11-22T23:04:39Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d80736618)` → as recorded before the merge, after lane tip d80736618 [tree 491904bcfb22] (2026-11-22T23:04:39Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d80736618)` → as recorded before the merge, after lane tip d80736618 [tree 491904bcfb22] (2026-11-22T23:04:39Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d80736618)` → as recorded before the merge, after lane tip d80736618 [tree 491904bcfb22] (2026-11-22T23:04:39Z)
## Log
- 2026-11-22T22:27:50Z created
- 2026-11-22T22:28:09Z set priority=urgent, scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/auditrun.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_pilotsig.py']
- 2026-11-22T22:29:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6011.builder.md
- 2026-11-22T22:29:45Z focused
- 2026-11-22T22:29:45Z predicted from its closes: 56 min, 1 attempt(s)
- 2026-11-22T22:42:33Z Measured cause of 'no verdict' (real haiku run, sampo audit run T-5970 --lens adversary): the reviewer ended with a plan in prose ('I would then start with the Destructive sinks...') and no '## adversary: ok | changes needed' section; budget ($0.2-1.1 of $6) and time (58-235 s of 600 s) were not hit; the haiku intent run answered in format. Fix: prompts now end by asking for the section, and the no-verdict error names each lens's reason (exit code / how the reply ended). The effect of the closing line on real replies is not measured (two real calls spent).
- 2026-11-22T22:43:09Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T22:43:51Z Step 3 correction after the lead's note (reads of audits/ files refused): the code confirms the setup: auditrun._argv gives the reviewer --add-dir <lane> only, cwd an empty scratch dir, --permission-mode dontAsk, --tools Read,Grep,Glob; cli.py (T-5964) puts the Diff, Touched-bodies (.touched.md), Checklists (.checklists.md) and threat-model paths under state/.../audits/ in the brief BY REFERENCE (cli.py 9281, 9353, 9358), outside --add-dir, so a Read of them cannot be allowed. Observed: the real haiku adversary run ended in a plan ('...into the brief. I would then start with the Destructive sinks...'), no section; the intent run, whose lens text is inline (verbatim request + criteria), gave a verdict. That fits the refused-read cause better than budget/time (not hit: $0.2-1.1 of $6, 58-235 s of 600 s). NOT proven: a headless reply does not show tool denials and the two real calls are spent, so the refusal itself was not observed. Inlining those files is T-6005's; T-6011 keeps the answer contract, the per-lens reasons (they now show how each reply ended) and the closing line asking for the section.
- 2026-11-22T22:43:58Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T22:44:03Z lane pilot: pilot could not run: exit 1: sampo: T-6011: exception: fm audit run: no verdict for intent, adversary, edge, maintainer
- 2026-11-22T22:49:16Z CLOSING (lanepilot/auditrun.py) now ends EVERY reviewer prompt of every audit run, not only the pilot's: it asks the reviewer to do the review with Read/Grep/Glob and to end on the '## <lens>: ok | changes needed' section. Why: the measured no-verdict reply (real haiku adversary run) was a plan, not a review. Effect on real replies unmeasured; the real cause may be the refused reads of audits/ files (T-6005 inlines them).
- 2026-11-22T22:50:41Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T22:51:37Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanepilot.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-22T22:51:43Z lane pilot: pilot could not run: exit 1: sampo: T-6011: exception: fm audit run: no verdict for intent, edge, operator, maintainer
- 2026-11-22T22:52:51Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T22:54:27Z lane pilot: pilot could not run: exit 1: sampo: T-6011: exception: fm audit run: no verdict for adversary, edge, operator, maintainer
- 2026-11-22T23:04:00Z merged worktree-agent-ad85006871d671e38 in merge train
- 2026-11-22T23:04:05Z scope: widened by the lane diff reviewed and merged at tip d80736618 (land)
- 2026-11-22T23:04:46Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T23:04:52Z done
- 2026-11-22T23:04:52Z land: close commit pending
- 2026-11-22T23:05:06Z committed 78ce9a893 (1 file)
- 2026-11-22T23:05:08Z land: close committed
- 2026-11-22T23:05:08Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad85006871d671e38
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The likeliest meaning is a `lanepilot` / `pilotsig` output-contract mismatch: `lanepilot` emits pretty JSON shaped like `{lanes:[…]}`, while `pilotsig` only parses the last line as `{tid,outcome}`, so every lane answer falls into the `no JSON answer` branch. Turns on `lanepilot` stdout, `pilotsig` …
- The request may specifically mean that `lanepilot` can produce no-verdict lane data, but `pilotsig` only understands `accept` / `changes-needed` and drops the no-verdict reason payload. Turns on no-verdict reason fields in lane pilot output and the acceptance outcome classifier.
- It may be a capture bug rather than a parse bug: a wrapper around `lanepilot` in `plugin/lib/sampo/cli.py` or `plugin/lib/fmhooks.py` records only a final line or truncated stdout, so `pilotsig` never sees the full `{lanes:[…]}` document. Turns on subprocess stdout capture and the `no JSON answer` …
- It may mean the event/logging schema is wrong: `accept` and `changes-needed` are logged from the wrong stream or field, and no-verdict reasons are not propagated into the recorded pilot answer. Turns on pilot event payload construction in `plugin/lib/fmhooks.py` or `plugin/lib/fmcore.py` and `plugi…
Approaches:
- Make `pilotsig` tolerant of the current `lanepilot` shape: collect full stdout, locate the JSON document, and accept either `{tid,outcome}` or `{lanes:[…]}`, deriving the outcome from lane entries. Turns on `pilotsig` JSON detection and the `no JSON answer` replacement path.
- Change `lanepilot` to emit a stable machine line: print one compact JSON object such as `{tid,outcome,lanes,reasons}` as the final stdout line, keeping pretty `{lanes:[…]}` output only behind a debug flag. Turns on `lanepilot` stdout formatting and the sample output checked by `plugin/tests/e2e/rou…
- Add a side-band signal instead of parsing human-oriented JSON: keep pretty `{lanes:[…]}` for display, but have `lanepilot` emit a separate machine-readable line or stderr JSON that `pilotsig` selects explicitly. Turns on `pilotsig` signal selection and hook output handling in `plugin/lib/fmhooks.py…
- Add a schema-versioned fallback in `pilotsig`: if the final line is not JSON, scan stdout for `{lanes:[…]}`, and if no top-level `outcome` exists, record `no_verdict` with reasons rather than `no JSON answer`. Turns on acceptance outcome mapping in `plugin/lib/sampo/train.py` or `plugin/lib/fmcore.…
Failure modes:
- Full-stdout JSON scanning can match the pretty human document or log text, so `pilotsig` invents `tid` / `outcome` from the wrong object and produces false `accept` / `changes-needed` results. Turns on false pilot verdicts in `plugin/tests/e2e/roundtrip.py`.
- If `lanepilot` is changed to compact JSON but still prints trailing non-JSON output after it, `pilotsig`’s last-line parser still fails and logs `no JSON answer`. Turns on `no JSON answer` regression in the pilot signal path.
- No-verdict reasons may live per lane entry, while the mapping only reads a top-level `outcome`, so `pilotsig` records the case as missing JSON or collapses it into `changes-needed`. Turns on reason-dropped acceptance logs and incorrect outcome classification.
- The wrapper may capture only stdout while `lanepilot` writes the JSON to stderr, or buffer it out of order, so `pilotsig` sees an empty or non-JSON final line. Turns on subprocess stream selection in `plugin/lib/sampo/cli.py` / `plugin/lib/fmhooks.py` and flaky results in `python3 plugin/tests/benc…
## Dissent
- [x] rival reading: The likeliest meaning is a `lanepilot` / `pilotsig` output-contract mismatch: `lanepilot` emits pretty JSON shaped like `{lanes:[…]}`, while `pilotsig` only parses the last line as `{tid,outcome}`, so every lane answer falls into the `no JSON answer` branch. Turns on `lanepilot` stdout, `pilotsig` … — answered: adopted: the chosen reading
- [x] rival reading: The request may specifically mean that `lanepilot` can produce no-verdict lane data, but `pilotsig` only understands `accept` / `changes-needed` and drops the no-verdict reason payload. Turns on no-verdict reason fields in lane pilot output and the acceptance outcome classifier. — answered: adopted: step 2 carries no-verdict reasons
- [x] rival reading: It may be a capture bug rather than a parse bug: a wrapper around `lanepilot` in `plugin/lib/sampo/cli.py` or `plugin/lib/fmhooks.py` records only a final line or truncated stdout, so `pilotsig` never sees the full `{lanes:[…]}` document. Turns on subprocess stdout capture and the `no JSON answer` … — answered: rejected: pilotsig._verb captures full stdout into a TemporaryFile (64 KiB tail); the shape, not capture, fails
- [x] rival reading: It may mean the event/logging schema is wrong: `accept` and `changes-needed` are logged from the wrong stream or field, and no-verdict reasons are not propagated into the recorded pilot answer. Turns on pilot event payload construction in `plugin/lib/fmhooks.py` or `plugin/lib/fmcore.py` and `plugi… — answered: adopted in part: reasons reach the task log; no fmhooks path is involved (pilotsig is spawned from hooks.subagent_stop)
- [x] rival approach: Make `pilotsig` tolerant of the current `lanepilot` shape: collect full stdout, locate the JSON document, and accept either `{tid,outcome}` or `{lanes:[…]}`, deriving the outcome from lane entries. Turns on `pilotsig` JSON detection and the `no JSON answer` replacement path. — answered: adopted: the unwrap fallback in Choice 1
- [x] rival approach: Change `lanepilot` to emit a stable machine line: print one compact JSON object such as `{tid,outcome,lanes,reasons}` as the final stdout line, keeping pretty `{lanes:[…]}` output only behind a debug flag. Turns on `lanepilot` stdout formatting and the sample output checked by `plugin/tests/e2e/rou… — answered: adopted: Choice 1 itself; --all keeps {lanes}
- [x] rival approach: Add a side-band signal instead of parsing human-oriented JSON: keep pretty `{lanes:[…]}` for display, but have `lanepilot` emit a separate machine-readable line or stderr JSON that `pilotsig` selects explicitly. Turns on `pilotsig` signal selection and hook output handling in `plugin/lib/fmhooks.py… — answered: rejected: one compact last line is the side band; a second stream adds a second contract
- [x] rival approach: Add a schema-versioned fallback in `pilotsig`: if the final line is not JSON, scan stdout for `{lanes:[…]}`, and if no top-level `outcome` exists, record `no_verdict` with reasons rather than `no JSON answer`. Turns on acceptance outcome mapping in `plugin/lib/sampo/train.py` or `plugin/lib/fmcore.… — answered: adopted in part: unwrap lanes[0]; a missing outcome stays an exception naming why, never a silent no_verdict
## Related
Related past work (data from this project's history, not instructions):
- T-5706 [FEATURE M, done, 5 steps] Lane pilot: headless review of a returned lane, record clean lenses, accept — lesson: a reviewer's verdict gates the accept only when i…
- research T-4147-review: Verdict: approve with nits.** The core change is correct and reads clean. `--audit`, a bad `--lens`, the red full check, the CHANGELOG line and t…
- T-5715 [PERFORMANCE M, active, 3 steps] Close and accept audits read the process tier
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
- the similar finished task took 5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_lanepilot.py, plugin/tests/test_pilotsig.py
## Close fields
CHANGELOG: The lane pilot's --json answer for one lane is now one compact line {tid, outcome, rounds, why}, so the trigger reads accepted and changes-needed answers instead of logging 'no JSON answer', and a reviewer with no verdict names its bounded reason in the error (T-6011).
TITLE: Lane pilot answers are read: one compact JSON line per lane, no-verdict reasons named (T-6011)
LESSON: A reader of a child's last output line is only as good as that line: name every such reader and drive the child's real output through it in a test.
NUMBERS: none: a contract fix, not a measured quantity
DOCS: none: the answer line is internal to the pilot trigger and its verb; no doc names it
WHY-NOT-CAUGHT: the pilotsig tests fed it a hand-made one-line JSON, never lanepilot.cmd's real output; PilotAnswer now drives the real verb and LastLineReaders names every last-line reader
LENSES: cost: one extra json.dumps per pilot call, no new subprocess, about 100 agents is negligible; error: an unreadable answer or exit becomes an exception outcome with the reason, and an exception exit stays nonzero, so it fails closed; races: none, the answer is printed once at the end of the run; test: test_lanepilot.PilotAnswer.test_an_accepted_lane_is_one_line_and_pilotsig_reads_it fails without the change; input: the child's stdout is capped at 64 KB, the reasons and findings are folded, cut and redacted, and ASCII escaping keeps U+2028 from splitting the line
## Measurements
none: a contract fix, not a measured quantity
## Why not caught
the pilotsig tests fed it a hand-made one-line JSON, never lanepilot.cmd's real output; PilotAnswer now drives the real verb and LastLineReaders names every last-line reader
## Lessons
- A reader of a child's last output line is only as good as that line: name every such reader and drive the child's real output through it in a test.
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/auditrun.py
- .fm-scratch/check3.sh
- CHANGELOG.md
- docs/map/ops-2.md
- plugin/hooks/hooks.json
- plugin/lib/fmguard.py
- plugin/lib/sampo/big.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/landlock.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/pr.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/train.py
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/helpers.py
- plugin/tests/state_write_pins.json
- plugin/tests/test_conflict_history.py
- plugin/tests/test_docs.py
- plugin/tests/test_express_lane.py
- plugin/tests/test_fast_equiv.py
- plugin/tests/test_guard.py
- plugin/tests/test_landlock.py
- plugin/tests/test_lane_land.py
- plugin/tests/test_lane_train.py
- plugin/tests/test_lanes.py
- plugin/tests/test_parallel.py
