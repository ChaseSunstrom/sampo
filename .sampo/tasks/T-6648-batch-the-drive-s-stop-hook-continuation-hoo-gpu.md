---
id: T-6648
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/examgrade.py, plugin/lib/sampo/night.py, plugin/hooks/hooks.json, plugin/tests/test_hooks_subagent.py, plugin/tests/test_cpu_idle.py, plugin/tests/test_exam.py, plugin/tests/test_night.py]
depends_on: []
source: user
created: 2026-11-26T01:50:03Z
updated: 2026-12-02T16:34:37Z
asked: derived
batch: [T-3443, T-3494, T-3495, T-3523, T-5750, T-6004, T-6484, T-6485]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_cpu_idle.py -q, python3 -m pytest plugin/tests/test_exam.py -q, python3 -m pytest plugin/tests/test_hooks_subagent.py -q]
rival_at: 2026-12-02T11:17:51Z
rival_split: true
---
# Batch: The drive's Stop-hook continuation (hoo…; GPU-idle sensor (T-3487's unbuilt half)…; T-3484's exam loop holds the…
## Raw request
> T-3443: FEATURE: the drive's Stop-hook continuation (hooks._drive) runs Kalevala rounds when towers are open and not halted, as night already does (night._kalevala_rounds); T-3082's criterion 3 asked for both, its lane wired night only. After T-3163 (test_hooks.py) lands
> T-3494: GPU-idle sensor (T-3487's unbuilt half): when nvidia-smi shows the GPU under 10% for 10 minutes while a local-model bench or loop round is due, queue a round (T-3484's sampo exam loop); no nvidia-smi, no sensor
> T-3495: T-3484's exam loop holds the moons store lock for a whole round (its criterion said to skip while moons holds it, written before the recon); after T-3487 lands, rounds take T-3487's exam lock instead, so the loop runs beside sampo moons grow --keep and keeps the GPU busy
> T-3523: FEATURE: sampo kalevala in the README and on the site: what it does, the rounds and Väinämöinen's acts, with one real status example (23 commits in 5 days, mentioned once)
> T-5750: Add 'lane pilot --all' as a step of the sweep-lanes macro (plugin/macros/sweep-lanes.json) once T-5706 has landed
> T-6004: A finished brainstorm run (ideas.md written) with no grounded catalogue (research add) after 1 h never surfaces: brainstorm-20261122-113651's 536 ideas sat 2 h until the user asked. sampo next names it and the lane pilot or a night job grounds it; two runs that died with only status.json are reported with their error
> T-6484: FEATURE: auto-planner: sampo run plans inbox captures headless (template + Haiku expand into a planned S/M brief with scope, steps, criteria) when its runnable queue thins; 1585 captures are never planned today, so the runner starves while the inbox grows
> T-6485: FEATURE: runner research slot: sampo run gives one main-checkout slot to RESEARCH/brainstorm/genesis tasks (headless sampo ideas / brainstorm), whose slates go to intake → auto-planner → lanes, so the recursive brainstorm loop runs inside the runner; today run skips them (T-6409 takes only scoped S/M)
## Interpretation
Reading 1 (chosen): one batch plan for the four members that share the drive, exam and night path: T-3443 (the drive's Stop-hook continuation runs Kalevala rounds as night does: _drive at plugin/lib/sampo/hooks.py:9698 does not reach night._kalevala_rounds at night.py:625 today, so the wiring is new), T-3494 (a GPU-idle sensor queues an exam round; the nvidia-smi query exists at plugin/lib/sampo/live.py:112 but no sensor reads it to queue work, so the sensor is new), T-3495 (exam rounds take T-3487's exam lock; no exam lock is in examgrade.py or night.py at HEAD, so this member waits for T-3487 and is captured if it has not landed) and T-6004 (a finished brainstorm run with no grounded catalogue is grounded or reported by night). Reading 2 (ruled out): four separate tasks; ruled out because the drive and night would each need their own round adapter for the same night._kalevala_rounds at night.py:625 and its cap at night.py:27.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the drive's Stop-hook continuation runs a Kalevala round when towers are open and not halted, and does nothing when halted (T-3443) — verify with `python3 plugin/tests/run.py test_hooks_subagent`
- [ ] the GPU-idle sensor queues one exam round when nvidia-smi reports under 10% for 10 minutes, and no sensor when nvidia-smi is missing (T-3494) — verify with `python3 plugin/tests/run.py test_cpu_idle`
- [ ] exam rounds take the exam lock and leave the moons store lock free (T-3495) — verify with `python3 plugin/tests/run.py test_exam`
- [ ] a finished brainstorm run with ideas.md and no grounded catalogue after one hour is grounded or reported with its error (T-6004) — verify with `python3 plugin/tests/run.py test_night`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: _drive in plugin/lib/sampo/hooks.py:9698 calls night._kalevala_rounds (night.py:625) through one small adapter for the budget, the same cap night uses at night.py:27; the GPU sensor reads the nvidia-smi query at plugin/lib/sampo/live.py:112 and is a new function in plugin/lib/sampo/cpu.py; the exam round takes the exam lock T-3487 provides; likely outcome: one adapter in hooks.py and one sensor, with T-3495 landing only after T-3487; fails if: night's round loop reads night-only state (the night lock at night.py:32), so the drive path needs its own adapter for it. Option 2: do less: wire the drive only (T-3443) and capture T-3494, T-3495 and T-6004 as follow-ups, each with its criterion; likely outcome: one of four members closes here and three wait for their own tasks. Option 3: a new shared rounds module used by the drive, night and the exam loop; fails if: night and the drive take the exam lock differently, so the module would change every caller and the scope does not cover them. Choice 1 (60%): one adapter in hooks.py calls the rounds night runs, the sensor stands alone in cpu.py, and T-3495 waits for T-3487 when its lock is missing; checked: _drive at hooks.py:9698, _kalevala_rounds at night.py:625, the cap at night.py:27, the lock variable at night.py:32 and the nvidia-smi query at live.py:112; 60% because the round loop body of night.py was not read, only its state.
## Risks and rollback
_drive runs inside the Stop hook, so a round must stay under the night cap (night.py:27) and must never block the hook. The GPU sensor cannot be checked against real hardware here: its test feeds canned nvidia-smi output and the evidence says so. The exam lock is shared with the moons grow path, so the test must show the moons store lock is free while a round runs. Undo: revert the hook change and the sensor commit separately; night's own rounds are untouched.
## Execution prompt
## Steps
1. [ ] Red first: add one named test to each of plugin/tests/test_hooks_subagent.py, test_cpu_idle.py, test_exam.py and test_night.py for its member, using canned nvidia-smi output and a capped round time; run each module to confirm each new test fails  <- CURRENT
2. [ ] Wire the drive: _drive in plugin/lib/sampo/hooks.py:9698 calls night._kalevala_rounds (night.py:625) through one small budget adapter; run python3 plugin/tests/run.py test_hooks_subagent until it passes
3. [ ] Add the GPU-idle sensor in plugin/lib/sampo/cpu.py over the nvidia-smi query at plugin/lib/sampo/live.py:112, and the exam round in plugin/lib/sampo/examgrade.py; the exam round takes T-3487's exam lock, and if that lock has not landed, T-3495 is captured and only the sensor is finished; run python3 plugin/tests/run.py test_cpu_idle and python3 plugin/tests/run.py test_exam until they pass
4. [ ] Ground stale brainstorm runs in plugin/lib/sampo/night.py; run python3 plugin/tests/run.py test_night until it passes
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:03Z created
- 2026-11-29T11:56:15Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T11:56:23Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/examgrade.py, plugin/hooks/hooks.json, plugin/tests/test_cpu_idle.py, plugin/tests/test_hooks_subagent.py
- 2026-12-01T05:44:59Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/examgrade.py', 'plugin/hooks/hooks.json', 'plugin/tests/test_cpu_idle.py', 'plugin/tests/test_hooks_subagent.py', 'plugin/lib/sampo/night.py', 'plugin/tests/test_night.py']
- 2026-12-01T08:37:58Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/examgrade.py', 'plugin/lib/sampo/night.py', 'plugin/hooks/hooks.json', 'plugin/tests/test_hooks_subagent.py', 'plugin/tests/test_cpu_idle.py', 'plugin/tests/test_exam.py', 'plugin/tests/test_night.py']
- 2026-12-02T16:34:37Z planning pass: wrote dissent from one model call
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- The request is a batch of eight independent tickets, not one feature. The likeliest reading is that each is built separately, so a plan is checked ticket by ticket. Several are gated on other tickets: T-3443 on T-3163, T-3494 and T-3495 on T-3487, T-5750 on T-5706.
- T-3443 reads as one behaviour change. The Stop-hook continuation `hooks._drive` in `plugin/lib/sampo/hooks.py` should call the same round runner as `night._kalevala_rounds`, only when towers are open and not halted. The alternative reading is to move the round logic into a shared helper that both c…
- T-6484 and T-6485 read as one recursive loop. The research slot in `sampo run` feeds intake, intake feeds the auto-planner, and the planner feeds the lanes. The alternative reading is that they are two separate features sharing a queue-thinning trigger.
- T-6004 reads as a surfacing rule. A brainstorm run with `ideas.md` and no research catalogue after 1 h shows up in `sampo next`. Runs that have only `status.json` are reported with their error.
Approaches:
- For T-3443, extract the round-running body of `night._kalevala_rounds` into a function both `night` and `hooks._drive` call. The tower-open and halted checks stay in the caller. That keeps the two paths from drifting again, which is how T-3082 ended up night-only.
- For T-3494 and T-3495, build the sensor as a poll of `nvidia-smi --query-gpu=utilization.gpu` with a 10-minute window. It does nothing when the binary is missing. It enqueues a T-3484 exam round only if a bench or loop round is due. Switch the loop from the moons store lock to T-3487's exam lock in…
- For T-6484 and T-6485, hang both on the `sampo run` queue code in `plugin/lib/sampo/cli.py` or `lanes.py`. The planner is a thin-queue trigger, a template, and a headless Haiku call. The research slot reserves one main-checkout slot for RESEARCH, brainstorm and genesis tasks. Their slates go back t…
- For T-5750 and T-3523, T-5750 is a one-line step added to `plugin/macros/sweep-lanes.json`. It is checked by `workflowlint.py`. T-3523 is README and site copy with one status example, "23 commits in 5 days", mentioned once.
Failure modes:
- A planner and a research slot that feed each other can loop without bound. 1585 captures sit in the inbox, so a thin-queue trigger could fire a Haiku call per capture. Without a cap on planned briefs per run and a dedupe against already-planned captures, it burns budget and floods the lanes.
- The GPU-idle sensor and the exam loop can double-queue. If the sensor fires while a round is already running, the T-3487 exam lock is held. The sensor must check that lock, or it stacks rounds. Taking the exam lock instead of the moons lock also stops the loop from honouring "skip while moons holds…
- `hooks._drive` running rounds on every Stop-hook continuation can slow the hook. `plugin/tests/bench_hooks.py --runs 20` is a gate, and the shared helper must not do work when towers are closed or halted. The test belongs in `test_hooks.py`, which T-3163 has not landed yet. Starting before T-3163 m…
- For T-6004, "no grounded catalogue after 1 h" can misfire. A run whose research add is still in flight, or a `status.json`-only run that is merely slow, would be reported as dead. The age check needs a threshold on file mtimes, and the error text has to come from `status.json` rather than be guesse…
## Dissent
- [x] rival reading: The request is a batch of eight independent tickets, not one feature. The likeliest reading is that each is built separately, so a plan is checked ticket by ticket. Several are gated on other tickets: T-3443 on T-3163, T-3494 and T-3495 on T-3487, T-5750 on T-5706. — answered: adopted: in part: the gating is taken (T-3443 waits on T-3163, and T-3494 and T-3495 wait on T-3487). The four members that share the drive, exam and night path are batched here; T-3523, T-5750, T-64…
- [x] rival reading: T-6484 and T-6485 read as one recursive loop. The research slot in `sampo run` feeds intake, intake feeds the auto-planner, and the planner feeds the lanes. The alternative reading is that they are two separate features sharing a queue-thinning trigger. — answered: rejected: T-6484 and T-6485 hang on the sampo run queue, not the drive, exam or night path, so they are not members of this batch. They are captured as their own tasks. For: rival reading: T-6484 and…
- [x] rival reading: T-6004 reads as a surfacing rule. A brainstorm run with `ideas.md` and no research catalogue after 1 h shows up in `sampo next`. Runs that have only `status.json` are reported with their error. — answered: adopted: T-6004 is a surfacing rule. A finished brainstorm run with ideas.md and no grounded catalogue after one hour is grounded or reported by night, and a run with only status.json is reported wit…
- [x] rival approach: For T-3443, extract the round-running body of `night._kalevala_rounds` into a function both `night` and `hooks._drive` call. The tower-open and halted checks stay in the caller. That keeps the two paths from drifting again, which is how T-3082 ended up night-only. — answered: adopted: the round-running body of night._kalevala_rounds is extracted into a function both night and hooks._drive call, and the tower-open and halted checks stay in each caller. That is the one adap…
- [x] rival approach: For T-3494 and T-3495, build the sensor as a poll of `nvidia-smi --query-gpu=utilization.gpu` with a 10-minute window. It does nothing when the binary is missing. It enqueues a T-3484 exam round only if a bench or loop round is due. Switch the loop from the moons store lock to T-3487's exam lock in… — answered: adopted: the sensor is a poll of nvidia-smi --query-gpu=utilization.gpu over a 10-minute window; it does nothing when the binary is missing and queues an exam round only when a bench or loop round is…
- [x] rival approach: For T-6484 and T-6485, hang both on the `sampo run` queue code in `plugin/lib/sampo/cli.py` or `lanes.py`. The planner is a thin-queue trigger, a template, and a headless Haiku call. The research slot reserves one main-checkout slot for RESEARCH, brainstorm and genesis tasks. Their slates go back t… — answered: rejected: T-6484 and T-6485 are not members of this plan, so their queue-code changes are not made here. They are captured as separate tasks. For: rival approach: hang the auto-planner and the resear…
- [x] rival approach: For T-5750 and T-3523, T-5750 is a one-line step added to `plugin/macros/sweep-lanes.json`. It is checked by `workflowlint.py`. T-3523 is README and site copy with one status example, "23 commits in 5 days", mentioned once. — answered: rejected: T-5750 depends on T-5706 landing first, and T-3523 is README and site copy. Neither is in the batch, and both are captured as separate tasks. For: rival approach: T-5750 as a one-line step …
