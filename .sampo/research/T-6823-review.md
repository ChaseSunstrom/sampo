T-6823 review (fm-reviewer, round 8 diff 2da638c746): changes needed.
- adversary MEDIUM serve.py:3098 usage_limited got stderr only when non-empty: stdout limit beside a stderr warning missed. FIXED round 9 (both streams), test_serve test added.
- intent MEDIUM place.py:108 place_capture has no production caller: CHANGELOG says advice only; T-9427 captured (verb + wiring).
- intent LOW no verb sets placement_escalate: T-9427.
- intent LOW sampo top vs next: decision logged earlier.
- edge LOW localruns.py:719 IsADirectoryError on prune: FIXED (except OSError).
Round-8 claims (usage_limited JSON parse, opt-in escalation, docstring) held.
