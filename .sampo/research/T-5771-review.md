Review of T-5771 (commit 5fef4c106, the no-lead drill merged onto main), one sampo:fm-reviewer pass.

lens: adversary
- HIGH plugin/lib/sampo/drill.py:468 os.killpg reaches only the sampo run child's group; the Claude session (serve.py start_new_session=True) survives the 150-minute deadline. Filed as T-7460 (sibling runners share the pattern).
- LOW drill.py:255 os.unlink on keys from `saved` (pre-existing scripted-day drill code, not this change): not in this change; not traced further.
- cleared: drill.py:120 rmtree in the fixture (test-only).

lens: edge
- MEDIUM drill.py stage-exit stop recorded unconditionally; a child refusal plus the parent's run point files two tasks for one gap. FIXED: a stage's exit stop is skipped when the child recorded its own; test_no_lead_a_stage_that_exits_nonzero_after_its_own_stop_files_one_task.
- MEDIUM drill.py:410 ledger_tail(p, 400) forgets no_lead_land. CLEARED: the call passes kinds=, so core.ledger_tail filters by kind in the bytes (_tail_rows with rx); the 400 counts only matching events.
- LOW drill.py child_stops reads the whole ledger. Filed as T-7461.
- LOW drill.py dedupe key covers the whole normalized reason (PLAUSIBLE). Filed as T-7461.

lens: intent
- MEDIUM drill.py no_lead --task accepts any tier and any status. FIXED: an explicit id must be an open S task, else refused with the note "not an open S task", nothing runs; test_no_lead_an_explicit_task_that_is_not_an_open_s_task_is_refused.
- Note: the criterion's tests stub the runner, so they check the recorded state, not the rendered sampo status count. Accepted: the status count is covered by the status-line tests in test_drill (15 green).

Verdict: changes made for the two MEDIUM items; HIGH and LOW captured as tasks.
