---
id: T-10225
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T22:30:28Z
updated: 2026-12-03T18:30:34Z
asked: derived
trigger: discovered
group: recurring user feedback, no cause linked
---
# Limiting CPU usage (K-BAAC25, said 7x)
## Raw request
> limiting CPU usage (K-BAAC25, said 7x)
> CONTEXT: K-BAAC25 reported again on 2026-11-12T02:29:03Z: said again and again within 7 days with no task linked; the earlier cause was wrong or incomplete
## Interpretation
Reading 1 (chosen): the user has asked 7 times to limit Sampo's CPU so the PC stays usable (cap at 50%, 30%, game choppy, why is the CPU pegged). The cap already exists in two halves that do not meet: the in-repo `sampo cpu when` (T-8475, plugin/lib/sampo/cpu.py) is tested but is not what runs, has no rules, and only sets CPUQuota plus idle weight; the watcher service that actually runs is a lead-side script outside the repo that also holds every capped thread to half the physical cores (the fix for the app's render thread waiting behind capped bursts: a quota alone limits the average, not latency) and keeps its own rules file. So `sampo cpu show` says 'limit: none' and `sampo cpu when list` says 'no rules' while a cap is configured elsewhere, and a headless or plugin run on another machine gets none of the latency fix. The earlier cause (no cap feature) was wrong or incomplete: the feature exists but is split, unobservable and missing its key mechanism. Fix: bring the missing mechanism (thread pinning with give-back) and the visibility (rules import, show line) into the repo's cpu.py. Reading 2 (ruled out): force a permanent default cap on every session. The standing direction is that Sampo may use the whole CPU when no game runs (T-3284), so an always-on cap would slow every task; the cap stays tied to a named app, with `when off` as the override.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a rule with pin 'auto' makes app_tick hold every thread of each capped unit to the upper half of the physical cores (SMT siblings together) and gives each thread its prior affinity back on lift, with cgroup writes and sched_setaffinity faked in the test — verify with `python3 -m pytest -q plugin/tests/test_cpu.py -k app_pin`
- [ ] `sampo cpu when list` and the `sampo cpu show` text print one 'app cap:' line naming each rule, whether its app is running, and the units now capped (or 'no rules'), and the rules the legacy rules file holds (path overridable by an env var for tests) appear without retyping — verify with `python3 -m pytest -q plugin/tests/test_cpu.py -k app_status`
- [ ] the existing cap, grace, lift, unlimited and watcher tests still pass — verify with `python3 -m pytest -q plugin/tests/test_cpu.py plugin/tests/test_cpu_idle.py plugin/tests/test_guard_cpu.py`
## Non-goals
## Approach (options → choice → why)
Option 1: port the pinning into cpu.py: app_tick sets CPUQuota, idle weight and a cpu-set (sched_setaffinity on every thread of a capped unit to the upper half of the physical cores with their SMT siblings, or a rule's own list), records the prior affinity, and gives it back on lift; `when list` and `sampo cpu show` read the rules (with a one-time import of the legacy rules file) and print an 'app cap' line; likely outcome: the repo owns the whole mechanism, headless runs get it, and the live service can later be switched to `sampo cpu watch` by one command. Option 2: use-what-exists: keep the lead-side script as the only owner and just document it; likely outcome: the user keeps seeing 'no limit' in `sampo cpu show`, and nothing is tested or portable, so the 8th ask follows. Option 3: do-less: only add the `app cap` status line; fails if: the render-thread latency (43% wait with a quota alone, 1% with idle plus pin, measured by the lead) is still unfixed in the repo version, so a switch to it would bring the choppy game back. Option 4: cap sessions always at a fixed percent through sampo.conf; fails if: it slows every task when no game runs and contradicts the standing 'use as much CPU as you want' direction (T-3284). Choice 1 (80%): it closes the gap with the smallest new surface (one file plus tests), keeps the cap tied to an app, and makes the state visible; the live service swap stays a separate step the lead does after trunk has it.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first in plugin/tests/test_cpu.py (class App): app_pin (pin auto picks the upper half cores with siblings from a fake /sys topology, applies per thread via a faked sched_setaffinity, restores on lift and on unlimited) and app_status (when list and show print the app cap line; legacy rules file read via an env var path)  <- CURRENT
2. [ ] Port the pinning into plugin/lib/sampo/cpu.py: a pin field on a rule ('auto' default or a cpu list), cpu_list/online/pin helpers, per-thread affinity set in app_tick beside CPUQuota and the idle weight, prior affinity kept in the applied record and restored by _lift_one
3. [ ] Add the status: `sampo cpu when list` and the show text print the app cap line; read the legacy rules file (name, match, cpu_pct, weight, pin) when state/cpu.json holds no rules; update the module docstring
4. [ ] Run plugin/tests/test_cpu.py, test_cpu_idle.py and test_guard_cpu.py; record the three criteria as evidence and finish; note in the close that the live watcher service still runs the lead-side script and the switch to `sampo cpu watch` is a follow-up
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 -m pytest -q plugin/tests/test_cpu.py -k app_pin` → ✗ exit 5 · 22 deselected in 0.39s [ran] [world c30dcdb9a4] (2026-12-03T18:30:34Z)
- (ac 2) `python3 -m pytest -q plugin/tests/test_cpu.py -k app_status` → ✗ exit 5 · 22 deselected in 0.13s [ran] [world c30dcdb9a4] (2026-12-03T18:30:34Z)
## Log
- 2026-12-02T22:30:28Z created
## Follow-ups captured
