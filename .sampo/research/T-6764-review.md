Reviewer (sampo:fm-reviewer) pass on T-6764, intent + adversary. Verdict: changes needed.

intent:
- HIGH cli.py:10013: T-4879 slot-time deadline and retry-after-load, T-4962 rebase-or-drop sweep, builder hold absent. Decided: out of the brief criteria, recorded as gaps.
- MEDIUM lanes.py:9404: guard park without tip=. Fixed (test a_guard_refused_merge_records_the_tip_it_judged, red before, green after).
- MEDIUM test_check_paths.py:316: T-4879 tested via run.estimate only. Captured T-9925.
- LOW lanes.py:2481: 24 h orphan age vs 5-day text. Decided: 24 h is a superset.
- LOW lanes.py:2519-2548: docstring says red or running checks are named apart; the gate skips them. Not fixed; wording only.

adversary:
- LOW train.py:4362: publish grant stays on brief after a non-pushing final ship. Captured (appended to T-6136).
- Destructive sinks cleared: pilotsig.py, release.py:721, 2008, 2337, test_check_paths.py:336.

edge: not completed by the reviewer.
