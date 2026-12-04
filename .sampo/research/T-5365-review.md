Review of T-5365 (sampo:fm-reviewer, one pass, read-only). Verdict before fixes: changes needed.
intent HIGH: the landed-pass subtraction ran only when the suite was in need; a later gate (lint) blaming the left-out lane left its reach in the suite's green claim. FIXED: guard now suite-in-last with unknown/unrun; regression test test_a_lane_left_out_by_a_later_gate_claims_no_reach_as_green_either.
edge MEDIUM: reach() returned an empty set on exception, so a left-out lane's reach was never dropped. FIXED: unreached set, the landed pass then claims no affected module (code path read, not run: no fixture makes cli.affected raise).
intent MEDIUM: the confirm falls back to the whole affected set when no red name remains on the landed tree (train.py form() None). KEPT: pre-existing T-3602 behaviour, out of this change.
intent MEDIUM: no before/after numbers on a live train. Recorded as fixture numbers (gate runs 3 -> 2); not measured on train 7.
intent MEDIUM: a lane needing a left-out lane lands red until the post-merge verify reverts it. ACCEPTED: the chosen approach (choice 1 in the brief), documented in the Minutes line and docs/map.
adversary: ok (no destructive sink in the diff).
