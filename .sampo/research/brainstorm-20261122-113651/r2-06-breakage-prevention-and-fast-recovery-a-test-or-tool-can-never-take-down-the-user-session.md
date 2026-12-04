# Brainstorm — lens: breakage prevention and fast recovery: a test or tool can never take down the user session

- **Isolate every model tool run in a disposable clone with a hard resource and time ceiling** (FEATURE) — TYPE: PERFORMANCE — value 5 — effort L — risk low — category: containment
  Why: Evidence — a shared cargo target dir parked 16 lanes; disk fell to 2.6 GB; 10 GB of worktrees; a `Popen` mock with pid=1 reached `os.killpg` and killed the user’s desktop three times. The guard is keyed to `cwd` and has a confinement hole; a single-quoted `awk` with `>` was misparsed as a state write. Every tool call should run in a throwaway copy with cgroup/rlimit caps (CPU, memory, files, disk) and a strict timeout, so a rogue process, runaway build, or malformed command cannot touch the real session or other lanes.
  Done when: a deliberately hostile tool call (e.g., `rm -rf /`, a fork bomb, or a 100 GB file write) fails within its sandbox, leaves the user session and other lanes untouched, and the lane is quarantined with a receipt.

- **Make every apply a two-phase commit with a content-hash precondition and automatic rollback** (FEATURE) — TYPE: SECURITY — value 5 — effort M — risk med — category: apply-safety
  Why: Evidence — a WIP merge committed conflict markers into `cli.py`, causing a `SyntaxError` that turned 77 test classes red and parked the lane for hours. Land restarts drop queued closes; 60 merged lanes left open. No apply should touch trunk until a dry-merge on a shadow clone passes a fast smoke check (syntax, shape tests, one representative test class). If the post-apply check fails, the system auto-reverts and files a task.
  Done when: injecting a known-bad patch (with a syntax error) into a test lane causes the apply to be rejected or auto-rolled back within seconds, with no red classes on trunk and a task filed naming the culprit.

- **Refuse all merges and commits that contain conflict markers, unresolved TODOs, or known-bad syntax** (FIX) — TYPE: SECURITY — value 5 — effort S — risk low — category: merge-gate
  Why: Evidence — conflict markers committed into `cli.py`; 77 test classes red; 11+ lanes parked on conflicts in giant shared modules. A 2-second AST/grep scan for `<<<<<<<`, `>>>>>>>`, `SyntaxError`, and unbalanced brackets at the pre-apply gate would have caught this. The gate should be non-negotiable and run before any model review.
  Done when: a test lane containing a conflict marker or a `SyntaxError` is rejected at the pre-apply gate with a one-line fix suggestion, and no human or reviewer turn is consumed.

- **Hermetically isolate every lane’s build and test cache by default** (FEATURE) — TYPE: PERFORMANCE — value 4 — effort M — risk low — category: cache
  Why: Evidence — `test_fast_equiv.Passthrough` flakes when two checkouts share `~/.cache/sampo/cargo-target`; a stale binary by mtime parked 16 lanes. Two checkouts sharing one cargo target dir is a root cause. Every lane should get its own isolated cache directory (or a pinned, content-addressed cache) so that one lane’s build artifacts never pollute another’s.
  Done when: running the same test class in two concurrent lanes produces identical results and no cross-lane flake; a mutation in one lane’s cache does not affect the other.

- **Run a module-scoped shape canary before every train, not after** (FEATURE) — TYPE: PERFORMANCE — value 4 — effort S — risk low — category: preflight
  Why: Evidence — shape tests (no module-level regex in hook modules, no heavy import on the hook path) are not run by lanes touching those modules; found hours later. Trunk reds that are actually lane-introduced should be caught before the gate, not after. A 5-second canary that imports every touched module and checks for top-level side effects should run at the pre-apply gate.
  Done when: a lane that introduces a module-level regex in a hook module is rejected at pre-apply with a pointer to the offending line, and the gate does not start.

- **Tie cache reaping and disk care to live free disk, not a fixed cap** (FIX) — TYPE: PERFORMANCE — value 4 — effort S — risk low — category: disk
  Why: Evidence — disk fell to 2.6 GB free once from cargo caches; 65 GB of kith lane folders under a 91 GB cap while the disk has 5 GB free. The cap is a static number, not a response to actual pressure. A policy daemon should monitor free disk and reap caches (in LRU order) when free space drops below a threshold, with a receipt naming what was reaped and why.
  Done when: with 5 GB free, the daemon reaps at least 10 GB of caches within 60 seconds, and the lane that caused the pressure is flagged; no lane is parked for disk-full.

- **Journal all land closes and worktree leases for reboot replay** (FEATURE) — TYPE: FIX — value 4 — effort M — risk low — category: recovery
  Why: Evidence — the machine rebooted twice; the land restarted itself after each train; a restart dropped queued closes (60 merged lanes left open, 10 GB of worktrees). Every close and lease should be journaled to an append-only log before the action is taken, so a restart can replay the pending closes and reclaim the worktrees.
  Done when: a hard reboot (or `kill -9`) during a land leaves a state where `sampo recover` re-closes all 60 lanes and reclaims all worktrees within 5 minutes, with no orphaned files.

