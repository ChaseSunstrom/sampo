---
id: T-8920
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:23Z
updated: 2026-12-03T06:44:00Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# Plan steps list their exact files and verify commands
## Raw request
> FEATURE: Plan steps list their exact files and verify commands
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Superpowers' bite-sized plans. The plan gate checks Approach options (smith.py:490), not per-step files. Each step names the files it touches and its check, and the runner's overlap check reads them.
> DONE-WHEN: a planned step carries its files and check, and a plan with a step naming no file is held with that gap :: python3 plugin/tests/run.py test_hooks -k step_files
## Interpretation
Reading 1 (chosen): an M/L plan's steps each name the files they touch (a path token in the step text, with an optional 'check: <cmd>'), core.plan_gaps holds a plan with a step naming no file, and the runner's overlap check in lanes.py (concrete(b), the brief sweep) counts those step files beside scope. Reading 2 (ruled out): a new structured Steps format with separate files and check fields, because every parser of the '1. [ ] text' line (_STEP_RE, _write_steps, task plan --file, render_compact) would change for no gain over reading the text.
## Assumptions (confidence)
## Acceptance criteria
- [ ] an M plan whose step names no file is held with a gap naming that step, and a plan whose steps name their files passes — verify with `python3 plugin/tests/run.py test_plan_gate -k step_files`
- [ ] the runner's overlap check counts the files named in a task's steps, so a planned task whose step names a file an open lane holds waits — verify with `python3 plugin/tests/run.py test_lanes -k step_files`
## Non-goals
## Approach (options → choice → why)
Option 1: add core.step_files(text) (path-like tokens with a slash or known extension, backticks allowed) and Brief.step_files(), a plan_gaps gap per M/L step naming no file (verify-only steps such as run/verify/commit exempt), and union the step files into lanes.concrete(b); likely outcome: the gate and the overlap check share one parser with the text format unchanged. Option 2: use-what-exists: fill the brief's scope meta from the plan and leave steps alone; likely outcome: the overlap check works but a step with no file is never held, so the DONE-WHEN fails. Option 3: do-less: only warn in plan_gaps without holding; fails if: the done-when says a plan with a step naming no file is held. Option 4: a structured Steps format with files and check fields; fails if: it touches every step parser and every stored brief. Choice 1 (75%): the smallest change that holds the gap and feeds the overlap check, with existing steps and briefs still parsing.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_plan_gate.py (class StepFilesGate, test names containing step_files): an M brief with a step naming no file gets a gap naming the step number; steps with path tokens or a verify-only step pass; core.step_files parses 'edit plugin/lib/sampo/core.py: x' and backticked paths; run them red  <- CURRENT
2. [ ] Add step_files(text) and Brief.step_files() beside Brief.steps in plugin/lib/sampo/core.py, and the per-step gap in plan_gaps (M/L, not own harness plan, not started, verify-only steps exempt, at most three steps listed, the gap names the 'edit FILE: what; check: CMD' form); run test_plan_gate -k step_files green
3. [ ] Write a failing test in plugin/tests/test_lanes.py (test name containing step_files): a planned task whose step names a file an open lane holds is not briefed; then union Brief.step_files() into concrete(b) in plugin/lib/sampo/lanes.py (the brief sweep near line 6910) so overlap and the claimed map read them; green
4. [ ] Run python3 plugin/tests/run.py test_plan_gate test_core test_hooks test_lanes and update fixtures that plan M steps with no file (for example step='do it' in test_plan_gate.py new_task callers) to name a file; run sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_plan_gate -k step_files` → ✗ exit 1 · run.py: no test matches test_plan_gate with -k step_files [ran] [world c30dcdb9a4] (2026-12-03T06:44:00Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k step_files` → ✗ exit 1 · run.py: no test matches test_lanes with -k step_files [ran] [world c30dcdb9a4] (2026-12-03T06:44:00Z)
## Log
- 2026-11-30T16:44:23Z created
## Follow-ups captured
