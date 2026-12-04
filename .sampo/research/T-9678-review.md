# T-9678 review (sampo:fm-reviewer, first pass; verdict: changes needed)

intent: ok. The refusal and the hand-off match the request.

adversary:
- MEDIUM lanes.py _done_unmerged: a git fault reading the lane HEAD returned False before the kept-branch check. Fixed: a fault keeps the lane.
- MEDIUM test_pm_reopen squash case: fails because merge-tree conflict returns True without a cherry fallback. Fixed: cherry fallback on merge-tree conflict or no merge-tree; a tip holding a merge of its own keeps the lane.

edge:
- MEDIUM AC2 regression: a squash-landed done lane kept forever once main edits the same lines (merge-tree conflict). Fixed by the cherry fallback; regression test test_a_done_squash_landed_lane_is_removed_after_main_changes_the_same_lines added.

performance:
- LOW: NUMBERS line missing. Logged: none, one rev-parse and at most one merge-tree per done lane at removal.

other (fixed):
- _hand_to_land ran on a dirty lane: now skipped when git status is non-empty.
- cli.mutate LockTimeout in _hand_to_land would replace the refusal message: now caught and warned.

residual (not changed):
- _hand_to_land checkout failure is silent; the PolicyError still says "land the work" while the land does not list the lane.
- the tree check needs git >= 2.38; older git falls back to cherry.
