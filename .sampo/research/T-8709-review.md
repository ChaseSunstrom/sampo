Reviewer pass on T-8709 (sampo:fm-reviewer), lenses intent, adversary, edge. Verdict: changes needed.

adversary
- HIGH lanes.py removal: ignored files written after the last check are deleted by git worktree remove (no --force refuses only untracked and modified). Window = the shed step and the gap to remove. Filed as T-9944 (not fixed in this round: needs a design choice).
- MEDIUM lanes.py archive: update-ref had no old-value guard, so a second archive replaced the first commit. FIXED: archive chains onto the existing ref and update-ref checks the old value. Test: MergedStaleEdits.test_a_second_archive_keeps_the_first_commit.
- MEDIUM lanes.py secret check: name only. FIXED: content scan (sampo secrets.scan_text) on each candidate; larger than 2 MB or unreadable keeps the refusal. Test: MergedStaleEdits.test_a_key_under_an_innocent_name_still_refuses.
- LOW: process check reads working directories only; a process holding a leftover open elsewhere passes. Filed as T-9945.

intent
- MEDIUM train.py sweep: a merged, open, closable task with stale edits is closed by close_landed, then archived. Judgment: intended (the close comes first; the not-done refusal is in remove). Recorded as a decision.
- LOW docs/map/ops-1.md hunk serves no plan step: kept (criterion 3 greps the T-8709 mention in both files).

edge
- LOW: check-ignore, rev-parse, merge-base, cat-file per ignored build-named line: cost grows with the count of ignored build folders. Filed as T-9945.

Not checked by the reviewer: ignored files inside untracked directories under status --ignored=matching; no tests run by the reviewer.
