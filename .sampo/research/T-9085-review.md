**Verdict: changes needed.** The memory gate is in place, but the default floor reaches every `host_strain` caller, the RSS acceptance test runs with the gate off, and two destructive sinks are not cleared. I ran no tests in this pass, so the `-k memory` and `-k waiting_rss` results are unverified.

## lens: intent
- MEDIUM — plugin/lib/sampo/core.py:1504-1505, 1816-1826 — the 6144 MB floor sits in `host_strain`, so hooks, ambient, cli, train and big also refuse under 6 GB free. The user asked for test runs, lane starts and runner worker starts. Fix: apply the floor only in run.py and the lane/serve callers. Confidence: PLAUSIBLE. Siblings: hooks.py:10243, hooks.py:10380, ambient.py:35, cli.py:2823, train.py:2770, big.py:1620.
- MEDIUM — plugin/tests/test_run_slots.py:157, 242-262 — setUp sets SAMPO_MEM_FLOOR_MB=0 and SAMPO_MEM_PSI_BAR=0, so the waiting_rss test runs with the gate off and does not measure the change. Fix: enable the floor inside that test and record RSS of a waiting run before and after. Siblings: none found.

## lens: adversary
- MEDIUM — plugin/lib/sampo/serve.py:1817 and 1821 — destructive sinks not cleared. `proc` is a real Popen from serve.py:1808 in production, so the pid is an int. The body of `kill_group` (core.py:2168-2211) was not read, so a stubbed or Mock pid is not cleared. The sink list says these are reached from test_run_slots.py, but grep finds no Popen or kill_group there. Fix: guard `kill_group` against non-int or non-positive pids, and make the test stub return an int pid. Siblings: core.py:2840 is `os.kill(pid, 0)`, a probe only.

## lens: edge
- LOW — plugin/lib/sampo/core.py:1829-1835 — `_env_number` maps NaN to 0, so SAMPO_MEM_FLOOR_MB=nan silently turns the gate off. Reproducer (not run): `SAMPO_MEM_FLOOR_MB=nan python3 plugin/tests/run.py test_run_slots`. Fix: reject non-finite values and fall back to the default. Confidence: PLAUSIBLE. Siblings: none found.
- LOW — plugin/tests/run.py:324-339 — `mem_said` is local, so the memory-wait message repeats for every class in one process. Fix: keep the once-flag at module level. Siblings: none found.

## lens: performance
- MEDIUM — plugin/tests/run.py (hot path) — the NUMBERS line is empty, so no before and after time is recorded. Cost by reading: each `host_strain` call adds one `/proc/pressure/memory` read (core.py:1838-1847); hooks pass `sample=False`; a waiting class polls once per second, at most 3600 reads per wait. Fix: record a NUMBERS line such as the added per-call read time.

## Acceptance criteria
- Waits under floor or PSI, says why, starts when memory frees (`-k memory`): not verifiable from the code here; tests not run.
- Waiting-run RSS before and after (`-k waiting_rss`): not met; the test runs with the gate off (test_run_slots.py:157, 242-262) and records no RSS numbers.

## Implicit decisions
- Floor 6144 MB and PSI bar 10.0 are hardcoded defaults for every `host_strain` caller (core.py:1504-1505).
- After the 3600 s wait the class runs anyway (run.py:408-410).
- PSI is not read when FOREMAN_HOST sets `mem_mb` (core.py:1816-1826).
- Env names SAMPO_MEM_FLOOR_MB and SAMPO_MEM_PSI_BAR, with FOREMAN_ fallback.

## Not checked
- Test runs were not executed; no tool calls after the memory-short review instruction.
- `kill_group` body and the rest of `host_strain` were not read.
- Unverified lead: existing cpu_slot tests inherit the 6144 MB default floor and could wait up to 3600 s.
- Unverified lead: test_host_strain.py:30-36 and test_lanes.py:3437-3453 read real PSI with FOREMAN_HOST="", so they can fail on a host under pressure.
- SANDBOX_DROP and OPERATOR_SWITCHES not checked for SAMPO_MEM_* names.
- The builder's lens pass was missing, so this review is the only pass.

**Noticed:** the destructive-sink list cites test_run_slots.py as the caller, which grep does not confirm; find the real test that stubs Popen. The once-per-process message gap in run.py:324-339 is a separate tidy-up.
