---
id: T-6768
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/fmcli.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py, plugin/tests/test_plan_multiline_verify.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_intake_kept_whole.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:07Z
updated: 2026-11-30T04:06:21Z
asked: derived
batch: [T-4896, T-5555]
planned_by: run-plan
rival_at: 2026-11-29T14:31:55Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_audit_run, python3 plugin/tests/run.py test_plan_multiline_verify]
lane_branch: foreman/T-6768
base: cf3fd0a180523d49d29f2e49a8365f5762a016b6
base_tree: 4e5615f16f87e9389d0856bddd5ada66b885426f
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T01:53:30Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/fmcli.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py, plugin/tests/test_plan_multiline_verify.py]
builder_model: haiku
review_tree: e12f57014ff4
changes_asked: a32e2eb70363822de
changes_asked_at: 2026-11-30T02:20:28Z
changes_asked_tree: c3e4658e5576
ptier: normal
ptier_why: claimed M; 5 files; 105 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, 1 left out
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T02:32:21Z
returned_tip: a0304cfd8f128d9ec10747b8b26eb54d2d0877b6
pilot_for: 2026-11-30T02:32:21Z
reviewed_tip: 12fc70aaf4259a8d81a5dc3d1599b7cd3ee51f40
accepted_tip: 12fc70aaf4259a8d81a5dc3d1599b7cd3ee51f40
accepted_at: 1796006340.3
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-30T02:32:21Z
pilot_done_tip: a0304cfd8f128d9ec10747b8b26eb54d2d0877b6
pilot_done_at: 2026-11-30T02:39:02Z
lane_stop: merged 2026-11-30T04:06:20Z
---
# Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4…
## Raw request
> T-4896: FIX: a multi-line --step is cut to its first line at intake: 'Delete the following:\n- data/a.csv' stores only 'Delete the following:', so bullets are dropped silently; keep the text or refuse (T-4821's builder, 2026-11-16)
> T-5555: Audit results are stored cut at about 400 characters in task files and the ledger: fixers and reviewers could not read whole findings on 2026-11-21; keep the full text and cut only on display
## Interpretation
Reading 1: do T-4896, T-5555 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6768. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4896: FIX: a multi-line --step is cut to its first line at intake: 'Delete the following:\n-… works — verify with `python3 -I plugin/tests/run.py -k t4896`
- [x] T-5555: Audit results are stored cut at about 400 characters in task files and the ledger:… works — verify with `python3 -I plugin/tests/run.py -k t5555`
## Non-goals
## Approach (options → choice → why)
1. use what exists: keep the full --step text at intake in the existing task-file and ledger writer, and cut it only in the display function; fails if: a reader of the ledger assumes one line per entry and breaks on newlines. 2. do less: refuse a multi-line --step with an error for T-4896 and leave audit text cut for T-5555; likely outcome: audit findings stay unreadable and builders lose bullet lists. 3. store the full text in a sidecar file next to the ledger; fails if: the sidecar and the ledger drift apart. Choice 1 (68%): the writer and the display function are existing seams, and refusing would block the bullet lists builders need.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py; past FIXes T-6188, T-6677, T-6896, T-7297, T-7418.
## Execution prompt
## Steps
1. [x] T-4896: FIX: a multi-line --step is cut to its first line at intake: 'Delete the following:\n-…
2. [x] T-5555: Audit results are stored cut at about 400 characters in task files and the ledger:…
## Resume here
<!-- auto -->
- 2026-11-30T02:19:14Z steps 2/2 done
- git: foreman/T-6768; 5 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_intake_kept_whole.py
- failures met: t-0 [fix s] repro step — planned (t-0-repro-step.md) warning: it can't fail (nothing in i…
## Docs impact
none: internal fix; no doc describes the cut
## Verification evidence
- (step 1) `python3 -I plugin/tests/run.py -k t4896` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: T4896StepKeepsEveryLine 0s; cpu 1.5 s) / OK [ran] [tree c3e4658e5576] [world c30dcdb9a4] (2026-11-30T02:16:31Z)
- (step 2) `python3 -I plugin/tests/run.py -k t5555` → exit 0 · Ran 2 tests in 2.0s (1 jobs, 16 at a time; slowest: T5555AuditKeepsWholeText 1s; cpu 1.7 s) / OK [ran] [tree c3e4658e5576] [world c30dcdb9a4] (2026-11-30T02:16:35Z)
- (step 1) `python3 -I plugin/tests/run.py -k t4896` → ✗ exit 1 · Ran 2 tests in 7.2s (1 jobs, 16 at a time; slowest: T4896StepKeepsEveryLine 0s; cpu 6.8 s) / FAILED (1 classes: test_intake_kept_whole.T4896StepKeepsEveryLine) (start tree + this task's tests) [ran] [tree c3e4658e5576] [world c30dcdb9a4] (2026-11-30T02:16:55Z)
- (step 1) `python3 -I plugin/tests/run.py -k t4896` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: T4896StepKeepsEveryLine 0s; cpu 1.5 s) / OK [ran] [tree c3e4658e5576] [world c30dcdb9a4] (2026-11-30T02:16:55Z)
- (step 2) `python3 -I plugin/tests/run.py -k t5555` → ✗ exit 1 · Ran 2 tests in 7.1s (1 jobs, 16 at a time; slowest: T5555AuditKeepsWholeText 1s; cpu 6.8 s) / FAILED (1 classes: test_intake_kept_whole.T5555AuditKeepsWholeText) (start tree + this task's tests) [ran] [tree c3e4658e5576] [world c30dcdb9a4] (2026-11-30T02:17:06Z)
- (step 2) `python3 -I plugin/tests/run.py -k t5555` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: T5555AuditKeepsWholeText 1s; cpu 1.6 s) / OK [ran] [tree c3e4658e5576] [world c30dcdb9a4] (2026-11-30T02:17:06Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t4896 2>&1 | grep -E "^(FAIL|AssertionError)|^Ran|^OK|FAILED" | head` → ✗ exit 1 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: T4896StepKeepsEveryLine 1s; cpu 1.6 s) / FAILED (1 classes: test_intake_kept_whole.T4896StepKeepsEveryLine) [ran] [tree 023175677497] [world c30dcdb9a4] (2026-11-30T02:20:41Z)
- (step 1) `python3 -I plugin/tests/run.py -k t4896` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: T4896StepKeepsEveryLine 1s; cpu 1.6 s) / OK [ran] [tree 6ca334a23066] [world c30dcdb9a4] (2026-11-30T02:21:47Z)
- (step 1) `python3 -I plugin/tests/run.py -k t4896` → ✗ exit 1 · Ran 3 tests in 6.6s (1 jobs, 16 at a time; slowest: T4896StepKeepsEveryLine 1s; cpu 6.4 s) / FAILED (1 classes: test_intake_kept_whole.T4896StepKeepsEveryLine) (start tree + this task's tests) [ran] [tree 6ca334a23066] [world c30dcdb9a4] (2026-11-30T02:22:00Z)
- (step 1) `python3 -I plugin/tests/run.py -k t4896` → exit 0 · Ran 3 tests in 4.2s (1 jobs, 16 at a time; slowest: T4896StepKeepsEveryLine 1s; cpu 1.6 s) / OK [ran] [tree 6ca334a23066] [world c30dcdb9a4] (2026-11-30T02:22:00Z)
- (step 2) `python3 -I plugin/tests/run.py -k t5555` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: T5555AuditKeepsWholeText 1s; cpu 1.6 s) / OK [ran] [tree 6ca334a23066] [world c30dcdb9a4] (2026-11-30T02:22:03Z)
- (audit intent) `reviewer pass over the diff and the two tests` → changes needed: edit_step newline fixed (test added); finding-event caps and add_audit how newline are pre-existing, captured T-8517 and T-6671 [tree 6ca334a23066] (2026-11-30T02:22:14Z)
- (audit adversary) `reviewer pass: adversary lens on the diff` → ok for this change; add_audit how newline is pre-existing, captured to T-6671 [tree 6ca334a23066] (2026-11-30T02:22:14Z)
- (audit edge) `reviewer pass: edge lens on the diff` → ok: join is string-only; CRLF covered by splitlines; None becomes 'None' only where str() is applied to a caller's None, not reachable from the CLI [tree 6ca334a23066] (2026-11-30T02:22:15Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t4896` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:22:00Z [ran] [tree 6ca334a23066] [world c30dcdb9a4] (2026-11-30T02:22:32Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t5555` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T02:22:03Z [ran] [tree 6ca334a23066] [world c30dcdb9a4] (2026-11-30T02:22:32Z)
- (audit edge) `reviewer pass (intent, adversary, edge) on the diff; tests: t4896 (3) and t5555 (2) green, each proved red on the start tree; full audit, review, step, plan and train groups run (remaining failures also fail on HEAD)` → join is string-only; CRLF covered; no new edge found [tree 6ca334a23066] (2026-11-30T02:22:32Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t4896` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 16 at a time; slowest: T4896StepKeepsEveryLine 1s; cpu 1.6 s) / OK [ran] [tree a0c066f5cd26386dd56b67450298ee81f5a20c66] [world c30dcdb9a4] (2026-11-30T02:32:29Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t5555` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: T5555AuditKeepsWholeText 1s; cpu 1.6 s) / OK [ran] [tree a0c066f5cd26386dd56b67450298ee81f5a20c66] [world c30dcdb9a4] (2026-11-30T02:32:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a0c066f5cd26] (2026-11-30T02:34:36Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e12f57014ff4] (2026-11-30T02:36:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e12f57014ff4] (2026-11-30T02:36:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e12f57014ff4] (2026-11-30T02:36:07Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree e12f57014ff4] (2026-11-30T02:38:45Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree e12f57014ff4] (2026-11-30T02:38:47Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree e12f57014ff4] (2026-11-30T02:38:48Z)
## Log
- 2026-11-26T01:51:07Z created
- 2026-11-29T14:30:33Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T15:02:13Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T15:32:42Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T17:06:36Z planning pass: wrote dissent from one model call
- 2026-11-29T17:06:43Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/fmcli.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py, plugin/tests/test_plan_multiline_verify.py
- 2026-11-30T01:53:28Z lane: ~/.claude/foreman.lanes/T-6768 on foreman/T-6768
- 2026-11-30T01:53:30Z focused
- 2026-11-30T01:53:30Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T01:53:44Z focused
- 2026-11-30T01:56:34Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/fmcli.py', 'plugin/lib/sampo/auditrun.py', 'plugin/tests/test_audit_run.py', 'plugin/tests/test_plan_multiline_verify.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_intake_kept_whole.py']
- 2026-11-30T01:56:35Z steer: scope widened to core.py (add_step: T-4896 one-line step), lanes.py (review_audits/_review_result: no 300/200 cuts), train.py (audit event data cut), and the new test file plugin/tests/test_intake_kept_whole.py; the audit cuts sit in these files, not in the two listed batch tests
- 2026-11-30T02:22:55Z done
- 2026-11-30T02:23:08Z committed b2658c52db (6 files)
- 2026-11-30T02:32:21Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:59:49Z lane removed: ~/.claude/foreman.lanes/T-6768 (branch foreman/T-6768 kept: not merged)
- 2026-11-30T04:06:20Z merged foreman/T-6768 in merge train
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: two persistence bugs in the Sampo task ledger: `--step` is first-line-truncated during task intake (behavior: create task from CLI in `plugin/lib/sampo/cli.py` / `plugin/lib/fmcli.py`) and `audit` findings are ~400-char-truncated when written to `.sampo/tasks/` and the ledger (behavior: …
- A shared field sanitizer in the task writer/guard (symbol: `sanitize_task`, `truncate`, or `[:400]` in `plugin/lib/fmguard.py` / `plugin/lib/sampo/core.py`) treats `step` and `audit` as one-line display strings, so both fixes may land in one normalization path.
- T-4821’s builder is the batch/task builder in `plugin/lib/sampo/train.py` (turned on by `plugin/tests/test_accept_batch.py`, `test_accept_harness.py`, `test_accept_shape.py`) that composes the `--step` value; the bug could be builder-emitted multiline plus intake parser in `plugin/lib/fmcli.py` dro…
- The task-file/ledger format itself is line-based and cannot represent multiline `step` or long `audit` without escaping/encoding (behavior: roundtrip in `plugin/tests/e2e/roundtrip.py` and `fm replay`), requiring a schema/encoding change rather than only a string pass-through.
Approaches:
- Store full text: remove/replace first-line and 400-char truncation in the intake/audit write path (behavior: task creation/audit persistence) in `plugin/lib/sampo/cli.py`, `plugin/lib/sampo/core.py`, and `plugin/lib/sampo/lanes.py`; write `step` and `audit` as full JSON/YAML strings in `.sampo/task…
- Move truncation to display: keep full values in storage but truncate only in `fm replay`, `mods/foreman-ui` (behavior: UI/replay rendering), and any ledger export that prints rows, so reviewers see full findings from task files.
- If the file format cannot safely carry multiline/long text, add an encoded raw field (e.g. `step_raw`/`audit_raw` base64 or JSON string) to the task/ledger schema in `plugin/lib/sampo/core.py`/`lanes.py`, with migration/backfill for existing `.sampo/tasks/` entries.
- Alternatively, refuse unsafe `--step` values: detect newline in the CLI intake handler (`plugin/lib/fmcli.py`/`plugin/lib/sampo/cli.py`) and exit with an error instead of storing first line; for audit, still store full text or make the audit writer fail if it must clip.
Failure modes:
- Writer changes in `plugin/lib/sampo/core.py`/`lanes.py` without updating `plugin/tests/e2e/roundtrip.py` and `python3 -I plugin/lib/sampo/workflowlint.py` leave old truncated `.sampo/tasks/`/ledger files failing replay or lint.
- Preserving multiline `--step` in `plugin/lib/fmcli.py` but leaving a line-based parser in `plugin/lib/sampo/lanes.py` or `fm replay` causes later commands to read only the first line or split the task incorrectly.
- Moving clipping to display in `mods/foreman-ui` or `fm replay` but not removing `[:400]` in the audit persistence path leaves `plugin/tests/e2e/roundtrip.py` proving the ledger still stores unreadable findings.
- Refusing multiline `--step` without updating T-4821’s builder in `plugin/lib/sampo/train.py` breaks batch acceptance tests (`test_accept_batch.py`, `test_accept_harness.py`, `test_accept_shape.py`) and CLI scripts that expect intake to succeed.
## Dissent
- [x] rival reading: Likeliest: two persistence bugs in the Sampo task ledger: `--step` is first-line-truncated during task intake (behavior: create task from CLI in `plugin/lib/sampo/cli.py` / `plugin/lib/fmcli.py`) and `audit` findings are ~400-char-truncated when written to `.sampo/tasks/` and the ledger (behavior: … — answered: adopted: two separate persistence bugs with separate symptoms, one at intake for --step and one at the audit write path for ~400-char truncation. Each keeps its own criteria, so the batch shares only…
- [x] rival reading: A shared field sanitizer in the task writer/guard (symbol: `sanitize_task`, `truncate`, or `[:400]` in `plugin/lib/fmguard.py` / `plugin/lib/sampo/core.py`) treats `step` and `audit` as one-line display strings, so both fixes may land in one normalization path. — answered: rejected: no evidence in the brief that a shared sanitizer or a [:400] truncation shared by both fields exists. If the T-4896 and T-5555 criteria show one, the fix goes in that shared seam and both c…
- [x] rival reading: T-4821’s builder is the batch/task builder in `plugin/lib/sampo/train.py` (turned on by `plugin/tests/test_accept_batch.py`, `test_accept_harness.py`, `test_accept_shape.py`) that composes the `--step` value; the bug could be builder-emitted multiline plus intake parser in `plugin/lib/fmcli.py` dro… — answered: rejected: the T-4821 builder may emit multi-line steps, but that does not replace the intake fix, because CLI callers hit the same first-line cut. The T-4896 test feeds a multi-line step through the …
- [x] rival reading: The task-file/ledger format itself is line-based and cannot represent multiline `step` or long `audit` without escaping/encoding (behavior: roundtrip in `plugin/tests/e2e/roundtrip.py` and `fm replay`), requiring a schema/encoding change rather than only a string pass-through. — answered: adopted: the line-based task file and ledger are the main risk of choice 1. The T-4896 criterion includes a roundtrip check through the e2e roundtrip path. If newlines break a reader, the fallback is…
- [x] rival approach: Store full text: remove/replace first-line and 400-char truncation in the intake/audit write path (behavior: task creation/audit persistence) in `plugin/lib/sampo/cli.py`, `plugin/lib/sampo/core.py`, and `plugin/lib/sampo/lanes.py`; write `step` and `audit` as full JSON/YAML strings in `.sampo/task… — answered: adopted: this is choice 1. Full text is kept in the intake and audit write path in the task writer and ledger writer, with no first-line or 400-char cut at storage.
- [x] rival approach: Move truncation to display: keep full values in storage but truncate only in `fm replay`, `mods/foreman-ui` (behavior: UI/replay rendering), and any ledger export that prints rows, so reviewers see full findings from task files. — answered: adopted: this is the display half of choice 1. Truncation stays only in the display function used by replay, the UI and ledger export, so readers see full findings in the task files and in the ledger.
- [x] rival approach: If the file format cannot safely carry multiline/long text, add an encoded raw field (e.g. `step_raw`/`audit_raw` base64 or JSON string) to the task/ledger schema in `plugin/lib/sampo/core.py`/`lanes.py`, with migration/backfill for existing `.sampo/tasks/` entries. — answered: rejected: an encoded raw field with migration and backfill of existing task files is a schema change, too large for a small fix. Once the first-line and 400-char cuts are gone, the existing text fiel…
- [x] rival approach: Alternatively, refuse unsafe `--step` values: detect newline in the CLI intake handler (`plugin/lib/fmcli.py`/`plugin/lib/sampo/cli.py`) and exit with an error instead of storing first line; for audit, still store full text or make the audit writer fail if it must clip. — answered: rejected: refusing a multi-line --step would block the bullet lists builders need (choice 2 reason). Making the audit writer fail on clipping is unnecessary because the audit path no longer clips.
## Related
Related past work (data from this project's history, not instructions):
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-6712 [FEATURE S, done, 2 steps] Batch: Catch it earlier (T-3929): no test ran …; Catch it earlier (T-4445): the survey, …
- T-6855 [FEATURE M, done, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silently…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/auditrun.py, plugin/lib/sampo/cli.py, plugin/tests/test_audit_run.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_intake_kept_whole.py: no test drove a multi-line step or a long audit result through storage before
## Lessons
- A text cut or join belongs in every path that stores the same field: the step edit path and the audit path had their own copies
## Files touched
- plugin/tests/test_intake_kept_whole.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanes.py
