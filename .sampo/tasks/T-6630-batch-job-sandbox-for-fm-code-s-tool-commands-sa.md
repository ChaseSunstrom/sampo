---
id: T-6630
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/sandbox.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/louhi_scratch.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/release.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/run.py, plugin/tests/test_run_cache.py, plugin/tests/test_audit_run.py, plugin/tests/test_jobtier.py, plugin/tests/test_ship_sandbox.py, plugin/tests/test_act_loop.py, plugin/tests/test_sandbox_learn.py, docs/map/ops-1.md]
depends_on: []
source: followup
created: 2026-11-26T01:49:48Z
updated: 2026-12-03T06:13:07Z
asked: derived
batch: [T-3231, T-3232, T-3233, T-3234, T-6139, T-6142]
rival_at: 2026-11-29T17:18:54Z
rival_split: true
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_sandbox test_scratch_root]
lane_branch: foreman/T-6630
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-30T02:09:03Z
plan0_scope: [plugin/lib/sampo/sandbox.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/louhi_scratch.py]
builder_model: haiku
review_tree: 9a70df3423af
changes_asked: a466eb43852e4be7f
changes_asked_at: 2026-11-30T03:19:59Z
changes_asked_tree: 9a70df3423af
run_kept: ~/.claude/foreman.lanes/T-6630
paused_tree: 583e2a77b22a0d7b3d912e03ac0971e191529f38
parked_tip: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
parked_for: T-9496
---
# Batch: Job sandbox for fm code's tool commands…; Sampo ship's scratch-tree tests run san…; Local-model tool runs (smith…
## Raw request
> T-3231: Job sandbox for fm code's tool commands: run each in sampo sandbox's job tier (net from the task's allowlist), with Landlock entered inside it (credential reads denied by allow-list inversion, ABI 4 TCP port rules) as the second wall (T-3222 follow-up)
> T-3232: sampo ship's scratch-tree tests run sandboxed (run.py --sandbox) once the full sandboxed suite is green, so a test that writes outside its temp folder or reaches the network fails before main (T-3222 follow-up)
> T-3233: Local-model tool runs (smith's act loop, calling cards' callers) through the job sandbox with net allow limited to the model endpoint (T-3222 follow-up)
> T-3234: sampo sandbox learn: each job's hosts and denials (run(...).net) logged to the ledger; learn proposes allowlist entries from them, never a private or link-local range (T-3222 follow-up)
> T-6139: T-5586 follow-up: run.py covered docstring names the accepted gap (a .py stat'ed for its size or mtime is not rerun by a body edit; the 1-in-10 resample backstops it), drop 'size' from the comment at run.py:2154, rewrap to 120 columns, and use one count (185 from check --affected --why) in docs/map/ops-1.md:9 and test_run_cache.py:118
> (a follow-up captured on T-5107)
> T-6142: ideas.safe_root honours XDG_CACHE_HOME like board.py:274 and run.py:1237, and test_audit_run patches HOME around its in-process safe_root call so the suite never creates the real cache folder; after T-5706 lands (both edit ideas.py) (T-5997 review)
> (a follow-up captured on T-5107)
## Interpretation
Reading 1: do T-3231, T-3232, T-3233, T-3234, T-6139, T-6142 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6630. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3231: Job sandbox for fm code's tool commands: run each in sampo sandbox's job tier (net from… works — verify with `python3 plugin/tests/run.py test_jobtier.FmCodeToolsRunInJobTier test_jobtier.LandlockInsideJob`
- [ ] T-3232: Sampo ship's scratch-tree tests run sandboxed (run.py --sandbox) once the full sandboxed… works — verify with `python3 plugin/tests/run.py test_ship_sandbox.ScratchTreeRunsSandboxed`
- [ ] T-3233: Local-model tool runs (smith's act loop, calling cards' callers) through the job sandbox… works — verify with `python3 plugin/tests/run.py test_act_loop.ToolRunsThroughJobTier`
- [ ] T-3234: Sampo sandbox learn: each job's hosts and denials (run(...).net) logged to the ledger;… works — verify with `python3 plugin/tests/run.py test_sandbox_learn.LedgerLogsHostsAndDenials test_sandbox_learn.NeverProposesPrivateRange`
- [ ] T-6139: T-5586 follow-up: run.py covered docstring names the accepted gap (a .py stat'ed for its… works — verify with `python3 plugin/tests/run.py test_run_cache.CoveredDocstringNamesGap`
- [ ] T-6142: ideas.safe_root honours XDG_CACHE_HOME like board.py:274 and run.py:1237, and… works — verify with `python3 plugin/tests/run.py test_audit_run.SafeRootHonoursXdgCache`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run each fm code tool command in the existing sampo sandbox job tier (net from the task allowlist) and enter Landlock inside the job child as the second wall; fails if: the job tier has no hook at the fmcli.py/fmguard.py dispatch point, or the kernel lacks Landlock ABI 4 TCP port rules. 2. Native helper in plugin/native/crates/sampo-fast using the landlock crate, reached through sampo-fast sandbox-exec; fails if: the crate is not vendored and the build runs offline. 3. Python ctypes pre-exec shim that calls the Landlock syscalls after PR_SET_NO_NEW_PRIVS; likely outcome: it works single-threaded, but preexec_fn is unsafe in a threaded fm code runner and can deadlock. 4. do less: wrap only fm code's shell tool path and leave smith's act loop and ship's scratch-tree tests unsandboxed until a later change; likely outcome: T-3232 and T-3233 stay open and the chain is split across several reviews. Choice 1 (70%): the job tier already exists and the task names it, so option 1 adds Landlock on top of it instead of building a second sandbox. The main risk is the ABI 4 port-rule probe on this kernel, which the new tests will exercise.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_localruns.py, plugin/tests/test_evidence_quality.py, plugin/lib/sampo/core.py, plugin/tests/test_local_shadow.py, plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [x] T-3231: Job sandbox for fm code's tool commands: run each in sampo sandbox's job tier (net from…
2. [x] T-3232: Sampo ship's scratch-tree tests run sandboxed (run.py --sandbox) once the full sandboxed…
3. [x] T-3233: Local-model tool runs (smith's act loop, calling cards' callers) through the job sandbox…
4. [x] T-3234: Sampo sandbox learn: each job's hosts and denials (run(...).net) logged to the ledger;…
5. [x] T-6139: T-5586 follow-up: run.py covered docstring names the accepted gap (a .py stat'ed for its…
6. [x] T-6142: ideas.safe_root honours XDG_CACHE_HOME like board.py:274 and run.py:1237, and…
## Resume here
<!-- auto -->
- 2026-11-30T03:17:14Z steps 6/6 done
- git: foreman/T-6630; 13 uncommitted: docs/map/ops-1.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/release.py, plugin/lib/sampo/sandbox.py, plugin/lib/sampo/smith.py, plugin/tests/run.py, plugin/tests/test_audit_run.py, plugin/tests/test_run_cache.py, plugin/tests/test_act_loop.py
- touched since last checkpoint: plugin/tests/test_jobtier.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_jobtier test_act_loop` → exit 0 · Ran 0 tests in 4.5s (0 jobs, 16 at a time; slowest: ; cpu 3.8 s); 10 more green in the cache / OK [ran] [tree a023fcce7873] [world c30dcdb9a4] (2026-11-30T02:23:35Z)
- (step 2) `python3 plugin/tests/run.py test_ship_sandbox` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 4 more green in the cache / OK [ran] [tree 56f9eb0749ca] [world c30dcdb9a4] (2026-11-30T02:26:24Z)
- (step 3) `python3 plugin/tests/run.py test_act_loop` → exit 0 · Ran 5 tests in 7.8s (1 jobs, 16 at a time; slowest: ToolRunsThroughJobTier 0s; cpu 7.4 s) / OK [ran] [tree 56f9eb0749ca] [world c30dcdb9a4] (2026-11-30T02:26:33Z)
- (step 4) `python3 plugin/tests/run.py test_sandbox_learn test_sandbox` → exit 0 · Ran 4 tests in 17.8s (3 jobs, 16 at a time; slowest: RunModels 1s, KnownVars 0s, Image 0s; cpu 17.7 s); 38 more green in the cache / OK [ran] [tree 56f9eb0749ca] [world c30dcdb9a4] (2026-11-30T02:26:52Z)
- (ac 5) `python3 plugin/tests/run.py test_run_cache.CoveredDocstringNamesGap 2>&1 | tail -30` → ✗ exit 1 · Ran 4 tests in 2.0s (1 jobs, 16 at a time; slowest: CoveredDocstringNamesGap 0s; cpu 1.8 s) / FAILED (1 classes: test_run_cache.CoveredDocstringNamesGap) [ran] [tree 3be2aaccf845] [world c30dcdb9a4] (2026-11-30T02:27:12Z)
- (ac 5) `python3 plugin/tests/run.py test_run_cache.CoveredDocstringNamesGap 2>&1 | tail -4` → exit 0 · Ran 4 tests in 5.8s (1 jobs, 16 at a time; slowest: CoveredDocstringNamesGap 0s; cpu 5.5 s) / OK [ran] [tree 502402992229] [world c30dcdb9a4] (2026-11-30T02:27:24Z)
- (step 5) `python3 plugin/tests/run.py test_run_cache.CoveredDocstringNamesGap 2>&1 | tail -4` → exit 0 · Ran 4 tests in 5.8s (1 jobs, 16 at a time; slowest: CoveredDocstringNamesGap 0s; cpu 5.5 s) / OK [ran] [tree 502402992229] [world c30dcdb9a4] (2026-11-30T02:27:24Z)
- (step 5) `python3 plugin/tests/run.py test_run_cache.CoveredDocstringNamesGap` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 16 at a time; slowest: ; cpu 1.7 s); 4 more green in the cache / OK [ran] [tree 502402992229] [world c30dcdb9a4] (2026-11-30T02:27:29Z)
- (step 6) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 0 tests in 5.5s (0 jobs, 16 at a time; slowest: ; cpu 5.2 s); 102 more green in the cache / OK [ran] [tree 3f9c1841c393] [world c30dcdb9a4] (2026-11-30T02:28:05Z)
- (step 1) `python3 plugin/tests/run.py test_jobtier.FmCodeToolsRunInJobTier test_jobtier.LandlockInsideJob` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 6 more green in the cache / OK [ran] [tree b2eff322e977] [world c30dcdb9a4] (2026-11-30T02:36:43Z)
- (step 2) `python3 plugin/tests/run.py test_ship_sandbox.ScratchTreeRunsSandboxed` → exit 0 · Ran 0 tests in 4.9s (0 jobs, 16 at a time; slowest: ; cpu 3.0 s); 4 more green in the cache / OK [ran] [tree b2eff322e977] [world c30dcdb9a4] (2026-11-30T02:36:49Z)
- (step 5) `python3 plugin/tests/run.py test_run_cache.CoveredDocstringNamesGap` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 4 more green in the cache / OK [ran] [tree b2eff322e977] [world c30dcdb9a4] (2026-11-30T02:36:51Z)
- (step 3) `python3 plugin/tests/run.py test_act_loop.ToolRunsThroughJobTier` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 5 more green in the cache / OK [ran] [tree b2eff322e977] [world c30dcdb9a4] (2026-11-30T02:36:57Z)
- (step 4) `python3 plugin/tests/run.py test_sandbox_learn.LedgerLogsHostsAndDenials test_sandbox_learn.NeverProposesPrivateRange` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 8 more green in the cache / OK [ran] [tree b2eff322e977] [world c30dcdb9a4] (2026-11-30T02:37:03Z)
- (step 1) `python3 plugin/tests/run.py test_jobtier.FmCodeToolsRunInJobTier test_jobtier.LandlockInsideJob` → exit 0 · Ran 0 tests in 5.5s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 6 more green in the cache / OK [ran] [tree b2eff322e977] [world c30dcdb9a4] (2026-11-30T02:37:03Z)
- (step 5) `python3 plugin/tests/run.py test_run_cache.CoveredDocstringNamesGap` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 4 more green in the cache / OK [ran] [tree b2eff322e977] [world c30dcdb9a4] (2026-11-30T02:37:08Z)
- (step 2) `python3 plugin/tests/run.py test_ship_sandbox.ScratchTreeRunsSandboxed` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 16 at a time; slowest: ; cpu 3.0 s); 4 more green in the cache / OK [ran] [tree b2eff322e977] [world c30dcdb9a4] (2026-11-30T02:37:09Z)
- (step 6) `python3 plugin/tests/run.py test_audit_run.SafeRootHonoursXdgCache` → exit 0 · Ran 0 tests in 4.7s (0 jobs, 16 at a time; slowest: ; cpu 3.6 s); 2 more green in the cache / OK [ran] [tree b2eff322e977] [world c30dcdb9a4] (2026-11-30T02:37:14Z)
- (step 3) `python3 plugin/tests/run.py test_act_loop.ToolRunsThroughJobTier` → exit 0 · Ran 0 tests in 5.1s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 5 more green in the cache / OK [ran] [tree b2eff322e977] [world c30dcdb9a4] (2026-11-30T02:37:16Z)
- (step 4) `python3 plugin/tests/run.py test_sandbox_learn.LedgerLogsHostsAndDenials test_sandbox_learn.NeverProposesPrivateRange` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 8 more green in the cache / OK [ran] [tree b2eff322e977] [world c30dcdb9a4] (2026-11-30T02:37:21Z)
- (step 6) `python3 plugin/tests/run.py test_audit_run.SafeRootHonoursXdgCache` → exit 0 · Ran 0 tests in 5.0s (0 jobs, 16 at a time; slowest: ; cpu 3.6 s); 2 more green in the cache / OK [ran] [tree b2eff322e977] [world c30dcdb9a4] (2026-11-30T02:37:28Z)
- (audit intent) `sampo:fm-reviewer pass 2, saved as T-6630-review` → Both pass-1 fixes verified (job.env alone; learn drops names not resolving to global addresses). Open intent finding: job Landlock is write-only, recorded as a decision (bwrap masks credentials and cuts the net namespace; read-restricting Landlock would break ordinary tool commands). [tree e3e788773868] (2026-11-30T02:41:43Z)
- (audit adversary) `sampo:fm-reviewer pass 2 plus fixes` → Fixed: ledger secrets (cmd_for_log before the ledger, test added); refused-host terminal escapes (non-printable to ?); learn resolves after dedupe. Decisions: fail-open plain run without bwrap (as before this change, labelled in output); named private exception vs DNS rebinding of a learned name (named entries are the user's trust; residual recorded). [tree e3e788773868] (2026-11-30T02:41:43Z)
- (step 1) `python3 plugin/tests/run.py test_jobtier.FmCodeToolsRunInJobTier test_jobtier.LandlockInsideJob` → exit 0 · Ran 0 tests in 2.6s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 6 more green in the cache / OK [ran] [tree e3e788773868] [world c30dcdb9a4] (2026-11-30T03:10:26Z)
- (step 2) `python3 plugin/tests/run.py test_ship_sandbox.ScratchTreeRunsSandboxed` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 4 more green in the cache / OK [ran] [tree e3e788773868] [world c30dcdb9a4] (2026-11-30T03:10:30Z)
- (step 3) `python3 plugin/tests/run.py test_act_loop.ToolRunsThroughJobTier` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 16 at a time; slowest: ; cpu 3.5 s); 5 more green in the cache / OK [ran] [tree e3e788773868] [world c30dcdb9a4] (2026-11-30T03:10:35Z)
- (step 4) `python3 plugin/tests/run.py test_sandbox_learn.LedgerLogsHostsAndDenials test_sandbox_learn.NeverProposesPrivateRange` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 2.7 s); 9 more green in the cache / OK [ran] [tree e3e788773868] [world c30dcdb9a4] (2026-11-30T03:10:40Z)
- (step 5) `python3 plugin/tests/run.py test_run_cache.CoveredDocstringNamesGap` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 2.3 s); 4 more green in the cache / OK [ran] [tree e3e788773868] [world c30dcdb9a4] (2026-11-30T03:10:44Z)
- (step 6) `python3 plugin/tests/run.py test_audit_run.SafeRootHonoursXdgCache` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 3.0 s); 2 more green in the cache / OK [ran] [tree e3e788773868] [world c30dcdb9a4] (2026-11-30T03:10:48Z)
## Log
- 2026-11-26T01:49:48Z created
- 2026-11-29T14:50:54Z planning pass: fill refused: verify `python -m pytest tests -q -k job_sandbox_tool_commands` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:21:30Z planning pass: fill refused: verify `python -m pytest -q -k 'fm_code and job_tier'` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T17:16:40Z planning pass: fill refused: the reply has no entry for it
- 2026-11-29T17:47:39Z planning pass: wrote approach, criteria, dissent from one model call
- 2026-11-29T17:47:50Z planning pass: scope plugin/lib/sampo/sandbox.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/louhi_scratch.py
- 2026-11-30T02:09:00Z lane: ~/.claude/foreman.lanes/T-6630 on foreman/T-6630
- 2026-11-30T02:09:03Z focused
- 2026-11-30T02:09:03Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-30T02:09:15Z focused
- 2026-11-30T02:16:08Z set scope=['plugin/lib/sampo/sandbox.py', 'plugin/lib/sampo/localruns.py', 'plugin/lib/sampo/louhi_scratch.py', 'plugin/lib/sampo/smith.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/run.py', 'plugin/tests/test_run_cache.py', 'plugin/tests/test_audit_run.py', 'plugin/tests/test_jobtier.py', 'plugin/tests/test_ship_sandbox.py', 'plugin/tests/test_act_loop.py', 'plugin/tests/test_sandbox_learn.py', 'docs/map/ops-1.md']
- 2026-11-30T02:16:10Z scope widened: steps 2-6 (T-3232 ship, T-3233 smith/callcards, T-3234 learn in cli, T-6139 run.py/docs, T-6142 ideas) and their tests are named members of this batch; reason: the batch's own brief names these files
- 2026-11-30T02:22:57Z hypothesis: LandlockInsideJob fails because the spy reads run_bounded's confine kwarg, which run_job no longer passes (confine moved to sb.shell_job, wrapped in LANDLOCK); the job line should carry the wrapper. Rules out: Landlock not entered (the functional in.txt check is separate). Network test false positive: the echoed source text holds 'reached'; use a server accept flag instead.
- 2026-11-30T02:37:50Z NUMBERS: fm code tool command median (echo hi, 20 runs): 22 → 131 ms (job tier, Landlock inside a python wrapper); an earlier run: 16 → 90 ms. Cost ≈ +75 to +110 ms per tool command; measured with ~/.cache/claude-ops/t6630_bench.py
- 2026-11-30T02:41:49Z docs impact: docs/map/ops-1.md updated (185 classes, T-6139); the job tier and its ledger are described in sandbox.py's module and function docstrings; no user doc changed, the change is in the tool-command path only
- 2026-11-30T02:41:49Z lesson: merging the caller's env back into a cleaned job env re-adds every secret clean_env dropped: pass the cleaned env alone, and test the secret name end to end
- 2026-11-30T03:14:34Z follow-ups settled: f-b81ce70f dropped
- 2026-11-30T03:25:41Z blocked: Not finished: criteria T-3233, T-3234, T-6139, T-6142 are met and their verify commands pass uncached (287 related tests OK). Two criteria are not met as written: (1) T-3231 asks for Landlock with credential reads denied by allow-list inversion and ABI 4 TCP port rules; the job's Landlock is write-only and its verify checks writes only; the job network now carries the project allowlist plus the model endpoint. (2) T-3232 asks for the ship's suite sandboxed once the full sandboxed suite is green; the default ship suite (sampo check) runs unsandboxed and --sandbox is appended unconditionally. Adversary review (fm-reviewer) found no exploitable path; fixed in-lane: NAT64/6to4 metadata bypass in vet and learn, learn crash on a non-object ledger line. Both gaps are filed as follow-ups on T-5072 and T-8412. Diff left uncommitted in the lane
- 2026-11-30T18:41:25Z from T-8878 (research brainstorm-20261130-intelligence, cluster C17, 8 ideas): safety and provenance for local-model output: tag every diff hunk and verdict with the model that made it, and refuse a local model's output on guard, security or settings paths
- 2026-12-03T06:12:02Z lane removed: ~/.claude/foreman.lanes/T-6630 (branch foreman/T-6630 kept: not merged)
- 2026-12-03T06:13:07Z unblocked
## Follow-ups captured
- [dropped: filed as a follow-up on T-6147 (it names hooks.py's scope); not part of T-6630's diff] FIX: test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones fails on trunk: hooks.py _pid_alive (os.kill(pid, 0)) is outside the PID_ONLY list (found while closing T-6630; not in its diff) (f-b81ce70f folded)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Do T-3231 first; T-3232–3234 build on it.** Build a job-tier runner in `plugin/lib/sampo/` (a sandbox module beside `cli.py`) that wraps each `fm code` tool command (dispatched via `plugin/lib/fmcli.py` / `fmguard.py`). Network egress comes from the task's allowlist. Inside the child, a Landlock …
- filesystem access is allow-list only, so credential paths (`~/.ssh`, `~/.aws`, `~/.config/gh`, `.netrc`) are denied because they are never listed;
- ABI ≥4 `LANDLOCK_ACCESS_NET_CONNECT_TCP`/`BIND_TCP` port rules limit connections.
- **Ship the whole T-3222 follow-up chain as one change.** That means the job tier (3231), plus `run.py --sandbox` gating ship's scratch-tree tests (3232), plus smith's act loop and calling-card callers routed through the job tier with net limited to the model endpoint (3233), plus `sampo sandbox lea…
Approaches:
- **Landlock in a Python pre-exec.** In a `preexec_fn`/fork shim, call `landlock_create_ruleset`/`add_rule`/`restrict_self` via `ctypes` syscalls, after `prctl(PR_SET_NO_NEW_PRIVS)` and before `execve` of the tool command. Probe the ABI version with `LANDLOCK_CREATE_RULESET_VERSION`, and degrade the …
- **A native helper in `plugin/native/crates/sampo-fast`.** Use the `landlock` crate and exec the target, avoiding `preexec_fn` thread-safety issues in Python. `fm code` spawns `sampo-fast sandbox-exec --allow-ro … --allow-rw … --tcp-port … -- cmd`.
- **Allow-list construction.** Grant read-only access to the toolchain (`/usr`, `/lib`, `/etc` minus secrets, the plugin root) and read-write access to the worktree and a per-job temp dir. HOME is not granted wholesale, which gives the "credential reads denied by inversion" property.
- **Return value.** `run(...)` returns a result carrying `.net` (hosts contacted and denials) from the proxy, so T-3234's ledger logging can hook in later without changing the API.
Failure modes:
- **Landlock is per-thread and needs NO_NEW_PRIVS.** Restricting in the parent Python process, or via `preexec_fn` in a threaded `fmcli` process, can deadlock or leak the restriction into `fm` itself.
- **ABI mismatch.** Kernels below ABI 4 reject the `handled_access_net` field (EINVAL). If the code fails closed, every tool command dies; if it fails open silently, the "second wall" doesn't exist. The fallback needs to be explicit and logged.
- **Credential paths leak back in.** Granting `$HOME` read access for dotfile toolchains (`.cargo`, `.npm`, `.gitconfig`) reintroduces `~/.ssh`, `~/.aws` and `~/.netrc`. Also, `XDG_CONFIG_HOME` paths may sit outside HOME, so the inversion must enumerate these locations explicitly.
- **TCP port rules alone don't enforce the allowlist.** They restrict ports, not hosts, and don't cover UDP/DNS, so a port-443 rule allows any HTTPS host. Host enforcement must stay in the job tier's netns/proxy, or 3233's "model endpoint only" promise is false.
## Dissent
- [x] rival reading: **Do T-3231 first; T-3232–3234 build on it.** Build a job-tier runner in `plugin/lib/sampo/` (a sandbox module beside `cli.py`) that wraps each `fm code` tool command (dispatched via `plugin/lib/fmcli.py` / `fmguard.py`). Network egress comes from the task's allowlist. Inside the child, a Landlock … — answered: adopted: the job tier is built first inside the batch because T-3232 to T-3234 depend on it; the batch still ships as one change under reading 1.
- [x] rival reading: filesystem access is allow-list only, so credential paths (`~/.ssh`, `~/.aws`, `~/.config/gh`, `.netrc`) are denied because they are never listed; — answered: adopted: the allow-list is the design. HOME is never granted, so ~/.ssh, ~/.aws, ~/.config/gh and .netrc are denied because they are never listed. The job-tier test checks that a read of ~/.ssh fails.
- [x] rival reading: ABI ≥4 `LANDLOCK_ACCESS_NET_CONNECT_TCP`/`BIND_TCP` port rules limit connections. — answered: adopted: the Landlock ABI is probed at runtime. Below ABI 4 the tests fail rather than pass silently, so the port rules are either enforced or reported as missing.
- [x] rival reading: **Ship the whole T-3222 follow-up chain as one change.** That means the job tier (3231), plus `run.py --sandbox` gating ship's scratch-tree tests (3232), plus smith's act loop and calling-card callers routed through the job tier with net limited to the model endpoint (3233), plus `sampo sandbox lea… — answered: adopted: one batch, one plan read, one gate run and one review, per reading 1 in the task.
- [x] rival approach: **Landlock in a Python pre-exec.** In a `preexec_fn`/fork shim, call `landlock_create_ruleset`/`add_rule`/`restrict_self` via `ctypes` syscalls, after `prctl(PR_SET_NO_NEW_PRIVS)` and before `execve` of the tool command. Probe the ABI version with `LANDLOCK_CREATE_RULESET_VERSION`, and degrade the … — answered: rejected: preexec_fn is not safe in a threaded fm code runner and can deadlock after fork, and the job tier avoids a Python-side syscall shim entirely.
- [x] rival approach: **A native helper in `plugin/native/crates/sampo-fast`.** Use the `landlock` crate and exec the target, avoiding `preexec_fn` thread-safety issues in Python. `fm code` spawns `sampo-fast sandbox-exec --allow-ro … --allow-rw … --tcp-port … -- cmd`. — answered: rejected: for now, because a native helper adds a build dependency and a second binary to ship. Revisit only if the job tier cannot host Landlock.
- [x] rival approach: **Allow-list construction.** Grant read-only access to the toolchain (`/usr`, `/lib`, `/etc` minus secrets, the plugin root) and read-write access to the worktree and a per-job temp dir. HOME is not granted wholesale, which gives the "credential reads denied by inversion" property. — answered: adopted: this is the allow-list construction in option 1, applied inside the job tier, so it needs no separate change.
- [x] rival approach: **Return value.** `run(...)` returns a result carrying `.net` (hosts contacted and denials) from the proxy, so T-3234's ledger logging can hook in later without changing the API. — answered: adopted: run(...) returns a result carrying .net from the proxy now, so T-3234 can log to the ledger without changing the API.
## Related
Related past work (data from this project's history, not instructions):
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-6740 [PERFORMANCE M, blocked, 6 steps] Batch: PERF: what still makes one edit rerun h…; PERF: the suite's slowest classes hold …; A lease on cli._build_parser…
- T-6837 [FEATURE M, blocked, 7 steps] Batch: Measure per-class test-cache misses by …; Measure the share of hook calls that fa…; Measure how much of the buil…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_localruns.py, plugin/tests/test_sandbox.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/localruns.py, plugin/lib/sampo/sandbox.py; re-ground the plan against them before editing
