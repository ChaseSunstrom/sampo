---
id: T-6043
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T00:36:33Z
updated: 2026-11-23T02:01:23Z
asked: verbatim
builder_model: sonnet
base: 02d405f0b2a79cf5c8551d78f76793be9dd8edc7
base_tree: cbcaa1316835f20475a530400fae0e8eb6040300
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T00:45:11Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (850) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T01:36:36Z
review_tree: 1a3a7bbd237e
pilot_tip: 46514622350682046657e2cdd3d7cda924b7fb7e
pilot_done_for: 2026-11-23T01:36:36Z
pilot_done_tip: 9ba4d7efdbbe48dc0ec6f4b8a9a9061ba647e85d
pilot_outcome: exception
reviewed_tip: 9ba4d7efdbbe48dc0ec6f4b8a9a9061ba647e85d
ptier: risky
ptier_why: sensitive: plugin/tests/test_session_fixes.py
accepted_tip: 9ba4d7efdbbe48dc0ec6f4b8a9a9061ba647e85d
accepted_at: 1795397811.7
lane_stop: merged 2026-11-23T01:49:47Z
lane_stop_tip: 46514622350682046657e2cdd3d7cda924b7fb7e
builder_returned: 2026-11-23T01:36:36Z
verified: strong
unproven: [docs]
---
# Typed reviewer replies: one schema {lens, verdict, findings[{severity, file, line,…
## Raw request
> FEATURE: Typed reviewer replies: one schema {lens, verdict, findings[{severity, file, line, text}]} generates the prompt's output-format text and the parser (reuse callcards _validate); headless children return it as structured output, local models through schema-constrained decoding; the regex parser stays only as a counted fallback; recorded replies are replayed through the parser in a test
> CONTEXT: re-architecture brainstorm T-6036 (research brainstorm-2026-11-22-rearch); baseline per landed lane: lead 465k, builder 778k, reviewer 293k tokens; 1.64 review rounds; lead 4,686 turns/24 h at 180k cache read
> CONTEXT: every feature works in Claude Code and in headless/local-model runs; safety guards never weakened
> DONE-WHEN: auditrun builds its format text from the schema and parses JSON replies; a prompt/parser drift test fails if the format text and the parser disagree; recorded real replies replay green
## Interpretation
Reviewer replies are markdown parsed by regex in auditrun.parse while the requested format lives separately in cli._REVIEW_OUT and auditrun.CLOSING; the two drifted (T-6011/T-6028) and every pilot verdict was lost. Reading 1 (chosen): one schema (lens, verdict ok|changes needed, findings[{severity HIGH|MEDIUM|LOW, file, line, text}], not_checked) defines the reply; the prompt's output-format text is generated from it and the reply is parsed as JSON and validated (reuse callcards' validator); headless claude children get it as structured output if the installed CLI supports a schema flag (check claude --help), else the schema is embedded and one repair retry is allowed; local-model children use schema-constrained decoding where the server supports it (callcards._ask's schema= path); the regex parse stays as a counted fallback; recorded real replies replay through the parser in a test. Reading 2: keep markdown and add a format test; ruled out, the format and parser stay two sources.
## Assumptions (confidence)
## Acceptance criteria
- [x] auditrun builds the reviewer's output-format text from one schema and parses JSON replies validated against it (lens, verdict, findings with severity/file/line/text); prose-wrapped JSON is extracted; an invalid reply gets one repair retry, then the regex fallback with a counted fallback event; a test fails if the format text and the parser disagree — verify with `python3 plugin/tests/run.py test_audit_run -k TypedReply`
- [x] recorded real reviewer replies (fixtures, scrubbed) replay green through the parser, and lanepilot reads findings from the typed fields — verify with `python3 plugin/tests/run.py test_audit_run test_lanepilot -k Replay`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: callcards._prompt/_model_step/_validate (schema-embedded prompts and validation for local models), auditrun.run's child launch (--output-format json wraps text today), cli._REVIEW_OUT and auditrun.CLOSING (replace both with text generated from the schema), lanepilot's finding parsing (lanepilot.py ~110: read typed fields, not 'lens: SEV file:line' strings). fails if: the CLI has no schema flag and replies wrap JSON in prose: extract the first JSON object, validate, one repair retry, then the regex fallback with a counted 'fallback' event. 2) A tool call (StructuredOutput) for replies. fails if: headless children run with no custom tools and local models lack tool calling. 3) Do less: a drift test between _REVIEW_OUT and parse. fails if: the next prompt change still breaks parsing silently. Choice 1 (75%).
## Risks and rollback
Risk: a reply shape the schema rejects drops verdicts (today's failure mode); mitigated by prose-wrapped extraction, one repair retry, the counted regex fallback and T-6042's unparsed alarm. Rollback: revert the lane; the regex parser remains intact as the fallback path.
## Execution prompt
## Steps
1. [x] test-first: TypedReply (schema-generated format text, JSON parse, prose-wrapped extraction, repair retry, fallback counted, drift test) and Replay fixtures, red on trunk
2. [x] schema + generated format text replacing _REVIEW_OUT/CLOSING for reviewers; JSON parse/validate (callcards validator) with fallback; lanepilot reads typed findings; local path via schema= where supported
## Resume here
<!-- auto -->
- 2026-11-23T01:34:15Z step 1/2: test-first: TypedReply (schema-generated format text, JSON parse, prose-wrapped extraction, repair retry, fallback counted, drift test) and Replay fixtures, red on trunk
- git: worktree-agent-a870410ee74c945d9; 38 uncommitted: CHANGELOG.md, docs/map/files-lib-4.md, docs/map/ops-1.md, plugin/lib/sampo/ambient.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py
- touched since last checkpoint: CHANGELOG.md, docs/map/files-lib-4.md, docs/map/ops-1.md, plugin/lib/sampo/ambient.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/live.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/release.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/train.py
## Docs impact
docs/map/ops-5.md (the audit run line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_audit_run -k TypedReply` → ✗ exit 1 · Ran 15 tests in 7.3s (1 jobs, 16 at a time; slowest: TypedReply 6s; cpu 6.3 s) / FAILED (1 classes: test_audit_run.TypedReply) [ran] [tree 659f4ffe98cc] [world c30dcdb9a4] (2026-11-23T00:48:47Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k TypedReply 2>&1 | tail -30` → exit 0 · Ran 15 tests in 6.7s (1 jobs, 16 at a time; slowest: TypedReply 6s; cpu 5.8 s) / OK [ran] [tree 1ca5d0c64871] [world c30dcdb9a4] (2026-11-23T00:50:16Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run test_lanepilot -k Replay` → ✗ exit 1 · Ran 6 tests in 10.2s (2 jobs, 16 at a time; slowest: Replay 3s, Replay 2s; cpu 3.8 s) / FAILED (2 classes: test_audit_run.Replay, test_lanepilot.Replay) [ran] [tree 8c034b804b6d] [world c30dcdb9a4] (2026-11-23T00:53:43Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k TypedReply` → exit 0 · Ran 15 tests in 19.2s (15 jobs, 16 at a time; slowest: TypedReply.test_an_invalid_reply_gets_one_repair_retry_and_no_fallback 1s, TypedReply.test_the_prompt_carries_the_generated_format_not_the_markdown_one_and_the_child_gets_the_schema 1s, TypedReply.test_a_reply_neither_parser_reads_is_no_verdict 1s; cpu 9.9 s; waited 17 s of 19 s wall for a slot (87%), 74 s summed over jobs) / OK [ran] [tree 20fb06b16916] [world c30dcdb9a4] (2026-11-23T01:01:48Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run test_lanepilot -k Replay` → exit 0 · Ran 6 tests in 9.9s (2 jobs, 16 at a time; slowest: Replay 3s, Replay 2s; cpu 4.2 s; waited 7 s of 10 s wall for a slot (68%), 8 s summed over jobs) / OK [ran] [tree 20fb06b16916] [world c30dcdb9a4] (2026-11-23T01:01:59Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run test_lanepilot test_left_out` → exit 0 · Ran 109 tests in 87.6s (83 jobs, 16 at a time; slowest: LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s, VerbRun 4s, Replay 3s; cpu 93.8 s; waited 61 s of 88 s wall for a slot (70%), 756 s summed over jobs); 62 more green in the cache / OK [ran] [tree 20fb06b16916] [world c30dcdb9a4] (2026-11-23T01:03:29Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k TypedReply 2>&1 | tail -40` → ✗ exit 1 · Ran 23 tests in 9.3s (23 jobs, 16 at a time; slowest: TypedReply.test_an_invalid_reply_gets_one_repair_retry_and_no_fallback 1s, TypedReply.test_a_reply_neither_parser_reads_is_no_verdict 1s, TypedReply.test_the_prompt_carries_the_generated_format_not_the_markdown_one_and_the_child_gets_the_schema 1s; cpu 14.5 s; waited 7 s of 9 s wall for a slot (70%), 73 s summed over jobs) / FAILED (1 classes: test_audit_run.TypedReply.test_the_repair_retry_rechecks_the_contract_and_the_budget_and_is_skipped_when_either_refuses) [ran] [tree e74055e08766] [world c30dcdb9a4] (2026-11-23T01:13:46Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k TypedReply 2>&1 | tail -30` → ✗ exit 1 · Ran 23 tests in 14.2s (23 jobs, 16 at a time; slowest: TypedReply.test_an_invalid_reply_gets_one_repair_retry_and_no_fallback 1s, TypedReply.test_two_invalid_replies_fall_back_to_the_regex_parser_and_count_it 1s, TypedReply.test_a_failed_reviewer_is_not_retried 1s; cpu 14.8 s; waited 11 s of 14 s wall for a slot (78%), 118 s summed over jobs) / FAILED (1 classes: test_audit_run.TypedReply.test_the_repair_retry_rechecks_the_contract_and_the_budget_and_is_skipped_when_either_refuses) [ran] [tree a0a759b04b09] [world c30dcdb9a4] (2026-11-23T01:14:34Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k TypedReply 2>&1 | tail -25` → ✗ exit 1 · Ran 23 tests in 7.4s (23 jobs, 16 at a time; slowest: TypedReply.test_the_repair_retry_rechecks_the_contract_and_the_budget_and_is_skipped_when_either_refuses 1s, TypedReply.test_the_schema_flag_is_dropped_for_a_claude_that_lacks_it_and_the_prompt_still_carries_the_format 1s, TypedReply.test_an_invalid_reply_gets_one_repair_retry_and_no_fallback 1s; cpu 14.7 s; waited 5 s of 7 s wall for a slot (70%), 46 s summed over jobs) / FAILED (1 classes: test_audit_run.TypedReply.test_the_repair_retry_rechecks_the_contract_and_the_budget_and_is_skipped_when_either_refuses) [ran] [tree 19a832b328d1] [world c30dcdb9a4] (2026-11-23T01:15:10Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k TypedReply 2>&1 | tail -25` → exit 0 · Ran 23 tests in 7.8s (23 jobs, 16 at a time; slowest: TypedReply.test_the_repair_retry_rechecks_the_contract_and_the_budget_and_is_skipped_when_either_refuses 1s, TypedReply.test_an_unknown_top_level_key_is_dropped_not_a_reason_to_repair 1s, TypedReply.test_the_prompt_carries_the_generated_format_not_the_markdown_one_and_the_child_gets_the_schema 1s; cpu 14.8 s; waited 6 s of 8 s wall for a slot (75%), 60 s summed over jobs) / OK [ran] [tree b1b4a53441d5] [world c30dcdb9a4] (2026-11-23T01:15:28Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k TypedReply` → exit 0 · Ran 23 tests in 19.4s (23 jobs, 16 at a time; slowest: TypedReply.test_an_unknown_top_level_key_is_dropped_not_a_reason_to_repair 1s, TypedReply.test_the_repair_retry_rechecks_the_contract_and_the_budget_and_is_skipped_when_either_refuses 1s, TypedReply.test_the_structured_output_wins_over_a_result_that_embeds_a_verdict 1s; cpu 15.0 s; waited 17 s of 19 s wall for a slot (88%), 140 s summed over jobs) / OK [ran] [tree 6ada5cafb384] [world c30dcdb9a4] (2026-11-23T01:23:12Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run test_lanepilot -k Replay` → exit 0 · Ran 6 tests in 6.2s (2 jobs, 16 at a time; slowest: Replay 3s, Replay 2s; cpu 4.4 s) / OK [ran] [tree 6ada5cafb384] [world c30dcdb9a4] (2026-11-23T01:23:19Z)
- (audit intent) `pilot 5-lens review, one fix round: structured_output preferred, lenient schema, repair gated by contract and budget` → ok [tree 1a3a7bbd237e] (2026-11-23T01:25:32Z)
- (audit edge) `extra key, missing lens, lone finding, null/string findings, refused repair; 212 tests across audit_run/lanepilot/child_launch/left_out green` → ok [tree 1a3a7bbd237e] (2026-11-23T01:25:33Z)
- (audit maintainer) `one schema drives prompt, --json-schema and parser; shared read() helper` → ok [tree 1a3a7bbd237e] (2026-11-23T01:25:33Z)
- (audit adversary) `reply text and claude --help output treated as data, unknown keys dropped, reasons defanged; a paid repair re-checks budget before running; probe failure keeps the flag (no fail-open spend)` → held [tree 1a3a7bbd237e] (2026-11-23T01:25:33Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 1a3a7bbd237e] (2026-11-23T01:27:38Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k TypedReply` → exit 0 · Ran 23 tests in 2.7s (23 jobs, 16 at a time; slowest: TypedReply.test_the_repair_retry_rechecks_the_contract_and_the_budget_and_is_skipped_when_either_refuses 1s, TypedReply.test_the_prompt_carries_the_generated_format_not_the_markdown_one_and_the_child_gets_the_schema 1s, TypedReply.test_the_schema_flag_is_dropped_for_a_claude_that_lacks_it_and_the_prompt_still_carries_the_format 1s; cpu 13.5 s) / OK [ran] [tree 841e6b3f90d0] [world c30dcdb9a4] (2026-11-23T01:35:28Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run test_lanepilot -k Replay` → ✗ exit 1 · Ran 6 tests in 2.5s (2 jobs, 16 at a time; slowest: Replay 2s, Replay 1s; cpu 3.1 s) / FAILED (1 classes: test_lanepilot.Replay) [ran] [tree 841e6b3f90d0] [world c30dcdb9a4] (2026-11-23T01:35:31Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run test_lanepilot -k Replay` → exit 0 · Ran 6 tests in 2.7s (2 jobs, 16 at a time; slowest: Replay 2s, Replay 1s; cpu 3.4 s) / OK [ran] [tree 6b4ac378d2e8] [world c30dcdb9a4] (2026-11-23T01:35:42Z)
- (audit intent) `pilot 5-lens review, one fix round, then a merge of foreman/build keeping T-6042's unparsed exception fed by the typed read` → ok [tree 6b4ac378d2e8] (2026-11-23T01:36:49Z)
- (audit edge) `TypedReply 23, Replay 6, Unparsed 6, VerdictRate 6 green after the merge` → ok [tree 6b4ac378d2e8] (2026-11-23T01:36:50Z)
- (audit maintainer) `review() returns four values, every caller unpacking updated` → ok [tree 6b4ac378d2e8] (2026-11-23T01:36:50Z)
- (audit adversary) `reply text and claude --help output are data, unknown keys dropped, reasons defanged; a paid repair re-checks budget first; the merge adds no new input path` → held [tree 6b4ac378d2e8] (2026-11-23T01:36:50Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k TypedReply` → exit 0 · Ran 23 tests in 5.7s (23 jobs, 16 at a time; slowest: TypedReply.test_a_typed_run_records_audits_and_findings_and_reports_the_typed_fields 2s, TypedReply.test_two_invalid_replies_fall_back_to_the_regex_parser_and_count_it 2s, TypedReply.test_an_invalid_reply_gets_one_repair_retry_and_no_fallback 2s; cpu 15.0 s) / OK [ran] [tree e5d9927a520c] [world c30dcdb9a4] (2026-11-23T01:50:13Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run test_lanepilot -k Replay` → exit 0 · Ran 6 tests in 4.3s (2 jobs, 16 at a time; slowest: Replay 3s, Replay 2s; cpu 4.2 s) / OK [ran] [tree e5d9927a520c] [world c30dcdb9a4] (2026-11-23T01:50:13Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9ba4d7efd)` → as recorded before the merge, after lane tip 9ba4d7efd [tree e5d9927a520c] (2026-11-23T01:50:13Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9ba4d7efd)` → as recorded before the merge, after lane tip 9ba4d7efd [tree e5d9927a520c] (2026-11-23T01:50:13Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9ba4d7efd)` → as recorded before the merge, after lane tip 9ba4d7efd [tree e5d9927a520c] (2026-11-23T01:50:13Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9ba4d7efd)` → as recorded before the merge, after lane tip 9ba4d7efd [tree e5d9927a520c] (2026-11-23T01:50:13Z)
## Log
- 2026-11-23T00:36:33Z created
- 2026-11-23T00:44:42Z set tier=M
- 2026-11-23T00:44:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6043.builder.md
- 2026-11-23T00:45:11Z focused
- 2026-11-23T00:45:11Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T01:03:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T01:25:23Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:30:43Z land: parked: conflicts with foreman/build: plugin/lib/sampo/auditrun.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_audit_run.py, plugin/tests/test_lanepilot.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-23T01:36:36Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-23T01:36:37Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-23T01:49:47Z merged worktree-agent-a870410ee74c945d9 in merge train
- 2026-11-23T01:50:22Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:50:30Z done
- 2026-11-23T01:50:30Z land: close commit pending
- 2026-11-23T02:01:22Z committed 9268f11eb (1 file)
- 2026-11-23T02:01:23Z land: close committed
- 2026-11-23T02:01:23Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a870410ee74c945d9
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6042 [FIX M, active, 2 steps] A reviewer reply with no parsed verdict is an exception ("reply unparsed", counted),…
- research brainstorm-2026-11-22-rearch: Request (verbatim): "run a brainstorm on how we can improve speed, performance, quality, less turns/reviews, more one shots, and s…
- research brainstorm-catalogue-20261122: Source: brainstorm-20261122-113651, 536 distinct ideas (rounds 1-4, deepened, cross-bred), clustered into 42 capabilities. Every …
- decision 2026-11-23: Re-architecture brainstorm slate (T-6036): build T-6042 verdict-loss alarms, T-6043 typed reviewer replies, T-6044 lens map + verdict cache, T-6045 …
## Close fields
CHANGELOG: Headless reviewers now answer in one typed JSON reply whose schema generates the prompt format, goes to claude as --json-schema and validates the reply, with one repair retry and the old regex parser kept as a counted fallback (T-6043).
TITLE: Typed reviewer replies: one schema for the prompt, the child and the parser (T-6043)
LESSON: Generate the format text and the parser from one schema, and keep a drift test plus replays of real recorded replies, so a prompt and its reader cannot disagree.
NUMBERS: none: a format change, no measured quantity
DOCS: docs/map/ops-5.md (the audit run line)
LENSES: cost: one extra claude call only per invalid reply, so about 0 to 1 per lens, bounded at one retry; error: fails closed, since an unreadable reply gives no verdict and a nonzero exit; races: none, replies are per-batch and the fallback events are logged after the batch; test: `TypedReply.test_an_invalid_reply_gets_one_repair_retry_and_no_fallback`, plus the format-drift test, fails without the change; input: the reply is untrusted, so `extract_json` is capped at 200k chars and 300 starts, the repair prompt carries it as data, and the reason is defanged and redacted.
## Measurements
none: a format change, no measured quantity
## Lessons
- Generate the format text and the parser from one schema, and keep a drift test plus replays of real recorded replies, so a prompt and its reader cannot disagree.
## Plan gaps
- failed first: step 1 test-first: TypedReply (schema-generated format text, JSON parse, prose-wrapped extraction, repair …
## Files touched
- plugin/tests/test_audit_run.py
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/lanepilot.py
- .fm-scratch/record.py
- plugin/tests/fixtures/reviewer_replies/legacy_markdown.json
- plugin/tests/fixtures/reviewer_replies/typed_changes_needed.json
- plugin/tests/fixtures/reviewer_replies/typed_in_prose.json
- plugin/tests/fixtures/reviewer_replies/typed_ok.json
- plugin/tests/fixtures/reviewer_replies/unread_wrong_field.json
- plugin/tests/fixtures/reviewer_replies/legacy_markdown.expect.json
- plugin/tests/fixtures/reviewer_replies/typed_changes_needed.expect.json
- plugin/tests/fixtures/reviewer_replies/typed_in_prose.expect.json
- plugin/tests/fixtures/reviewer_replies/typed_ok.expect.json
- plugin/tests/fixtures/reviewer_replies/unread_wrong_field.expect.json
- docs/map/ops-5.md
- plugin/lib/sampo/doctor.py
- plugin/tests/test_child_launch.py
- CHANGELOG.md
- docs/map/files-lib-4.md
- docs/map/ops-1.md
- plugin/lib/sampo/ambient.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/live.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/release.py
