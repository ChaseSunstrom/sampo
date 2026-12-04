T-7026 review pass (sampo:fm-reviewer), verdict: changes needed.
intent: MEDIUM site/build.py trailing listed any n>=1 class not matched (2 builds at 100% named as trailing). Fixed: trailing = not matched and pooled rate < 1; test added.
edge: MEDIUM cost.py landed read ledger_tail(50000) while Claude outs read whole ledger. Fixed: ledger_events(lane_landed).
adversary: no new untrusted-input path or destructive sink found.
acceptance: stats export (T-5385) already on trunk in 3b633e31ed, not in this lane diff.
nit: test_local_shadow WatchProbe passed string "P" as project. Fixed: real Project.
Not checked by reviewer: tests (read-only), screenshots.
