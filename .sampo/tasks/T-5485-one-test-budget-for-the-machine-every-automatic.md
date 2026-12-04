---
id: T-5485
type: PERFORMANCE
tier: L
status: blocked
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T00:43:21Z
updated: 2026-12-03T12:48:09Z
base_note: Calibration: this plan states Choice 60% where all closes (only 3 PERFORMANCE L) held on the first finish 95% of the time: 35 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
batched_in: T-6800
---
# One test budget for the machine: every automatic runner (the behind verify, a land's…
## Raw request
> PERF!: one test budget for the machine: every automatic runner (the behind verify, a land's trunk check, a sentinel bisect, task closes, builders' runs, another project's gates) draws from one CPU budget sized to leave the user's sessions room, background runners first to wait; the status line or sampo top shows who holds it
> CONTEXT: the user, 2026-11-21: "it says the peak CPU usage on this session was 67 cores over 30 minutes, how is it that bad? why is it not fixed?"
> CONTEXT: measured 2026-11-21 18:36: load average 61.7 on 16 cores; kith's land --merged check had 24 Rust compiles queued (11 cores, each lane builds the workspace and its registry crates cold in its own target folder, no sccache installed); foreman's behind verify, a sentinel bisect and the session's own runs about 10 cores.
## Interpretation
Reading 1 (chosen): one machine-wide pool of CPU slots that every automatic runner takes from, including commands that never run run.py (another project's cargo gates in land --merged, the behind verify, sentinel bisect, task closes). Pool size leaves headroom for the user's sessions, background runners (SAMPO_SLOT_LOW) wait first, and `sampo cpu` shows who holds slots. Reading 2 (ruled out): only retuning run.py's existing pool. The pool already spans every run.py (run.py:155-200, folder sampo-slots-<uid> run.py:899), but kith's 24 queued Rust compiles bypass it because they are plain bash from core.run_command (core.py:2737-2775). That bypass is the measured load of 61 on 16 cores.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A non-run.py command run through core.run_command holds a pool slot while it runs and releases it after; a second one waits when the pool is full — verify with `python3 plugin/tests/run.py test_budget -k test_run_command_holds_pool_slot`
- [ ] A low=True runner does not take a freed slot while an ordinary runner waits, and the default pool leaves the user headroom — verify with `python3 plugin/tests/run.py test_budget -k test_low_waits_and_headroom`
- [ ] `sampo cpu` prints each holder's kind and cwd — verify with `python3 plugin/tests/run.py test_budget -k test_cpu_lists_holders`
## Non-goals
## Approach (options → choice → why)
1) use what exists: in core.run_command, when the root has no plugin/tests/run.py (the command is not already inside a class slot, SAMPO_SLOT unset), hold one slot of run.py's own pool folder for the command's life, with the low flag when low=True, and set CARGO_BUILD_JOBS and nice. Likely outcome: stops the kith pile-up; one slot per command undercounts a 11-core cargo run. Fails if: the lock-file naming or lane logic is imported from tests/run.py into lib/ (tests are not lib), so the format must be copied or moved.
2) New sampo/budget.py, a small flock-based pool in the same folder with the same file names as run.py's _take/slot_holders (run.py:686), a weight per command (cargo gets min(jobs, 4) slots), and slot_count() headroom (default cores minus 25%, minimum 1). Likely outcome: right model, most code. Fails if: two implementations of the pool drift apart.
3) do less: only lower slot_count() by a headroom and make run_command always pass low=True. Fails if: kith's cargo still bypasses the pool, so the user's measured 61 load stays.
4) do less: SAMPO_SLOTS=12 documented. Fails if: nothing visible to the user changes.
Choice 1 (60%): it uses the pool that exists and closes the bypass at its single choke point; headroom and the holder display are small additions around it.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first: write test_budget.test_run_command_holds_pool_slot with SAMPO_SLOTS=1, XDG_RUNTIME_DIR in a temp dir and a sleep command, and see it fail  <- CURRENT
2. [ ] Factor the slot take/release (run.py:178 cpu_slot, :686 slot_holders) so lib code can reach it, outside units(), without a copy of the lock format
3. [ ] Wrap run_command's _run_bash in the slot (skip when SAMPO_SLOT is set or the command is run.py itself); add headroom to slot_count()
4. [ ] Show holders in cmd_cpu (cpu.py:456) and add a CHANGELOG line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T00:43:21Z created
- 2026-11-22T01:16:40Z set tier=L
- 2026-11-22T01:16:45Z planned: it has criteria and steps
- 2026-11-22T01:16:48Z plan: files it changes: plugin/lib/sampo/core.py, plugin/tests/run.py, plugin/lib/sampo/cpu.py, plugin/tests/test_budget.py
- 2026-11-26T01:51:24Z batched into T-6800
- 2026-12-03T12:48:09Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: Holding one slot per command undercounts a cargo run that uses ~11 cores, and the plan itself admits it. The 24 queued compiles would each take one slot, so the pool would admit up to SLOTS of them at once and the load of 61 would likely persist. None of the acceptance criteria measures real …
- HIGH: Wrapping in core.run_command only covers commands that go through that function. The plan never checks that the kith land --merged check, the behind verify, the sentinel bisect and task closes all use it. Builders' runs and "another project's gates" may spawn their own subprocesses. — Before …
- HIGH: Deadlock risk from nesting. A run_command already holding a slot may call run.py, which takes another slot, or a runner may spawn a child run_command. With a small pool (SLOTS=1, or headroom giving 1) that can hang forever. The SAMPO_SLOT skip only covers some paths. — Define the re-entrancy …
- MEDIUM: Step 2 is vague on how lib code reaches the lock format that lives in tests/run.py. The plan rejects importing it and rejects a copy, yet chooses "factor" without saying where the code goes. It also leaves two implementations at risk of drifting (option 2's failure mode). — Move the take/re…
- MEDIUM: The acceptance criteria don't cover the user-visible goals. "Background runners first to wait" has no test for the real runners, and the status line isn't covered at all. The headroom test is also vague ("the default pool leaves headroom") with no number. Nothing checks that slots are relea…
- LOW: Step 1's test uses a sleep command, which proves the mechanism but not the case that matters (cargo through land --merged). There is also no rollback or off switch if the pool starves the user's own sessions. — Add an env override (e.g. SAMPO_SLOTS=0 meaning off) and note it in the CHANGELOG. …
Verdict: revise — the choke-point idea is sound, but one slot per command won't fix the load of 61, and the bypass coverage and nested-hold deadlock are unaddressed.
## Dissent
- [ ] HIGH: Holding one slot per command undercounts a cargo run that uses ~11 cores, and the plan itself admits it. The 24 queued compiles would each take one slot, so the pool would admit up to SLOTS of them at once and the load of 61 would likely persist. None of the acceptance criteria measures real …
- [ ] HIGH: Wrapping in core.run_command only covers commands that go through that function. The plan never checks that the kith land --merged check, the behind verify, the sentinel bisect and task closes all use it. Builders' runs and "another project's gates" may spawn their own subprocesses. — Before …
- [ ] HIGH: Deadlock risk from nesting. A run_command already holding a slot may call run.py, which takes another slot, or a runner may spawn a child run_command. With a small pool (SLOTS=1, or headroom giving 1) that can hang forever. The SAMPO_SLOT skip only covers some paths. — Define the re-entrancy …
- [ ] MEDIUM: Step 2 is vague on how lib code reaches the lock format that lives in tests/run.py. The plan rejects importing it and rejects a copy, yet chooses "factor" without saying where the code goes. It also leaves two implementations at risk of drifting (option 2's failure mode). — Move the take/re…
- [ ] MEDIUM: The acceptance criteria don't cover the user-visible goals. "Background runners first to wait" has no test for the real runners, and the status line isn't covered at all. The headroom test is also vague ("the default pool leaves headroom") with no number. Nothing checks that slots are relea…
- [ ] LOW: Step 1's test uses a sleep command, which proves the mechanism but not the case that matters (cargo through land --merged). There is also no rollback or off switch if the pool starves the user's own sessions. — Add an env override (e.g. SAMPO_SLOTS=0 meaning off) and note it in the CHANGELOG. …
