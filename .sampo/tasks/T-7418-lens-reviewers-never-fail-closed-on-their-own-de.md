---
id: T-7418
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py]
depends_on: []
source: discovered
created: 2026-11-27T18:21:18Z
updated: 2026-11-28T00:50:13Z
asked: derived
planned_by: run-plan
base: c5640f93a9adef4ad61769189041adf9bcd6a106
base_tree: 2962fdc3a20a4caf0d61cb002370e3dd33bcf649
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-27T23:34:48Z
plan0_scope: [plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py]
builder_model: haiku
review_tree: ea36c2143162
changes_asked: ab522c444d1163368
changes_asked_at: 2026-11-28T00:04:54Z
changes_asked_tree: aecfad0afea8
ptier: normal
ptier_why: claimed M; 5 files; 276 changed lines; no linked test for plugin/lib/sampo/auditrun.py, plugin/lib/sampo/ideas.py
verified: strong
unproven: [docs, red]
builder_returned: 2026-11-28T00:11:12Z
returned_tip: 4a9b66e83308ca1329bfc73eafe4e09a7211b176
deferred_to: T-7525
deferred_tree: ea36c2143162
reviewed_tip: 62c4d0d9076d4deee195c802ab43a49dfc8adc96
accepted_tip: 62c4d0d9076d4deee195c802ab43a49dfc8adc96
accepted_at: 1795824874.0
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-28T00:50:11Z
---
# Lens reviewers never fail closed on their own denied reads: a denied or tool-less lens reply is a failed run that retries, and the prompt marks the audits/ files it embeds
## Raw request
> Lens reviewers never fail closed on their own denied reads: a denied or tool-less lens reply is a failed run that retries, and the prompt marks the audits/ files it embeds
## Interpretation
Reading 1: the lens prompt points at audits/ files (T-ID.diff, context, touched, checklists) that named_files already embeds, so the brief should mark each embedded file as embedded below rather than as a path to open. A denied or tool-less lens reply is then a failed run, retried once and recorded with its reason, and a bare changes-needed reply goes through the repair path once. Reading 2: widen the lens's access so it can actually open the audits/ folder, for example with --add-dir or scoped allowedTools. Reading 1 holds. The brief requires the dontAsk model and deny rules to stay unchanged, and the content is already in the prompt, so widening access would solve the wrong problem and weaken the sandbox. Reading 2 is ruled out.
## Assumptions (confidence)
## Acceptance criteria
- [x] a stubbed lens reply with permission_denials, or saying its Read/Grep were denied, is a failed run retried once, never changes needed — verify with `python3 plugin/tests/run.py test_audit_run -k DeniedLens`
- [x] the lens prompt names no audits/ path it is not given: every file named_files embeds is marked embedded in the brief text — verify with `python3 plugin/tests/run.py test_audit_run -k ReadsWhatItIsGiven`
- [x] a typed changes-needed reply with no finding is repaired once, not taken as a bare verdict — verify with `python3 plugin/tests/run.py test_audit_run -k BareVerdict`
## Non-goals
## Approach (options → choice → why)
1. use what exists: named_files already embeds each audits/ file in the prompt; in the brief text, replace each audits/ path it embeds with '(embedded below: <kind>)', and keep the dontAsk model and deny rules unchanged (no --add-dir of the audits folder); fails if: a kind is embedded but not named in the brief, or the lens still names a path it was not given. 2. A reply whose JSON has permission_denials, or whose text says a tool was denied, is a failed run: retry once with a note naming what is embedded and the lane path, then record it failed with that reason and never as a changes-needed verdict; likely outcome: a denied lens stops producing false changes-needed verdicts and fails visibly. 3. A typed 'changes needed' reply with no finding goes through the existing repair path once; likely outcome: a bare verdict gets one repair attempt, and if it still has no finding it is recorded as needing a finding. 4. Fails if: the denied path is the lane itself on some runs; then also pass scoped --allowedTools Read/Grep/Glob rules for the lane (//abs/**); likely outcome: lane reads succeed, but audits/ reads stay denied unless option 1 also holds. 5. do less: fix only option 1 (the brief text) and leave denial handling and the bare-verdict path as they are; likely outcome: the stale pointer is removed, but any future denial is still recorded as changes needed. Choice 1 (80%): option 1 removes the cause the probe identified, since the refused paths are outside the lane and the brief names them; options 2 and 3 are needed for the criteria's fail-closed and repair behaviour; option 4 is held back because the probe showed no denial inside the lane, so widening access is unjustified.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/core.py, plugin/lib/sampo/ideas.py, docs/map/ops-5.md.
## Execution prompt
## Steps
1. [x] test-first: DeniedLens, ReadsWhatItIsGiven, BareVerdict red on trunk
2. [x] auditrun: mark embedded files in the brief text; denied/tool-less reply = failed run with one retry; bare changes-needed through repair; docs/map line
## Resume here
<!-- auto -->
- 2026-11-28T00:03:57Z steps 2/2 done
- git: foreman/T-7418; 5 uncommitted: docs/map/ops-5.md, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/ideas.py, plugin/tests/test_audit_run.py, plugin/tests/test_lanepilot.py
- touched since last checkpoint: plugin/lib/sampo/auditrun.py, plugin/tests/test_lanepilot.py, docs/map/ops-5.md
- ruled out: the other 15 classes (they import none of the changed code paths; the failing checks name lanes.py/serve.py/test_cost.py)
- failures met: ...s-from-failures-and-steers-c0-value-0-0-ef.md | 0 +
## Docs impact
docs/map/ops-5.md: refused reads, embedded files, fail-closed batch
## Verification evidence
- (step 1) `timeout 900 python3 plugin/tests/run.py test_audit_run -k DeniedLens -k ReadsWhatItIsGiven -k BareVerdict` → red as expected (exit 1) · Ran 6 tests in 5.6s (3 jobs, 16 at a time; slowest: DeniedLens 2s, BareVerdict 1s, ReadsWhatItIsGiven 1s; cpu 3.9 s) / FAILED (3 classes: test_audit_run.DeniedLens, test_audit_run.BareVerdict, test_audit_run.ReadsWhatItIsGiven) [ran] [tree af9f26847f9c] [world c30dcdb9a4] (2026-11-27T23:38:20Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 0 tests in 7.9s (0 jobs, 16 at a time; slowest: ; cpu 7.1 s); 86 more green in the cache / OK [ran] [tree b61e5a367f67] [world c30dcdb9a4] (2026-11-27T23:45:41Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 0 tests in 8.2s (0 jobs, 16 at a time; slowest: ; cpu 7.5 s); 87 more green in the cache / OK [ran] [tree 914dbcf82e04] [world c30dcdb9a4] (2026-11-28T00:01:44Z)
- `python3 plugin/tests/run.py test_audit_run -k DeniedLens -k BareVerdict -k ReadsWhatItIsGiven` → ✗ exit 1 · Ran 7 tests in 19.3s (3 jobs, 16 at a time; slowest: DeniedLens 4s, BareVerdict 2s, ReadsWhatItIsGiven 1s; cpu 11.7 s) / FAILED (3 classes: test_audit_run.DeniedLens, test_audit_run.BareVerdict, test_audit_run.ReadsWhatItIsGiven) (start tree + this task's tests) [ran] [tree aecfad0afea8] [world c30dcdb9a4] (2026-11-28T00:02:37Z)
- `python3 plugin/tests/run.py test_audit_run -k DeniedLens -k BareVerdict -k ReadsWhatItIsGiven` → exit 0 · Ran 7 tests in 5.5s (3 jobs, 16 at a time; slowest: DeniedLens 3s, BareVerdict 2s, ReadsWhatItIsGiven 1s; cpu 6.5 s) / OK [ran] [tree aecfad0afea8] [world c30dcdb9a4] (2026-11-28T00:02:37Z)
- (audit intent) `fm-reviewer pass on the diff: the typed not_checked refusal (MEDIUM) fixed with DeniedLens test; the fail-closed batch guard and run_children padding read clean` → ok [tree 3e1cc0bf87d7] (2026-11-28T00:07:53Z)
- (audit adversary) `fm-reviewer pass: refused(), _embed, the batch guard cleared; lines in other modules (louhi, migrate, movemod, pilotsig) are outside this diff and not reviewed` → ok [tree 3e1cc0bf87d7] (2026-11-28T00:07:53Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 0 tests in 9.1s (0 jobs, 16 at a time; slowest: ; cpu 7.7 s); 88 more green in the cache / OK [ran] [tree 3e1cc0bf87d7] [world c30dcdb9a4] (2026-11-28T00:09:14Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k DeniedLens` → exit 0 · Ran 5 tests in 5.2s (5 jobs, 16 at a time; slowest: DeniedLens.test_a_refusal_the_retry_clears_is_read 1s, DeniedLens.test_a_typed_finding_that_quotes_a_denied_read_is_still_a_finding 1s, DeniedLens.test_a_typed_ok_that_names_a_denied_read_in_not_checked_is_a_refused_run 1s; cpu 5.4 s) / OK [ran] [tree 3e1cc0bf87d7] [world c30dcdb9a4] (2026-11-28T00:09:50Z)
- (ac 2) `python3 plugin/tests/run.py test_audit_run -k ReadsWhatItIsGiven` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: ReadsWhatItIsGiven 2s; cpu 2.2 s) / OK [ran] [tree 3e1cc0bf87d7] [world c30dcdb9a4] (2026-11-28T00:09:50Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_run -k BareVerdict` → exit 0 · Ran 2 tests in 4.1s (1 jobs, 16 at a time; slowest: BareVerdict 2s; cpu 2.7 s) / OK [ran] [tree 3e1cc0bf87d7] [world c30dcdb9a4] (2026-11-28T00:09:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c9341f72017f] (2026-11-28T00:12:54Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ea36c2143162] (2026-11-28T00:14:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ea36c2143162] (2026-11-28T00:14:30Z)
- (audit edge) `fm audit run (findings deferred to T-7525)` → ok [tree ea36c2143162] (2026-11-28T00:14:31Z)
## Log
- 2026-11-27T18:21:18Z created
- 2026-11-27T18:21:22Z set priority=urgent
- 2026-11-27T18:21:34Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T23:34:44Z lane: ~/.claude/foreman.lanes/T-7418 on foreman/T-7418
- 2026-11-27T23:34:48Z focused
- 2026-11-27T23:34:48Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-27T23:41:03Z hypothesis: _embed's regex needs a dot before the kind, so the bare audits/T.diff (named by the Diff to review line) never matches and stays unmarked; rules out the label replace (it runs on the brief). Scope: ideas._usage_row gets a denied count (needed by refused()).
- 2026-11-27T23:45:54Z scope widened: plugin/lib/sampo/ideas.py (_usage_row denied count, needed by refused()) and docs/map/ops-5.md (map line, the step's docs item)
- 2026-11-27T23:59:07Z hypothesis: the 3 PilotAnswer failures come from zip(batch,res,rows) silently dropping lenses when run_children returns fewer results/rows than jobs; fixed by padding children() and a fail-closed guard per batch. Ruled out: the other 15 classes (they import none of the changed code paths; the failing checks name lanes.py/serve.py/test_cost.py)
- 2026-11-28T00:00:13Z scope widened: plugin/tests/test_lanepilot.py (PilotAnswer x2): their run_children mocks return one result for two lenses; the fail-closed padding changes the reason text they asserted. Assertions now name the intent failure and the adversary no-reply reason.
- 2026-11-28T00:07:38Z scope widened: plugin/lib/sampo/lanepilot.py:747 (the local reviewer's brief): it embedded audits/ files without labelling their paths in the brief text, the gap AC2 covers; now uses auditrun._embed marks + mark_embedded
- 2026-11-28T00:07:44Z correction: the lanepilot.py:747 edit was NOT made (lease held by T-7144); the gap is captured as a follow-up
- 2026-11-28T00:09:28Z scope: plugin/lib/sampo/ideas.py: _usage_row reads permission_denials into the row (refused reads); docs/map/ops-5.md: the map line for refused reads and the fail-closed batch; plugin/tests/test_lanepilot.py: PilotAnswer assertions match the fail-closed padding (short mock results)
- 2026-11-28T00:10:29Z affected tests waived: worker lane: sampo check is refused here (T-6441); the affected set is 45% of tests and the merge's sampo run gates it once; the 13 failing checks are outside this diff
- 2026-11-28T00:10:35Z done
- 2026-11-28T00:10:45Z committed 4a9b66e83 (6 files)
- 2026-11-28T00:11:12Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T00:50:11Z merged foreman/T-7418 in merge train
- 2026-11-28T00:50:13Z lane removed: ~/.claude/foreman.lanes/T-7418
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6296 [FIX M, planned, 3 steps] A pilot lens whose Read/Grep were denied reviews nothing yet counts as changes needed (T-5960's edge lens, 2026-11-23: 'Read and Grep we…
- T-6159 [FEATURE M, blocked, 3 steps] The brief carries the code, not pointers. The working-set note's line ranges are…
- T-6237 [SECURITY M, active, 3 steps] SECURITY: bypassPermissions headless sessions (pilot fix rounds T-6229, the resolver T-5889, headless builders T-5960) are bounded o…
- decision 2026-11-27: [cites: user steer 2026-11-25 10:04: never deny a ranged Read of an embedded range; let it through and only count it] [confidence: 85%] a builder's …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Why not caught
test_lanepilot PilotAnswer (short-result mock) caught it; its assertion had been written against the drop, so the guard is now asserted
## Lessons
- zip() over a short run_children result silently dropped a lens: a lens with no outcome must fail, never vanish
## Files touched
- plugin/tests/test_audit_run.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/ideas.py
- docs/map/ops-5.md
- plugin/tests/test_lanepilot.py
