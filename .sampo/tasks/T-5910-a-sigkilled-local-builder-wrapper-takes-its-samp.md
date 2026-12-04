---
id: T-5910
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-5884]
source: discovered
created: 2026-11-22T17:50:35Z
updated: 2026-12-02T09:43:58Z
asked: derived
---
# A SIGKILLed local-builder wrapper takes its sampo code child with it (PR_SET_PDEATHSIG or a child-side watchdog), so a second launch can't double-run
## Raw request
> A SIGKILLed local-builder wrapper takes its sampo code child with it (PR_SET_PDEATHSIG or a child-side watchdog), so a second launch can't double-run
## Interpretation
Reading 1 (chosen): when the local builder wrapper (`sampo lane local --foreground`) is SIGKILLed, its `sampo code` child in its own session keeps running, so local_launch (lanes.py local_launch, which only checks the wrapper's builder_proc) allows a second run while the first is still live. Fix: the child itself dies with its parent. Reading 2: the wrapper's SIGTERM handler (_local_code) already kills the group; only SIGKILL leaks, so the fix is limited to the kernel-level parent-death signal. Ruled out: a second, unrelated double-run cause; the code path already checks proc_state for the wrapper, which is correct for SIGTERM. The task's request names SIGKILL only.
## Assumptions (confidence)
## Acceptance criteria
- [ ] killing the wrapper with SIGKILL ends the sampo code child within a few seconds, and a second lane local launch is then allowed once, never two live runs — verify with `python3 plugin/tests/run.py test_lanes -k LocalWrapperDeath`
## Non-goals
## Approach (options → choice → why)
Use what exists: ideas._die_with_parent() already gives a Linux preexec that sets PR_SET_PDEATHSIG (SIGKILL) for a child (T-3903). Choice 1 (85%): pass that preexec to the Popen in lanes._local_code, so the sampo code child gets SIGKILL when the wrapper dies, whatever the wrapper's fate; the existing SIGTERM path and the deadline kill stay as they are. Fails if: PDEATHSIG follows the forking thread, so the Popen must stay on the main thread (it is: _local_code runs in the wrapper's main thread); on non-Linux the helper returns None and the old behaviour remains (acceptable, the local builder is Linux-only in practice). Likely outcome: the child is gone within the kernel's delivery time, far under the criterion's few seconds. Choice 2 (10%): a child-side watchdog that polls os.getppid() in sampo code. Fails if: sampo code blocks in a long tool call and the poll does not run; it changes the code every run uses for a rare crash. Choice 3 (5%): stamp the child's pid into the brief and have local_launch kill it before a relaunch. Fails if: the wrapper dies before it stamps the pid (the case being fixed), so it is no fix for the window. Do less: leave it; a second run after a SIGKILL keeps double-running. Rejected: choice 2 and 3 as above.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing test LocalWrapperDeath.test_sigkill_wrapper_ends_its_code_child in plugin/tests/test_lanes.py: start a real wrapper process (a python child running lanes._local_code with a fake sampo code argv that sleeps and writes its pid), SIGKILL the wrapper, assert the child is gone within 5 s  <- CURRENT
2. [ ] In plugin/lib/sampo/lanes.py _local_code, pass preexec_fn=ideas._die_with_parent() to the sampo code Popen (reuse the T-3903 helper; no new prctl code), and keep the SIGTERM handler and deadline kill as they are
3. [ ] Green the new test; run test_lanes -k LocalWrapperDeath and the existing local tests (-k Local) to confirm no regression
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T17:50:35Z created
## Follow-ups captured
