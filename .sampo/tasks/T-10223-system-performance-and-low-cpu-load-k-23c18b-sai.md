---
id: T-10223
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T22:30:19Z
updated: 2026-12-03T18:36:12Z
asked: derived
trigger: discovered
group: recurring user feedback, no cause linked
---
# System performance and low CPU load (K-23C18B, said 3x)
## Raw request
> system performance and low CPU load (K-23C18B, said 3x)
> CONTEXT: K-23C18B reported again on 2026-11-07T03:18:05Z: said again and again within 7 days with no task linked; the earlier cause was wrong or incomplete
## Interpretation
Reading 1 (chosen): K-23C18B is the user asking, three times, for good system performance at a low CPU load and for a live check of the machine's load before a fix is called done. The real surface (sampo cpu show, read twice on 2026-12-03) reads 93 to 97 percent of 16 cores against the 10 percent goal, and its own breakdown cannot be trusted: the kinds add up to about 26 to 29 cores while the cgroup total is 15 (tests alone read 16.58 cores against a 14.84 total), so the cause the earlier fixes chased could not be read off it. The slice nobody owns is the meter's attribution; the cap, the slot admission and the rollup are owned by siblings (T-10225 app cap, T-10238 and T-9174 slot admission, T-8349 and T-7075 the cpu-per-lane rollup, parked behind a lease). Reading 2 (ruled out): raise the CPU, from the 2026-11-07 steer about 50 percent and lower; the concern is named low CPU load and the target is 10 percent, so more load is not the ask.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a sampled window with a live parent chain whose children and grandchildren are reaped mid-window gives kinds whose sum plus unsampled equals the cgroup's cores, never past it by more than one clock tick — verify with `python3 -m unittest plugin.tests.test_cpu.Meter.test_the_kinds_never_sum_past_the_cgroup_cores`
- [ ] the existing cpu meter, cap, app and goal tests still pass — verify with `python3 plugin/tests/run.py test_cpu test_cpu_idle test_guard_cpu`
## Non-goals
## Approach (options → choice → why)
Option 1: reproduce the overcount in plugin/tests/test_cpu.py with a fake /proc (a live parent chain run.py to python to git where children are seen then reaped, and grandchildren reaped under a seen-then-reaped parent), find which term of cpu.sample double counts (the reaped-children ticks against the gone[] subtraction, or a descendant's cutime counted at both the child and its ancestor), fix it, and clamp the kinds to the cgroup total with the remainder shown as unsampled; likely outcome: sampo cpu show kinds sum to the measured cores, so the top cause is real and the siblings' fixes can be judged against it. Option 2: use-what-exists: scale every kind by cores over the kinds' sum at print time; likely outcome: sums look right but the shares can still be wrong and the double count hides. Option 3: do-less: only document that kinds can exceed the total; fails if the user keeps reading 29 cores of causes on a 15 core reading and files the concern a fourth time. Option 4: wait for T-10225, T-10238 and T-8349 and close this as covered; fails if the load stays at 90 percent plus with no trustworthy cause, since none of those three repairs the meter's attribution. Choice 1 (65%): a failing fake-proc test pins the defect first, and a fix at the source beats a display scale.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing test first in plugin/tests/test_cpu.py class Meter (test_the_kinds_never_sum_past_the_cgroup_cores): a fake proc where a live run.py parent has a python child seen then reaped, that child had reaped git grandchildren, and a long-lived parent keeps reaping short children; assert sum(kinds) + unsampled == cores within one tick and see it red; record the live reading first (sampo cpu show twice, kinds sum against cores) in the task log  <- CURRENT
2. [ ] Find the double counted term in plugin/lib/sampo/cpu.py sample(): compare each kind's delta against the cgroup usage delta on the fixture, fix the attribution at the source (reaped ticks, gone subtraction, descendants' cutime), and keep the unsampled remainder non-negative
3. [ ] Run the cpu tests, then sampo cpu show twice on the loaded machine and record that the kinds now sum to within about 10 percent of the measured cores, and name the top kind in the close note; capture any further cause the true reading shows (not inline)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 -m unittest plugin.tests.test_cpu.Meter.test_the_kinds_never_sum_past_the_cgroup_cores` → ✗ exit 1 · run.py: no test matches test_cpu.Meter.test_the_kinds_never_sum_past_the_cgroup_cores [ran] [world c30dcdb9a4] (2026-12-03T18:36:12Z)
## Log
- 2026-12-02T22:30:19Z created
## Follow-ups captured
