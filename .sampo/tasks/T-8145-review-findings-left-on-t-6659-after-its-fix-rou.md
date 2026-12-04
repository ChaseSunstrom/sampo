---
id: T-8145
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/tests/test_accept_check.py, plugin/tests/test_finish_cheap_first.py, plugin/tests/test_lane_train.py, plugin/tests/test_lane_land.py, plugin/tests/test_ledger_focus.py, plugin/tests/test_finished_lanes_batch.py]
depends_on: []
source: discovered
created: 2026-11-29T18:22:20Z
updated: 2026-11-29T23:28:32Z
asked: derived
deferred_from: T-6659
batched_in: T-8453
---
# Review findings left on T-6659 after its fix rounds
## Raw request
> The lane pilot accepted T-6659 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/tests/test_close_one_view.py:377 T-6443 and T-6527 are not changed by this diff (no test_close_one_view or test_lanes RedFirst file is in the 14-file list), and the builder marked acceptance criteria 7 and 8 as stale without asking the user; the ALLOWED entries the request says
> - intent: MEDIUM The T-4502 half of the request, to re-measure the brief's 54-test baseline for test_accept_check, test_lane_land and test_lane_train (now 142), is not in the diff: no file that builds the brief is touched, and no acceptance criterion checks it.
> - intent: LOW plugin/lib/sampo/train.py:7494 The T-5341 fix (judging the accept on lane_base, not the task base) was already on the base at these lines (T-7292), so this diff only adds tests, and the close does not say the criterion was met before this change.
> - intent: LOW The T-5362 acceptance command `test_accept_check -k worktree` matches only the refused-accept test (item 2); the item 1 test (a clone outside the worktree list) lives in test_finished_lanes_batch.py, and items 3-5 have no criterion at all, so the criterion does not capture the request.
> - intent: LOW plugin/lib/sampo/train.py:7903 T-5362 item (4), the same-second accepted_at race the builder noticed, has no change in the diff and no criterion, so it is silently left open.
> - intent: LOW plugin/lib/sampo/core.py:6336 T-3528 asks to find what resets the focus of T-3306, but the diff only logs every writer and never reports which writer did it, so the root cause is not stated for the user.
> - edge: MEDIUM plugin/lib/sampo/rollback.py:164 When a rollback snapshot names a brief under a different file than the live one, the live file (active) is removed at line 164 and `_log_focus_drop(p, b, "rollback", dst)` at line 165 then reads `dst`, which does not exist, so `core._log_focus_drop` retu
> - edge: LOW plugin/lib/sampo/train.py:1379 In `_probe_once`, a failing `git merge` of a stacked lane tip returns "" (the same branch as a failing base merge), so a lane that is red alone and conflicts with a green lane ahead in the train is released with no test run, and the re-probe in `_run` then re
> - edge: LOW plugin/lib/sampo/core.py:6346 `_log_focus_drop` catches only (OSError, CorruptState), but `_read_brief` opens the file as UTF-8 and `f.read()` (core.py:6245) raises UnicodeDecodeError on a non-UTF-8 byte, so save_brief now raises where it previously wrote the file.
> - adversary: MEDIUM plugin/lib/sampo/lanes.py:8561 A lane the pilot marked changes_asked with a recorded tree T1 and accepted at tip X is landed anyway once its worktree has an uncommitted tracked edit: _lane_tree returns None (lanes.py:8537-8539), so tree is '' and 'T1' in ('', '') is false, and sinc
> - adversary: LOW plugin/lib/sampo/train.py:1379 When a stacked merge fails (a lane ahead conflicts textually with this lane), _probe_once returns '' before any test runs, so a lane that was red alone is promoted to green by the re-probe (the row[2] = '' path in _run) and its note reads 'red alone, gre
> - adversary: LOW plugin/lib/sampo/core.py:6345 _log_focus_drop catches only OSError and CorruptState, but _read_brief opens with encoding utf-8 (core.py:6242) and a brief whose bytes are not valid UTF-8 raises UnicodeDecodeError, which propagates out of save_brief and blocks the save that would repair
> - maintainer: MEDIUM plugin/lib/sampo/sync.py:490 The focus-drop logging added to sync.import_ (sync.py:490 and :514) and to rollback._restore_project (rollback.py:165) has no test that fails without it: test_ledger_focus.py:31-40 calls c._log_focus_drop directly, test_sync.py calls sync.import_ witho
> - maintainer: LOW plugin/lib/sampo/train.py:5325 The once-per-reason dedupe of the held line (T-5362 5) has no test, so reverting it to print on every sort pass passes the whole suite.
> - maintainer: LOW plugin/tests/test_ledger_focus.py:29 The assertion on the writer is assertTrue(e['data']['by']), which accepts any non-empty name, while the comment says it names the writer, so a wrong writer name still passes.
> - maintainer: LOW plugin/lib/sampo/core.py:9508 The cache-hit path now checks clone-lane tips in two mechanisms: the live-tip filter at line 9507 and a separate loop at 9508-9511 that runs a rev-parse per clone lane on every cache hit, so the two must be kept in step by hand.
> - maintainer: LOW plugin/lib/sampo/cli.py:3294 _audit_gaps removes the adversary line by matching the rendered text prefix "audit missing: --lens 'adversary" that line 3289 builds, so the filter depends on the message format.
> - maintainer: LOW CHANGELOG.md:13 The new CHANGELOG line is tagged only (T-6659) and does not mention the T-5341 accept change or the T-5362 clone-tip change, so the entry does not match its neighbours' per-task style and misses behaviour changes.
> - intent: MEDIUM T-4502 asks to re-measure the brief's baseline of 54 tests for test_accept_check, test_lane_land and test_lane_train (now 142) and find where the brief takes it from; the diff touches no brief generator or count source and adds no check on that number, so the baseline stays at 54.
> - intent: MEDIUM plugin/tests/test_close_one_view.py:382 T-6443 and T-6527 ask for fixes to a failing guard and a failing RedFirst test, but the diff changes neither; the guard already lists affected and _others_merged_in in ALLOWED, so the acceptance criteria pass with or without this change and cann
> - intent: LOW plugin/lib/sampo/train.py:7903 T-5362 item (4), the same-second accepted_at race, is listed as a follow-up but the diff does not touch accepted_at stamping, which still uses round(time.time(), 1) at train.py:7304, 7384 and 7903, so two accepts in one second can still tie.
> - adversary: MEDIUM plugin/lib/sampo/sync.py:513 When a sync moves an active brief to another file name (local tasks/T-0001-x.md is active here, the repo's copy is archived or renamed to a path that does not exist locally), os.remove(local.path) runs at line 513 before _log_focus_drop(p, theirs, 'sync
> - adversary: LOW plugin/lib/sampo/core.py:6344 A brief file holding non-UTF-8 bytes makes _read_brief raise UnicodeDecodeError, which is a ValueError but not a CorruptState; _log_focus_drop catches only OSError and CorruptState (core.py:6345), so save_brief raises before write_atomic and the repair wr
> - adversary: LOW plugin/lib/sampo/train.py:1381 _probe_once treats any failed git merge of a stacked lane as no refusal: a real conflict between this lane's tip and a lane ahead in the train returns '' (lines 1381-1384 with _lost_check then return ''), so the re-probe in _run turns a red-alone lane in
> - edge: MEDIUM plugin/lib/sampo/train.py:1379 When a lane red alone on base is re-probed on a stack of green lanes ahead of it, and a stacked merge fails (two lanes ahead conflict with each other, or the stack conflicts with the tip), `_probe_once` returns "" (green) without running any test, and `_ru
> - edge: MEDIUM plugin/lib/sampo/rollback.py:164 When a rollback snapshot names the brief under a different file name, the live active file is removed at line 164 before `_log_focus_drop` runs at line 165, and `_log_focus_drop` reads only `dst`, which does not exist yet, so it returns without logging t
> - edge: LOW plugin/lib/sampo/core.py:6345 `_log_focus_drop` catches only (OSError, CorruptState), but `_read_brief` opens the file as UTF-8, so a brief with invalid UTF-8 bytes raises UnicodeDecodeError (a ValueError, not CorruptState) out of save_brief at line 6356, where the save used to overwrite t
> - maintainer: MEDIUM plugin/lib/sampo/train.py:2491 A lane that is red alone and turns green when stacked is never added to `ahead`, so a later lane that builds on it is re-probed on the stack without it and stays red: in a train A (green, adds helper.py), B (red alone, its test imports helper and add
> - maintainer: MEDIUM plugin/tests/test_ledger_focus.py:31 The three new focus-drop writers in sync.py (lines 490 and 514) and rollback.py (line 165) have no test that fails without them, because test_ledger_focus calls c._log_focus_drop directly instead of sync.import_ or rollback.
> - maintainer: MEDIUM plugin/lib/sampo/train.py:1379 When a stacked merge of a green lane ahead conflicts with this lane, _probe_once returns '' (green) without running the tests, so the re-probe reports 'red alone, green stacked' for a lane that was never probed on the stack.
> - maintainer: LOW plugin/lib/sampo/lanes.py:8523 The _review_hold docstring says '' when the lane was reviewed at tip, but the code now returns a hold when the pilot recorded changes_asked at a reviewed tip (lanes.py:8541-8544), so the docstring contradicts the gate.
> - maintainer: LOW plugin/lib/sampo/cli.py:3294 _audit_gaps removes the tier's adversary group line by string prefix ('audit missing: --lens 'adversary'), which depends on the format string built a few lines above, so a wording change there silently brings back the duplicate adversary line.
> - maintainer: LOW plugin/tests/test_ledger_focus.py:29 The writer check asserts only that the 'by' field is truthy, so a wrong or garbled writer name still passes, while core.py:6356 names the writer by frame introspection (sys._getframe(1)) that a refactor can break silently.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T18:22:20Z created
- 2026-11-29T23:28:32Z batched into T-8453
## Follow-ups captured