- **Parse command intent as an AST before guard decisions, and return a machine-applied fix patch with every refusal** (FIX) — TYPE: SECURITY — value 4 — effort M — risk med — category: guard
  Why: Evidence — a single-quoted `awk` with `>` was misparsed as a state write; guard false refusals force the lead to write scripts to dodge them. The guard should parse the command as an AST (not a regex on the string) and, when it refuses, emit a corrected command that would pass, so the agent can apply it without a human turn.
  Done when: the `awk` command that was misrefused is either allowed (because it is a read, not a write) or a corrected variant is emitted that the agent can apply without a human turn; no guard false-deny leads to a hand-written script.

- **Wild — Run a "chaos day" that injects faults into a sandboxed clone and auto-recovers** (FEATURE) — TYPE: PERFORMANCE — value 3 — effort L — risk med — category: resilience
  Why: Assumption: the user would value a standing exam that proves the system can survive the worst-case failures it has actually seen. A nightly job on a sandboxed clone injects faults (disk full, kill -9 on the land, a bad patch with conflict markers, a fork bomb in a tool run, a cache corruption) and checks that the system recovers within a time budget. Failures are auto-filed as tasks with a replay receipt.
  Done when: a chaos day run injects five known fault classes and the system recovers from all of them within 30 minutes, with zero manual interventions and a receipt showing each fault and its recovery path.

- **Wild — A "dead-man’s switch" that halts the pipeline cleanly if the lead session dies** (FEATURE) — TYPE: SECURITY — value 4 — effort M — risk low — category: resilience
  Why: Evidence: the lead session was killed twice by the reboot; builders were killed (19 lanes of unsaved work); the recovery required the lead to re-read every brief. A resident local process (on the JARVIS box) should own the pipeline’s liveness: if the lead session stops sending a heartbeat, the dead-man’s switch halts all lanes, preserves their state, and files a task. The pipeline does not run "zombie" lanes that can corrupt trunk.
  Done when: killing the lead session (`kill -9`) causes the pipeline to halt within 30 seconds, preserve all lane states, and file a task; no lane commits to trunk after the lead is gone.

- **Wild — Give every user-session health metric a live tripwire that pauses heavy work before it breaks the session** (FEATURE) — TYPE: SECURITY — value 3 — effort M — risk low — category: session-safety
  Why: Evidence: the `os.killpg` with pid=1 killed the user’s desktop three times. A rogue process in a lane or a tool run can take down the user’s entire desktop. A tripwire that monitors user-session health (process count, memory, CPU, disk I/O) and pauses all heavy Sampo work when the session shows stress (e.g., process count > N, memory > M) would prevent a lane from taking down the user.
  Done when: a deliberately hostile tool run (e.g., a fork bomb) that would have killed the user’s session is paused by the tripwire before the session degrades, and the lane is quarantined with a receipt.

- **Auto-resume parked lanes when their blocker clears, with a fresh baseline** (FEATURE) — TYPE: PERFORMANCE — value 4 — effort M — risk low — category: recovery
  Why: Evidence: 16 lanes parked for a flake class; 11+ lanes parked on conflicts; a flake class parked every lane for a class red in all subset trees. Parked lanes are a source of confusion and wasted work. When the blocker (a flake class, a conflict, a trunk red) clears, the system should auto-resume the parked lanes with a fresh baseline (re-baseline against the new trunk) and a compact receipt, so the lead does not have to manually re-queue them.
  Done when: a flake class that parked 16 lanes is fixed; the 16 lanes auto-resume within 5 minutes, re-baseline against the new trunk, and continue without a human turn.

- **Tag every lead chore turn with the missing command, and compile three repeated chores into tested commands** (CLEAN) — TYPE: CLEAN — value 3 — effort S — risk low — category: lead-efficiency
  Why: Evidence: the lead spends most turns on chores (review rounds, five audit texts, plan-gate retries, re-queuing, flake diagnosis, disk care, scripts to dodge guard false refusals). If every chore turn is tagged with the command that would have automated it, and three repeated chores are compiled into tested commands, the lead’s context shrinks and the pipeline gets faster.
  Done when: after three runs of the same chore (e.g., "re-queue parked lane"), a tested command is emitted and the lead’s next run uses it; the lead’s context shrinks by at least 20%.

- **Wild — A "blackstart" protocol that recovers the entire pipeline from zero, with no human intervention** (FEATURE) — TYPE: PERFORMANCE — value 4 — effort L — risk med — category: recovery
  Why: Evidence: the machine rebooted twice; the land, builders, and brainstorm were all killed; recovery is one `sampo recover` but every builder must be relaunched by the lead, which re-reads its brief from scratch. A blackstart protocol should be able to recover the entire pipeline (land, builders, lanes, worktrees) from a clean state (no state folder, no worktrees) in under 5 minutes, with no human intervention.
  Done when: a full wipe of the state folder and worktrees, followed by `sampo blackstart`, recovers the entire pipeline (all lanes, all worktrees, the land) in under 5 minutes, with no human intervention and no data loss.
