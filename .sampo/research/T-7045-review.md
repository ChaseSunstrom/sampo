T-7045 review (sampo:fm-reviewer, round 1), verified findings and disposition

intent MEDIUM py.py control_reexec: SAMPO_LANE_CHILD early return skipped the pin for inherited envs. FIXED: env gate removed; the gate is now "bin's repo .git is a file (lane worktree) -> skip". Test: test_a_lane_variable_in_the_environment_still_takes_the_pin, test_an_inherited_lane_variable_does_not_stop_a_hand_over.
intent LOW control.py ledger row written after pin move, not atomic. FIXED with _move: a failed row says the pin moved and the row was not written.
intent LOW test_control guard variable name wrong (SAMPO_CONTROL_CHILD). FIXED: SAMPO_LANE_CHILD.
intent LOW test_control docstring listed hook as a verb. FIXED.
adversary LOW py.py fail-open silent. FIXED: the reason is printed to stderr. Test: test_a_failed_hand_over_says_why_and_runs_head.
edge MEDIUM promote of the pinned sha returned before export, so a missing export could not be repaired. FIXED: export runs first; the ledger row is written only on change. Test: test_promoting_the_pinned_commit_again_repairs_a_lost_export_without_a_row.
edge MEDIUM ControlNoGit inherited SAMPO_LANE_CHILD. FIXED by the gate change above (no env dependence).
perf LOW NUMBERS line empty. Recorded as none: the pin path is one lstat and returns when no pin exists; no git call (ControlNoGit).
Captured, not fixed here: pin read-modify-write has no lock (two concurrent promotes can lose one update); git calls in control.py have no timeout.
