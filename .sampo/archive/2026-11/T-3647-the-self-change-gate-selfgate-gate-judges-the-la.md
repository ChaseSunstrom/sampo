---
id: T-3647
type: FIX
tier: M
status: done
priority: urgent
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/selfgate.py, plugin/tests/test_selfgate.py]
depends_on: []
source: discovered
created: 2026-11-07T11:16:16Z
updated: 2026-11-08T17:52:07Z
base: 509223c5aa8e2ed065a2cde80e671304482c41e4
base_tree: b64c0eadb800fa3f5dbc9023d53b4ebe77d5b8f3
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-07T11:17:47Z
plan0_scope: []
builder_returned: 2026-11-07T11:22:39Z
lane_stop: merged 2026-11-07T11:44:28Z
verified: strong
---
# The self-change gate (selfgate.gate) judges the lane's branch tip, not the lane merged…
## Raw request
> FIX!: the self-change gate (selfgate.gate) judges the lane's branch tip, not the lane merged onto the base: after a guard-tightening lane lands (T-3600, 2026-11-07 05:1x), every lane built before it looks like it loosens the guard ('base system, branch allow') and is held - all four of the 05:11 express train's lanes were held, and every queued lane would be. Judge base vs merge-tree(base, lane) (and its guard cases), falling back to the tip only on a conflict
## Interpretation
Reading 1 (chosen): gate judges base HEAD vs merge-tree(HEAD, lane), as the train lands it; tip only on conflict. Reading 2 (ruled out): rebase the lane first, because rebases are forbidden and the train merges.
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane built before a stricter guard is not held; a real loosening still is — verify with `python3 plugin/tests/run.py test_selfgate`
## Non-goals
## Approach (options → choice → why)
1) merge-tree write-tree, pass tree id to _tree/_cases; likely outcome: tiny diff; fails if: tool too old. 2) use what exists: the lane train's own merge path as a scratch merge; likely outcome: heavy; fails if: it mutates refs. 3) do less: skip guard rows for lanes behind base; likely outcome: simplest; fails if: a loosening slips through. Choice 1 (90%): minimal, judges what lands.
## Risks and rollback
A real loosening must still hold: the merged tree carries the lane's changes; conflict falls back to the tip. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] test-first MergedJudgment tests, then gate judges the merged tree
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_selfgate` → exit 0 · Ran 41 tests in 3.9s (9 jobs, 16 at a time; slowest: MergedJudgment 1s, GateEndToEnd 0s, WhichDiffsAreTimed 0s) / OK [ran] [tree 4befe705a27a] [world 2f1906870a] (2026-11-07T11:20:39Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree c02a81d3d617] (2026-11-07T17:00:41Z)
- `python3 plugin/tests/run.py test_selfgate` → ✗ exit 1 · ^^^^^^^^^^^^^^^^ / AttributeError: module 'sampo.core' has no attribute 'load_factor' (start tree + this task's tests) [ran] [tree c02a81d3d617] [world 2f1906870a] (2026-11-07T17:00:49Z)
- `python3 plugin/tests/run.py test_selfgate` → exit 0 · Ran 41 tests in 1.3s (9 jobs, 16 at a time; slowest: MergedJudgment 1s, GateEndToEnd 0s, BaseCache 0s) / OK [ran] [tree c02a81d3d617] [world 2f1906870a] (2026-11-07T17:00:49Z)
- (ac 1) `python3 plugin/tests/run.py test_selfgate` → exit 0 · reused: the same command passed on this tree and world at 2026-11-07T17:00:49Z [ran] [tree c02a81d3d617] [world 2f1906870a] (2026-11-07T17:00:55Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree c02a81d3d617] (2026-11-07T17:00:55Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree c02a81d3d617] (2026-11-07T17:00:55Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree c02a81d3d617] (2026-11-07T17:00:55Z)
## Log
- 2026-11-07T11:16:16Z created
- 2026-11-07T11:17:33Z planned: it has criteria and steps
- 2026-11-07T11:17:34Z set approved=True
- 2026-11-07T11:17:47Z focused
- 2026-11-07T11:17:47Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-07T11:44:28Z merged worktree-agent-a32a920f3be3bcc08 in merge train
- 2026-11-07T17:00:41Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/selfgate.py', 'plugin/tests/test_selfgate.py']
- 2026-11-07T17:00:41Z scope: widened at merge to the reviewed lane's own diff (236c5ed49), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T17:01:05Z done
- 2026-11-07T17:01:10Z committed 7f9cfb037 (1 file)
- 2026-11-08T17:52:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a32a920f3be3bcc08
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3474 [PERFORMANCE M, done, 1 steps] Sampo lane train spends gate runs on lanes it could have known were unmergeable: run git… — lesson: A check that costs a full suite…
- T-3596 [FEATURE M, active, 1 steps] PERFORMANCE merge latency (user 2026-11-06 21:40: why is merging still so slow): a…
- T-2598 [FIX M, done, 4 steps] fm release's push lands on a main that fm ship fed by cherry-pick: a conflicting merge falls back to a merge commit of the release tree plu…
- decision 2026-10-31: [reverses: a later Mission's lane waits only for earlier-Mission lanes launched before it] Mission-order merging, revised: lanes that are ready merg…
- similar finished tasks took 1–4 steps
## Measurements
05:11 express train: 4 of 4 lanes held by the gate for lacking T-3600; with the merged-tree judgment a pre-tightening lane passes and a real loosening is still held (test_selfgate.MergedJudgment)
## Why not caught
the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
## Lessons
- Judge what lands, not the tip: a gate that compares a branch tip with a moved base blames the lane for every change the base gained since the fork.
## Files touched
- plugin/tests/test_selfgate.py
- plugin/lib/sampo/selfgate.py
- CHANGELOG.md
