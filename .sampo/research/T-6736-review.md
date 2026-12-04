# T-6736 reviewer pass (round 2 tree, before round 3)
Verdict: changes needed. One MEDIUM (busy end drops a request landing at the clear).
- intent: ok. LOW: FOREMAN_ names accepted for DOCKER, SPAWN_TABLE, LEAD_SID (decided); LOW: CHANGELOG line (kept).
- adversary: MEDIUM train.py _clear_marker re-read after a busy end: FIXED 8bac50f825 (test-first). LOW unlocked clear when lock unusable: kept as designed.
- edge: LOW busy end with no again never settled the grant: FIXED 8bac50f825.
- operator: ok. Cost of a busy try (30 s x 3): T-7699.
- maintainer: LOW lint misses computed reads (T-7697); LOW restore writes a SAMPO_ name (T-7696); LOW lock message labelled as grant (FIXED 8bac50f825); LOW run_child duplicate JSON (T-7699).
