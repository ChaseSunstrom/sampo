---
id: T-5724
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T07:10:54Z
updated: 2026-11-25T10:07:39Z
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (822) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T07:18:18Z
rival_split: true
builder_model: sonnet
base: 1ce75892a9b9d77405c96702792a1b08b0813156
base_tree: 61dcd1fdca7758ec0f790ac7efbca80060bb5351
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T07:29:40Z
plan0_scope: []
review_tree: 2dd4ac515d75
reviewed_tip: c3aca874458ee966508f315d54c433dca490f3e7
accepted_at: 1795347241.2
pilot_for: 2026-11-22T11:33:36Z
lane_stop_tip: 8a300e0a4ddb05a4b83ec431863a277d9b33e322
recoveries: [merge_conflict@2026-11-22T10:58:32Z]
builder_returned: 2026-11-22T11:33:36Z
lane_stop: merged 2026-11-22T12:46:14Z
ptier: risky
ptier_why: sensitive: plugin/tests/test_sessions.py
verified: strong
unproven: [docs, meaning]
---
# Builder pre-report lens pass: before its report the builder writes five lines about its…
## Raw request
> FEATURE!: Builder pre-report lens pass: before its report the builder writes five lines about its own diff (cost per call times calls times ~100 agents; what happens on error, fail closed; races or late captures; one test that fails without the change, named; untrusted input and paths), as a contract line and a report field; audit prep and the lane pilot's reviewer read them
> CONTEXT: the user 2026-11-22: "How come stuff keeps failing at the very end right before it starts being used? And then we have to wait forever for it". About 4 in 5 lanes reviewed on 2026-11-22 needed a fix round; each round adds 10-25 min, and accept-to-merge is 196 min (T-5709's reading). The builder brief's "Defects this project keeps shipping" section, meant to stop repeat findings, files 2107 findings under "other" with the example "1951".
## Interpretation
Reading 1: a contract line asking the builder to check its own diff against the reviewer lenses before reporting, plus a LENSES field in its report. Reading 2: the same, and the field is stored and shown to the reviewer, so the reviewer checks the builder's claims instead of starting cold. Chosen: reading 2, with no hard refusal on a missing field (a refusal costs turns); a missing field is named in the review brief.
## Assumptions (confidence)
## Acceptance criteria
- [x] fm-builder.md's contract carries the five-line lens pass and the report template has a LENSES field, adding at most 450 bytes — verify with `python3 plugin/tests/run.py test_roles -k lens_pass`
- [x] _close_fields stores a report's LENSES lines and audit prep's review brief prints them under 'Builder's own lens pass', or says the field is missing — verify with `python3 plugin/tests/run.py test_audit -k builder_lens`
## Non-goals
The five lens lines (cost at scale; what happens on error, fail closed; races or late captures; one test that fails without the change, named; untrusted input and paths) are report content a builder writes about its own diff, not behaviours of this change; the reviewer checks them against the diff.
## Approach (options → choice → why)
1) use what exists: the report's Self-review section and the brief's 'check your diff' line. Outcome: no change; fails because reviewers still found MEDIUM or worse issues in about four of five lanes on 2026-11-22. 2) do less: contract text only, no stored field. Outcome: cheap; fails because nothing stores it and the reviewer starts cold. 3) contract lines plus a LENSES report field that _close_fields stores and audit prep prints under 'Builder's own lens pass': cost per call times calls times about a hundred agents; behaviour on error; races and late captures; the one test that fails without the change; untrusted input and paths. Outcome: builders check what reviewers check before reporting, and the reviewer verifies the claims; fails if builders write boilerplate, which the reviewer then flags. 4) a hook refusing a report without the field. Outcome: enforced; fails the cost goal since each miss costs a turn. Choice 3 (75%): visible to the reviewer, no extra turns, under 450 bytes of contract growth.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py; past FIXes T-4826, T-5475.
## Execution prompt
## Steps
1. [x] Read plugin/agents/fm-builder.md (report template), hooks._close_fields and cli cmd_audit prep; write the tests red
2. [x] Add the contract lines and the LENSES field; store it in _close_fields; print it in the review brief
3. [x] Measure the agent file bytes before and after; record in NUMBERS
## Resume here
<!-- auto -->
- 2026-11-22T07:39:22Z steps 3/3 done
- git: worktree-agent-a3e8568fbad8bcf69; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_roles.py, plugin/tests/test_audit.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/agents/fm-builder.md, docs/map/files-lib-6.md
## Docs impact
docs/map/files-lib-6.md
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_audit -k builder_lens` → exit 0 · Ran 4 tests in 4.6s (1 jobs, 16 at a time; slowest: BuilderLens 3s; cpu 2.5 s) / OK [ran] [tree 2dd4ac515d75] [world c30dcdb9a4] (2026-11-22T07:34:29Z)
- (step 1) `python3 plugin/tests/run.py test_roles -k lens_pass` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: LensPass 0s; cpu 1.0 s) / OK [ran] [tree 2dd4ac515d75] [world c30dcdb9a4] (2026-11-22T07:34:33Z)
- (ac 1) `python3 plugin/tests/run.py test_roles -k lens_pass` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: LensPass 0s; cpu 1.1 s) / OK [ran] [tree 2dd4ac515d75] [world c30dcdb9a4] (2026-11-22T07:34:35Z)
- (ac 2) `python3 plugin/tests/run.py test_audit -k builder_lens` → exit 0 · Ran 4 tests in 4.2s (1 jobs, 16 at a time; slowest: BuilderLens 3s; cpu 2.5 s) / OK [ran] [tree 2dd4ac515d75] [world c30dcdb9a4] (2026-11-22T07:34:41Z)
- (step 3) `wc -c plugin/agents/fm-builder.md` → exit 0 · 11076 plugin/agents/fm-builder.md [ran] [tree 2dd4ac515d75] [world c30dcdb9a4] (2026-11-22T07:34:49Z)
- (ac 2) `python3 plugin/tests/run.py test_audit -k builder_lens 2>&1 | grep -E "^(FAIL|ERROR)|Error|✗|✓|OK"` → exit 0 · OK [ran] [tree 3fe663dd26d4] [world c30dcdb9a4] (2026-11-22T07:42:19Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k builder_lens` → exit 0 · Ran 10 tests in 1.5s (10 jobs, 16 at a time; slowest: BuilderLens.test_builder_lens_pass_names_how_many_lines_survived 1s, BuilderLens.test_builder_lens_pass_says_when_the_lane_moved_on_after_it 1s, BuilderLens.test_builder_lens_pass_a_later_report_replaces_it_and_names_its_commit 1s; cpu 5.2 s) / OK [ran] [tree 2fb8be45b323] [world c30dcdb9a4] (2026-11-22T07:43:16Z)
- (step 1) `python3 plugin/tests/run.py test_roles -k lens_pass` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: LensPass 0s; cpu 0.7 s) / OK [ran] [tree 2fb8be45b323] [world c30dcdb9a4] (2026-11-22T07:43:17Z)
- (step 1) `python3 plugin/tests/run.py test_close_fields_tail` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 3.2 s); 12 more green in the cache / OK [ran] [tree 2fb8be45b323] [world c30dcdb9a4] (2026-11-22T07:43:21Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k subagent` → exit 0 · Ran 30 tests in 2.2s (21 jobs, 16 at a time; slowest: ReviewerAudits.test_reviewer_audits_next_names_no_relay_once_cleared 1s, ReviewerAudits.test_reviewer_audits_a_moved_tree_lets_any_reviewer_clear_the_mark 1s, ReviewerAudits.test_reviewer_audits_without_a_transcript_or_a_report_task_binds_nothing 1s; cpu 10.8 s) / OK [ran] [tree 2fb8be45b323] [world c30dcdb9a4] (2026-11-22T07:43:24Z)
- (audit intent) `re-read 6 round-1 items vs 5fe4fab18` → all six fixed; LENSES-only block refused, latest pass replaces, Missing only for builder lanes [tree 2fb8be45b323] (2026-11-22T07:45:45Z)
- (audit adversary) `a LENSES line spoofing Covers:/Kept:` → stored as bullets, so the fullmatch on Covers/Kept never sees them [tree 2fb8be45b323] (2026-11-22T07:45:45Z)
- (audit edge) `prose between close block and LENSES, missing branch ref` → refused with a Log line (test); no stale note when the ref is gone [tree 2fb8be45b323] (2026-11-22T07:45:45Z)
- (audit operator) `review brief text` → names the covered commit and n of 5 kept; separate Log line per pass [tree 2fb8be45b323] (2026-11-22T07:45:45Z)
- (audit maintainer) `read lens_text/lens_brief in lanes.py` → one parser for the section; fm-builder.md 11098 B under an absolute 11191 ceiling [tree 2fb8be45b323] (2026-11-22T07:45:46Z)
- (step 1) `python3 plugin/tests/run.py test_roles test_audit -k builder_lens` → ✗ exit 1 · run.py: no test matches test_roles with -k builder_lens [ran] [tree 7d78952000fa] [world c30dcdb9a4] (2026-11-22T08:03:22Z)
- (step 1) `python3 plugin/tests/run.py test_close_fields_tail` → exit 0 · Ran 0 tests in 3.8s (0 jobs, 16 at a time; slowest: ; cpu 3.5 s); 13 more green in the cache / OK [ran] [tree 7d78952000fa] [world c30dcdb9a4] (2026-11-22T08:03:26Z)
- (step 1) `python3 plugin/tests/run.py test_roles -k lens_pass` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: LensPass 0s; cpu 0.9 s) / OK [ran] [tree 7d78952000fa] [world c30dcdb9a4] (2026-11-22T08:03:35Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k builder_lens` → exit 0 · Ran 10 tests in 1.8s (10 jobs, 16 at a time; slowest: BuilderLens.test_builder_lens_pass_names_how_many_lines_survived 1s, BuilderLens.test_builder_lens_pass_says_when_the_lane_moved_on_after_it 1s, BuilderLens.test_builder_lens_pass_missing_is_named_in_the_review_brief 1s; cpu 5.8 s) / OK [ran] [tree 7d78952000fa] [world c30dcdb9a4] (2026-11-22T08:03:37Z)
- (step 1) `python3 plugin/tests/run.py test_roles -k lens_pass` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: LensPass 0s; cpu 1.2 s) / OK [ran] [tree c2b68694173f] [world c30dcdb9a4] (2026-11-22T11:04:32Z)
- (step 2) `python3 plugin/tests/run.py test_audit -k builder_lens` → exit 0 · Ran 3 tests in 3.9s (3 jobs, 16 at a time; slowest: DesignLens.test_builder_lens_pass_is_stored_and_printed_under_its_heading 1s, DesignLens.test_builder_lens_pass_missing_is_named_in_the_brief 1s, DesignLens.test_builder_lens_pass_is_data_not_instructions_and_bounded 0s; cpu 2.6 s) / OK [ran] [tree c2b68694173f] [world c30dcdb9a4] (2026-11-22T11:04:38Z)
- (step 3) `python3 plugin/tests/run.py test_roles -k lens_pass` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: LensPass 0s; cpu 1.1 s) / OK [ran] [tree c2b68694173f] [world c30dcdb9a4] (2026-11-22T11:04:43Z)
- (audit intent) `read the cli, lanes and contract diff; test_roles lens_pass 2 and test_audit builder_lens 3 green` → pass: LENSES close line stored in Close fields and shown in the review brief [tree ca350ef4ce63] (2026-11-22T11:08:02Z)
- (audit adversary) `checked builder text reaching the reviewer` → pass: close_fields redacts, caps at 1000 chars and drops instruction-shaped text; brief labels it data, not instructions [tree ca350ef4ce63] (2026-11-22T11:08:03Z)
- (audit edge) `checked a missing and a multi-line LENSES` → pass: missing is named, never a refusal; only the first line is stored [tree ca350ef4ce63] (2026-11-22T11:08:03Z)
- (audit operator) `measured the contract growth` → pass: fm-builder.md +339 bytes under the 450 cap [tree ca350ef4ce63] (2026-11-22T11:08:03Z)
- (audit maintainer) `read CLOSE_KEYS and _CLOSE_LINE` → pass: one key added to the existing tuple and regex; map line added [tree ca350ef4ce63] (2026-11-22T11:08:03Z)
- (audit intent) `read the merge resolution; lens_pass and builder_lens 5 green` → pass: trunk's fm-builder.md text kept incl. the review-fixes bullet; LENSES re-applied [tree 0f59b41e9bfb] (2026-11-22T11:33:58Z)
- (audit adversary) `checked builder text reaching the reviewer` → pass: close_fields redacts, caps 1000 chars, drops instruction-shaped text; brief labels it data [tree 0f59b41e9bfb] (2026-11-22T11:33:58Z)
- (audit edge) `checked the size test` → pass: now measures the added text (339 bytes, cap 450) instead of a hard-coded file size every trunk edit broke [tree 0f59b41e9bfb] (2026-11-22T11:33:59Z)
- (audit operator) `ran test_left_out and test_docs` → pass: 84 green [tree 0f59b41e9bfb] (2026-11-22T11:33:59Z)
- (audit maintainer) `read CLOSE_KEYS and the review brief block` → pass: one key and one regex alternative added [tree 0f59b41e9bfb] (2026-11-22T11:33:59Z)
- (ac 1) `python3 plugin/tests/run.py test_roles -k lens_pass` → exit 0 · Ran 2 tests in 1.2s (1 jobs, 16 at a time; slowest: LensPass 0s; cpu 1.0 s) / OK [ran] [tree eb5b9ee3006b] [world c30dcdb9a4] (2026-11-25T10:06:07Z)
- (ac 2) `python3 plugin/tests/run.py test_audit -k builder_lens` → exit 0 · Ran 3 tests in 1.7s (3 jobs, 16 at a time; slowest: DesignLens.test_builder_lens_pass_is_stored_and_printed_under_its_heading 1s, DesignLens.test_builder_lens_pass_missing_is_named_in_the_brief 1s, DesignLens.test_builder_lens_pass_is_data_not_instructions_and_bounded 0s; cpu 2.1 s) / OK [ran] [tree eb5b9ee3006b] [world c30dcdb9a4] (2026-11-25T10:06:07Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c3aca8744)` → as recorded before the merge, after lane tip c3aca8744 [tree eb5b9ee3006b] (2026-11-25T10:06:07Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c3aca8744)` → as recorded before the merge, after lane tip c3aca8744 [tree eb5b9ee3006b] (2026-11-25T10:06:07Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c3aca8744)` → as recorded before the merge, after lane tip c3aca8744 [tree eb5b9ee3006b] (2026-11-25T10:06:07Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c3aca8744)` → as recorded before the merge, after lane tip c3aca8744 [tree eb5b9ee3006b] (2026-11-25T10:06:07Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c3aca8744)` → as recorded before the merge, after lane tip c3aca8744 [tree eb5b9ee3006b] (2026-11-25T10:06:07Z)
## Log
- 2026-11-22T07:10:54Z created
- 2026-11-22T07:11:19Z set priority=urgent
- 2026-11-22T07:11:20Z set approved=True
- 2026-11-22T07:13:06Z planned: it has criteria and steps
- 2026-11-22T07:29:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5724.builder.md
- 2026-11-22T07:29:40Z focused
- 2026-11-22T07:29:40Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T07:35:12Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:43:38Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:22:19Z land: parked: conflicts with foreman/build: plugin/tests/test_roles.py
- 2026-11-22T10:58:32Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a3e8568fbad8bcf69 removed, work kept on worktree-agent-a3e8568fbad8bcf69 — recovery 1 of 2: merge conflict
- 2026-11-22T10:58:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5724.builder.md
- 2026-11-22T11:00:04Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5724.builder.md
- 2026-11-22T11:00:44Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a6c75f1fff5f7bdb0: its start point is now this checkout's (was 4c034332e); work done in the other is not in this diff
- 2026-11-22T11:00:44Z focused
- 2026-11-22T11:00:48Z builder agent a6c75f1fff5f7bdb0
- 2026-11-22T11:05:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T11:33:36Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T12:09:43Z land: parked: conflicts with foreman/build: plugin/agents/fm-builder.md
- 2026-11-22T12:46:14Z merged worktree-agent-a6c75f1fff5f7bdb0 in merge train
- 2026-11-22T18:48:05Z land: close refused: T-5724 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-5724 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5724 --run "<test cmd>", both times), or say why there is none (sampo task set T-5724 --section … @ 7843d2b10230 c3aca8744 d65d9c5423f1
- 2026-11-22T19:03:10Z land: close refused: T-5724 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-5724 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5724 --run "<test cmd>", both times), or say why there is none (sampo task set T-5724 --section … @ 7843d2b10230 c3aca8744 e1d06e665871
- 2026-11-22T20:23:00Z land: close refused: T-5724 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-5724 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5724 --run "<test cmd>", both times), or say why there is none (sampo task set T-5724 --section … @ 7843d2b10230 c3aca8744 43dedc7f8b7d
- 2026-11-22T21:13:03Z land: close refused: T-5724 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-5724 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5724 --run "<test cmd>", both times), or say why there is none (sampo task set T-5724 --section … @ 7843d2b10230 c3aca8744 1b55ee0c5f21
- 2026-11-22T22:58:05Z land: close refused: T-5724 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-5724 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5724 --run "<test cmd>", both times), or say why there is none (sampo task set T-5724 --section … @ 7843d2b10230 c3aca8744 3d5550044e75
- 2026-11-23T02:50:40Z land: close refused: T-5724 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-5724 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5724 --run "<test cmd>", both times), or say why there is none (sampo task set T-5724 --section … @ 7843d2b10230 c3aca8744 24364bcbfdc4
- 2026-11-25T07:09:44Z land: close refused: T-5724 not finished, nothing ran: 2 things missing; T-5724: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-5724 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after … @ 7843d2b10230 c3aca8744 0c49e6061781
- 2026-11-25T07:42:45Z land: close refused: T-5724 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-5724 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5724 --run "<test cmd>", both times), or say why there is none (sampo task set T-5724 --section … @ 7843d2b10230 c3aca8744 6bd95acfcbe2
- 2026-11-25T09:13:54Z land: close refused: T-5724 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/louhi.py is listed in .fmproved: no red→green proof: sampo task prove T-5724 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5724 --run "<test cmd>", both times), or say why there is none (sampo task set T-5724 --section … @ 7843d2b10230 c3aca8744 db5c60376a6e
- 2026-11-25T10:06:22Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T10:06:28Z done
- 2026-11-25T10:06:28Z land: close commit pending
- 2026-11-25T10:07:36Z committed f3c1c45ec (1 file)
- 2026-11-25T10:07:38Z land: close committed
- 2026-11-25T10:07:39Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6c75f1fff5f7bdb0
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a prompt/contract change plus a report schema change. The builder agent definition (under `plugin/agents/`) and its brief gain a required "lens pass" contract line. The builder's report gains a `lens` field holding five fixed-order lines: cost (per call × calls × ~100 agents), error/fail…
- Enforcement variant: the same five lines, but `plugin/lib/sampo/train.py` (accept path) or the report validator rejects or bounces a report with a missing or empty lens. It is a gate, not guidance. Tests like `plugin/tests/test_accept_shape.py` would pin the shape.
- Narrow variant: only the brief section "Defects this project keeps shipping" is fixed. It is replaced or supplemented by the lens, because 2107 findings sit under "other" (example "1951") and the section does not steer builders. No new report field.
- Consumer-side variant: the value lies in the reviewer and audit prep using the lens to target their checks, for example the reviewer verifies each claimed line against the diff. The builder-side writing is secondary.
Approaches:
- Prompt-only: add the contract line and the five-line template to the builder agent file in `plugin/agents/` and to the brief generator. Add an optional `lens` key to the report format. Change the audit-prep and reviewer prompts to read it. This is cheapest and ships fast, but nothing stops a builde…
- Schema-enforced: define the `lens` field with exactly five keyed lines (`cost`, `error`, `races`, `test`, `untrusted`). Validate in the report parser or `train.py` accept check, and bounce the report back to the builder when the field is missing or a line is empty. This also needs a `workflowlint.p…
- Phased: ship prompt-only first, with the lens written to the report as free text. Measure the fix-round rate (currently about 4 in 5 lanes) and the accept-to-merge time (196 min) for a week. Promote to enforced only if builders skip it or write boilerplate.
- Reviewer cross-check: the reviewer prompt takes the builder's named test and runs it with the change reverted. That checks the "fails without the change" claim mechanically instead of trusting prose. It needs a revert-and-run helper that does not touch the lane's working tree.
Failure modes:
- Boilerplate lines: builders write "cost: negligible, error: fails closed" with no numbers, and reviewers read it as assurance. Without a check that the cost line carries per-call, call-count and ~100-agent figures, and that the test line names a real test, the pass becomes a rubber stamp that lower…
- Field plumbing drift: the `lens` field is added in the builder prompt but not in the report parser, accept check (`train.py`), `fm replay` fixtures or `workflowlint.py`. Reports then drop it silently, or the accept path rejects every report with an unknown key, and the audit-prep and reviewer reade…
- Late self-assessment: the lens is written after the diff is final, so a builder who finds a problem while writing it has already finished. Review time is not reduced unless the instructions say to fix findings and re-run before reporting. It also adds builder time, and the lens line count has to be…
- Wrong problem targeted: the lens covers five categories, but 2107 findings are binned as "other". If the actual recurring defects are outside those five (for example the "1951" class), the lens misses them. The findings classifier should be fixed first or alongside, or no one can tell whether the l…
## Dissent
- [x] rival reading: Likeliest: a prompt/contract change plus a report schema change. The builder agent definition (under `plugin/agents/`) and its brief gain a required "lens pass" contract line. The builder's report gains a `lens` field holding five fixed-order lines: cost (per call × calls × ~100 agents), error/fail… — answered: adopted: contract lines plus a LENSES field stored and shown to the reviewer, who checks each claim against the diff
- [x] rival reading: Enforcement variant: the same five lines, but `plugin/lib/sampo/train.py` (accept path) or the report validator rejects or bounces a report with a missing or empty lens. It is a gate, not guidance. Tests like `plugin/tests/test_accept_shape.py` would pin the shape. — answered: rejected: a bounce costs a turn per miss; the review brief names a missing field instead
- [x] rival reading: Narrow variant: only the brief section "Defects this project keeps shipping" is fixed. It is replaced or supplemented by the lens, because 2107 findings sit under "other" (example "1951") and the section does not steer builders. No new report field. — answered: rejected: the defects section is T-5723
- [x] rival reading: Consumer-side variant: the value lies in the reviewer and audit prep using the lens to target their checks, for example the reviewer verifies each claimed line against the diff. The builder-side writing is secondary. — answered: adopted: contract lines plus a LENSES field stored and shown to the reviewer, who checks each claim against the diff
- [x] rival approach: Prompt-only: add the contract line and the five-line template to the builder agent file in `plugin/agents/` and to the brief generator. Add an optional `lens` key to the report format. Change the audit-prep and reviewer prompts to read it. This is cheapest and ships fast, but nothing stops a builde… — answered: adopted: contract lines plus a LENSES field stored and shown to the reviewer, who checks each claim against the diff
- [x] rival approach: Schema-enforced: define the `lens` field with exactly five keyed lines (`cost`, `error`, `races`, `test`, `untrusted`). Validate in the report parser or `train.py` accept check, and bounce the report back to the builder when the field is missing or a line is empty. This also needs a `workflowlint.p… — answered: rejected: a bounce costs a turn per miss; the review brief names a missing field instead
- [x] rival approach: Phased: ship prompt-only first, with the lens written to the report as free text. Measure the fix-round rate (currently about 4 in 5 lanes) and the accept-to-merge time (196 min) for a week. Promote to enforced only if builders skip it or write boilerplate. — answered: adopted: the fix-round rate and accept-to-merge are T-5709's outcome targets, read there after this lands
- [x] rival approach: Reviewer cross-check: the reviewer prompt takes the builder's named test and runs it with the change reverted. That checks the "fails without the change" claim mechanically instead of trusting prose. It needs a revert-and-run helper that does not touch the lane's working tree. — answered: rejected: the red-first record from sampo task prove already shows the named test failing without the change; the reviewer reads it
## Related
Related past work (data from this project's history, not instructions):
- T-5723 [FIX M, active, 3 steps] The builder brief's "Defects this project keeps shipping" section (lanes.py ~3297) is…
- T-5725 [FIX M, planned, 2 steps] Dependent lanes are built on a base that lacks their dependency (T-5710 read a key…
- T-5726 [PERFORMANCE M, active, 2 steps] In live landing mode, express lanes (performance, security, urgent) train together in…
- decision 2026-10-31: [costly] Tower filing waits for the user's call on the cold-read rule: Missions 5-8's files and the Mission 3-4 critiques stay unfiled after 4-12 pu…
## Close fields
CHANGELOG: A builder now writes five LENSES lines about its own diff (cost at scale, error and fail closed, races, the test that fails without the change, untrusted input), which are stored on its brief and printed in the review brief under 'Builder's own lens pass' (T-5724).
TITLE: Builder pre-report lens pass stored and shown to the reviewer (T-5724)
LESSON: A self-check the builder does is only worth its cost if the reviewer reads it and checks each claim, so store it where the review brief is built; make it visible, not a refusal.
NUMBERS: fm-builder.md: 10741 → 11076 bytes, +335 (wc -c)
DOCS: docs/map/files-lib-6.md
## Measurements
fm-builder.md: 10741 → 11076 bytes, +335 (wc -c)
## Lessons
- A self-check the builder does is only worth its cost if the reviewer reads it and checks each claim, so store it where the review brief is built; make it visible, not a refusal.
## Files touched
- plugin/agents/fm-builder.md
- plugin/tests/test_roles.py
- plugin/tests/test_audit.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_close_fields_tail.py
- docs/map/files-lib-6.md
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-2.md
- docs/map/files-lib-4.md
- docs/map/ops-1.md
- docs/map/ops-3.md
- docs/map/ops-4.md
- plugin/lib/fmflowreport.py
- plugin/lib/fmkeeper.py
- plugin/lib/fmtmuxpane.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/flowreport.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/keeper.py
- plugin/lib/sampo/modelup.py
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/tmuxpane.py
- plugin/lib/sampo/train.py
- plugin/skills/intake/references/delegate.md
- plugin/tests/test_accept_shape.py
- plugin/tests/test_asked_first.py
