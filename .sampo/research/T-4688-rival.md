1. **Premise: partly wrong.** The slot is taken per job (one job is one class), not per run. `run_one` opens `with cpu_slot(...) as slot:` (run.py:2017). The slot is held through `_run_one`, which spawns the class process and blocks in `p.communicate(timeout)` (2315, 2326). It is released in cpu_slot's `finally`, `os.close(got[1])` (231). A pool of `-j` threads (`ThreadPoolExecutor`, 2683; `-j` defaults to the slot count, 2497) calls `run_one` per job (2687). A gate therefore holds 6 slots because it has 6 jobs in flight. A slow job pins its slot for its whole life. The plan's description of the problem is right. The part that is wrong is that nothing measures CPU while a job runs. (high)

2. **Why jobs hold slots while idle.**
   - A slot covers the whole class process, including every wait inside it.
   - Waits that hold a slot but use no CPU include `subprocess` children, sleeps (the test fixture itself sleeps, test_run_small_slot.py:42-44), forkcli, and browsers. I did not read the test bodies, so which of these dominates in the gate is inferred. (medium)
   - The child's CPU is counted, but only at the end and only as a total. BOOT makes the class run under a child subreaper (1897-1899, 1922) and writes `me + children + forked` once at exit (1966-1972). `_run_one` reads that into `CPU[cid]` (2343-2344), which feeds only the summary's "cpu N s" (2858).
   - Nothing is readable during the job. Children never take a slot: `SAMPO_SLOT` is exported to the class (2308), so nested `run.py` runs get `None` (181). Their CPU is not under the slot, only in the total.
   - The plan's "deltas already taken for 'cpu N s'" do not exist. Live measurement means new code: poll `/proc` for the process group or the subreaper's descendants. (high)

3. **Alternatives.**
   - Fair shares at job boundaries (plan option B) is the safest and smallest. It adds a per-run ceiling inside `cpu_slot` and needs no mid-job protocol change. Its weakness is the one the plan names: a long job never reaches a boundary.
   - Per-child slots are too invasive. Classes spawn arbitrary process trees, and a run's own `cpu_slot` is already bypassed by nested runs.
   - A context manager that releases the slot around waits (`subprocess.run`, `time.sleep`) would need a hook in every test. The runner does not own test code, so this is not viable.
   - Simplest, safest, and aimed at the actual wait: raise the share of the pool the narrow and small lanes can reach. T-4685 already did this (`narrow_lane`, 276-280).
   - Within B, the share cap should count the number of waiting runs. `_wait_enter` and the `wait-` markers (451) already record who is waiting. A holder run should skip taking a new slot only while another run's waiter exists and the holder is over `ceil(pool/N)`.

4. **Biggest unnamed risk.** Re-taking a slot is impossible without stopping the job, and the job is a process tree in its own session (2317). Lent jobs that wake together all run past the cap. The plan says "keeps running", which is oversubscription by design. It also adds a second source of truth to a lock protocol where the kernel frees a slot when its holder dies. The holder fd is a run.py thread's, but the CPU reading would come from `/proc`. A holder that releases a slot and then dies mid-lend would be uncounted. A cheap probe, before building: take the gate's process group CPU from `/proc/<pid>/stat` sampled every 5 s across a real gate run. Plot per-job CPU against the 6 held slots. If the busy phases are short and the idle phases are long and uncorrelated across jobs, lending would work. If the busy phases are synchronised, it would not. (medium)

5. **Recommendation: change the plan.** Build B first: per-run share ceiling counted from waiting runs, enforced at `cpu_slot` acquisition, with an off switch like `RESERVE_ENV`. Adding the stale-file cleanup (remove slot files beyond the pool that nobody holds, checked with the shared flock try in `slot_holders`, 319) is the cheap part of option C, and it is a good fit. Keep measured lending only if the probe in item 4 shows idle holders dominate and the share cap is not enough. The plan already hedges toward this ("B's share rule as the cap, fall back to fair shares"). I would make B the primary and drop A.

**Risks / surprises.** The plan's AC names `test_run_lend`, which does not exist yet. I could not check test_nice_runs.

**Not checked.** I did not look at the 2026-11-14 slot trace logs or the real gate's test bodies. I did not read `helpers.cpu_scale`. I did not run anything.

**Noticed:** none
