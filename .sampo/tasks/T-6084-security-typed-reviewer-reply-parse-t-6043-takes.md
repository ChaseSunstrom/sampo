---
id: T-6084
type: SECURITY
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T01:50:43Z
updated: 2026-11-23T02:55:51Z
asked: derived
builder_model: sonnet
base: dd89655a24503c712b0ae76b061cfbcafa83984f
base_tree: 038fe365b20869f5bb06ad5b39fa5d285070b9dd
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-23T01:51:03Z
plan0_scope: []
pilot_for: 2026-11-23T02:17:09Z
review_tree: 8b8d5c14e8a9
pilot_done_for: 2026-11-23T02:17:09Z
pilot_done_tip: 3c0335df7255ec061a1fe3fb63a1a21f2d12bc62
pilot_outcome: accepted
reviewed_tip: 3c0335df7255ec061a1fe3fb63a1a21f2d12bc62
ptier: risky
ptier_why: SECURITY
accepted_tip: 3c0335df7255ec061a1fe3fb63a1a21f2d12bc62
accepted_at: 1795400310.2
builder_returned: 2026-11-23T02:17:09Z
lane_stop: merged 2026-11-23T02:44:33Z
verified: strong
unproven: [docs]
---
# SECURITY: typed reviewer reply parse (T-6043) takes the first JSON object with a verdict anywhere in the prose, so a diff that plants {"verdict":"ok"} the reviewer quotes can pass review; lens is optional
## Raw request
> SECURITY: typed reviewer reply parse (T-6043) takes the first JSON object with a verdict anywhere in the prose, so a diff that plants {"verdict":"ok"} the reviewer quotes can pass review; lens is optional
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a reply with more than one verdict-bearing object, or one whose lens is missing or names another lens, parses to no verdict (the unparsed exception, never ok); when the schema flag was passed only structured_output counts; a whole-reply single object (one optional code fence) still parses; a diff quoting a planted ok object cannot produce ok — verify with `python3 plugin/tests/run.py test_audit_run -k AmbiguousReply`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: AmbiguousReply cases (planted ok object quoted before the real reply, two verdict objects, missing lens, wrong lens, fenced single object, structured_output present vs absent with the flag), red on trunk
2. [x] auditrun: extract every verdict-bearing object; exactly one, lens required and matching, else no verdict; structured_output only when --json-schema was passed; sweep lanepilot and any other reader of reviewer text for the same first-match shape
## Resume here
<!-- auto -->
- 2026-11-23T01:59:57Z steps 2/2 done
- git: worktree-agent-aebbaa3bafacefd2a; 4 uncommitted: plugin/lib/sampo/auditrun.py, plugin/lib/sampo/louhi.py, plugin/tests/test_audit_run.py, plugin/tests/test_exam.py
- touched since last checkpoint: plugin/lib/sampo/budget.py, plugin/lib/sampo/ideas.py, plugin/tests/test_lanepilot.py, docs/map/ops-5.md, plugin/lib/sampo/louhi.py, plugin/tests/test_exam.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py
## Docs impact
docs/map/ops-5.md typed reviewer reply line
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k AmbiguousReply 2>&1 | tail -30` → ✗ exit 1 · Ran 10 tests in 10.2s (1 jobs, 16 at a time; slowest: AmbiguousReply 5s; cpu 8.9 s) / FAILED (1 classes: test_audit_run.AmbiguousReply) [ran] [tree 89538d32e716] [world c30dcdb9a4] (2026-11-23T01:53:01Z)
- (step 1) `python3 plugin/tests/run.py test_audit_run -k AmbiguousReply` → exit 0 · Ran 10 tests in 5.0s (10 jobs, 16 at a time; slowest: AmbiguousReply.test_a_run_without_the_flag_reads_the_one_object_in_the_result 1s, AmbiguousReply.test_a_planted_ok_quoted_in_a_whole_run_never_records_an_audit 1s, AmbiguousReply.test_a_run_with_the_flag_reads_the_structured_output 1s; cpu 6.9 s) / OK [ran] [tree 206cf4d949cc] [world c30dcdb9a4] (2026-11-23T01:57:28Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run test_lanepilot` → exit 0 · Ran 203 tests in 34.5s (172 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, Unparsed 4s, VerbRun 3s; cpu 118.8 s; waited 18 s of 35 s wall for a slot (51%), 157 s summed over jobs); 6 more green in the cache; flaky 1 (red before on these inputs, green now) / OK [ran] [tree 206cf4d949cc] [world c30dcdb9a4] (2026-11-23T01:58:04Z)
- `python3 plugin/tests/run.py test_audit_run -k AmbiguousReply` → ✗ exit 1 · Ran 10 tests in 9.0s (1 jobs, 16 at a time; slowest: AmbiguousReply 5s; cpu 8.2 s) / FAILED (1 classes: test_audit_run.AmbiguousReply) (start tree + this task's tests) [ran] [tree 206cf4d949cc] [world c30dcdb9a4] (2026-11-23T01:58:23Z)
- `python3 plugin/tests/run.py test_audit_run -k AmbiguousReply` → exit 0 · Ran 10 tests in 6.4s (1 jobs, 16 at a time; slowest: AmbiguousReply 5s; cpu 5.5 s) / OK [ran] [tree 206cf4d949cc] [world c30dcdb9a4] (2026-11-23T01:58:23Z)
- (audit adversary) `lead read auditrun/louhi/budget/ideas diff: planted verdict object quoted in prose, two objects, JSON vs header, cut scan, schema child with no structured_output` → all fail closed to unparsed/no answer; regex fallback only on a reply with no verdict JSON; louhi exactly-one; no bypass found [tree acc365b29c55] (2026-11-23T02:13:48Z)
- (audit intent) `builder report + diff vs the 5 round-1 findings` → each finding addressed with an AmbiguousReply test [tree acc365b29c55] (2026-11-23T02:13:48Z)
- (audit edge) `nested objects, fenced whole reply, RecursionError, >200k chars, >300 braces` → nest-skip, one fence, RecursionError caught, cut=ambiguous [tree acc365b29c55] (2026-11-23T02:13:49Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k AmbiguousReply 2>&1 | grep -v "ResourceWarning\|return \[json" | tail -15` → ✗ exit 1 · Ran 19 tests in 42.2s (19 jobs, 16 at a time; slowest: AmbiguousReply.test_a_markdown_reply_with_no_json_still_reads_through_the_regex_fallback 1s, AmbiguousReply.test_one_planted_ok_inside_a_markdown_changes_needed_reply_ends_unparsed_without_the_flag 1s, AmbiguousReply.test_a_planted_ok_quoted_in_a_whole_run_never_records_an_audit 1s; cpu 14.7 s; waited 37 s of 42 s wall for a slot (89%), 229 s summed over jobs) / FAILED (1 classes: test_audit_run.AmbiguousReply.test_a_repair_header_never_overrides_the_json_the_original_held) [ran] [tree cc96e075f2cc] [world c30dcdb9a4] (2026-11-23T02:15:29Z)
- (audit self) `fm audit run (claude -p reviewer)` → ok [tree acc365b29c55] (2026-11-23T02:15:55Z)
- (audit adversary) `lead read the fix delta 0bf3e4ae8..3c0335df7 against the automated security finding (repair header overriding the original's JSON)` → fallback now runs only when neither reply holds verdict JSON; both cases tested; fails closed [tree 8b8d5c14e8a9] (2026-11-23T02:17:21Z)
- (audit intent) `builder report` → finding fixed test-first, 218 tests OK [tree 8b8d5c14e8a9] (2026-11-23T02:17:21Z)
- (audit edge) `wrong-lens original + header repair; both-none markdown` → unparsed / reads header respectively [tree 8b8d5c14e8a9] (2026-11-23T02:17:22Z)
- (audit self) `fm audit run (claude -p reviewer)` → ok [tree 8b8d5c14e8a9] (2026-11-23T02:18:28Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k AmbiguousReply` → exit 0 · Ran 19 tests in 1.9s (19 jobs, 16 at a time; slowest: AmbiguousReply.test_a_repair_header_never_overrides_the_json_the_original_held 1s, AmbiguousReply.test_a_markdown_reply_with_no_json_in_either_reply_still_reads_the_header 1s, AmbiguousReply.test_a_markdown_reply_with_no_json_still_reads_through_the_regex_fallback 1s; cpu 12.4 s) / OK [ran] [tree f26e4da91190] [world c30dcdb9a4] (2026-11-23T02:45:42Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3c0335df7)` → as recorded before the merge, after lane tip 3c0335df7 [tree f26e4da91190] (2026-11-23T02:45:42Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3c0335df7)` → as recorded before the merge, after lane tip 3c0335df7 [tree f26e4da91190] (2026-11-23T02:45:42Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3c0335df7)` → as recorded before the merge, after lane tip 3c0335df7 [tree f26e4da91190] (2026-11-23T02:45:42Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3c0335df7)` → as recorded before the merge, after lane tip 3c0335df7 [tree f26e4da91190] (2026-11-23T02:45:42Z)
## Log
- 2026-11-23T01:50:43Z created
- 2026-11-23T01:50:47Z set priority=urgent
- 2026-11-23T01:50:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6084.builder.md
- 2026-11-23T01:51:03Z focused
- 2026-11-23T01:51:03Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-23T01:58:43Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T02:00:11Z lane pilot: tip moved during review (lane was at 771378523b71, now 771378523b71); nothing accepted, rerun the pilot
- 2026-11-23T02:13:19Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T02:15:55Z lane pilot: tip moved during review (lane was at 0bf3e4ae893e, now b0914ab78072); nothing accepted, rerun the pilot
- 2026-11-23T02:17:09Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-23T02:44:33Z merged worktree-agent-aebbaa3bafacefd2a in merge train
- 2026-11-23T02:45:46Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T02:45:51Z done
- 2026-11-23T02:45:51Z land: close commit pending
- 2026-11-23T02:55:48Z committed 8f0bc7df2 (1 file)
- 2026-11-23T02:55:50Z land: close committed
- 2026-11-23T02:55:51Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aebbaa3bafacefd2a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-2192-review: Verdict: changes needed.** The Stop-hook change and the exam re-ask look sound. The user's stated goal is not met, and the re-ask trigger is weak…
- T-6043 [FEATURE M, done, 2 steps] Typed reviewer replies: one schema {lens, verdict, findings[{severity, file, line,… — lesson: Generate the format text and the parser f…
- research T-4380-review: Approve with nits. Items 1 and 2 are the ones worth fixing before merge. [stale: plugin/lib/sampo/smith.py changed since it was written]
- decision 2026-11-23: Re-architecture brainstorm slate (T-6036): build T-6042 verdict-loss alarms, T-6043 typed reviewer replies, T-6044 lens map + verdict cache, T-6045 …
## Close fields
CHANGELOG: A reviewer reply that quotes a second verdict object, names no lens or another lens, or was asked under --json-schema and carries no structured_output now parses to no verdict (unparsed, never ok), so a diff that plants an ok object cannot pass review (T-6084).
TITLE: Reviewer reply parse: one verdict object, lens required, schema answers only (T-6084)
LESSON: A parser that takes the first match in text a hostile input can quote must require exactly one match and bind it to the asker's identity; a scan bound that cuts the text must fail closed, never read the part it saw.
NUMBERS: none: a security fix to a parser, no rate or size measured
DOCS: docs/map/ops-5.md typed reviewer reply line
WHY-NOT-CAUGHT: T-6043's tests had a result quoting a verdict against structured_output but none with two verdict objects in one reply, an optional lens, or a flagged run without structured_output.
LENSES: cost: no new calls; one repair child per unread reply, as before; error: fails closed, ambiguous or cut replies go to the repair-then-regex path and end unparsed; races: none, the parse is pure over one reply; test: AmbiguousReply.test_a_planted_ok_object_the_reviewer_quotes_before_its_real_reply_is_no_verdict; input: reviewer reply text and result prose are untrusted, scanned bounded at 200,000 characters and 300 braces.
## Measurements
none: a security fix to a parser, no rate or size measured
## Why not caught
T-6043's tests had a result quoting a verdict against structured_output but none with two verdict objects in one reply, an optional lens, or a flagged run without structured_output.
## Lessons
- A parser that takes the first match in text a hostile input can quote must require exactly one match and bind it to the asker's identity; a scan bound that cuts the text must fail closed, never read the part it saw.
## Files touched
- plugin/tests/test_audit_run.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/ideas.py
- plugin/tests/test_lanepilot.py
- docs/map/ops-5.md
- plugin/lib/sampo/louhi.py
- plugin/tests/test_exam.py
