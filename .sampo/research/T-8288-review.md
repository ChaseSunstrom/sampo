# T-8288 review pass (sampo:fm-reviewer, partial)

Verdict: approve with nits. Not cleared: the adversary destructive-sink list (control.py:63,70,75,96 and louhi.py, none in this diff), and the edge lens. No tests were run in the review pass.

- intent: T-7788 met (DRIVE_LANE_STATUSES passes done, blocked, planned, deferred, captured; finished_lanes drops only dropped). Finding: duplicate "briefed past" line for --why over both caps (lanes.py:7834). FIXED with test_why_past_both_bars_prints_one_briefed_past_line.
- adversary: leads only. control_reexec falls back to HEAD on untrusted (safe by design). _headless_spawn leaves its fix window to expire (decided: the detached session is the only holder of the token; the record holds a digest only). The destructive sinks listed are pre-existing lines, not in this diff.
- edge: not checked by the reviewer. Checked by the lead: fix_window_holds returns False on unreadable, non-dict, bad-expiry, wrong-lane or wrong-task records, and on an expired window.
- operator: trusted_exec_tree costs 3.26 ms per call (717 files), 0.004 ms for the old single-file check; runs only on pinned control verbs. Accepted.
- maintainer: tests exist for all seven criteria. Reviewer missed the T-7069 and T-7070 tests; they are in test_control (promote_guard, pin_lib_tree) and pass.
