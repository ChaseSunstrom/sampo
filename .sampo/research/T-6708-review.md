T-6708 review (sampo:fm-reviewer, intent + adversary + edge), first pass, before the fixes below.

intent
- HIGH: AC3 said "not named ready" but test_split asserts next names the parent. Fixed: AC3 amended to the T-3954 contract (next names it, the land closes it), recorded as a decision.
- MEDIUM: the land-close half of T-4047 is not ported. Captured as T-10143.
- LOW: MASTER.md:310 cut to fit 160 chars (dropped "[PACK]" and "and validator"); the full entry stays in docs/map/files-lib-4.md. Accepted.

adversary
- LOW (PLAUSIBLE): plugin/lib/sampo/py.py:261 heal path, tmp = full + ".heal.tmp" with no containment check on the git ls-tree path. Pre-existing, outside the batch. Captured as T-10153.
- Destructive sinks cleared: doctor.py:2300, lanepilot.py:2185, release.py:2337, models.py, pilotsig.py (killsafe refuses non-int or unowned pids).

edge
- MEDIUM (PLAUSIBLE): a planned L task whose depends_on are all done was named "parent ready" with no work behind it. Fixed: ready_parents counts split children only.

acceptance
- AC1, AC2, AC4: met (tests run green, see evidence).
- AC3: shard room ownership met (selfcheck.py map_room); parent-ready met after the port.
