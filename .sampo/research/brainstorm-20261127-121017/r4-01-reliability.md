# Brainstorm — lens: reliability

- **Bound every lock hold with a deadline that aborts the holder** — FIX — value 5 — effort S — risk low — category: lock safety
  Why: T-7195: a land that holds the project lock past 5 s makes the runner exit, and the exit kills every live builder. The holder should be the thing that gets aborted, not the pool.
  Done when: a test holds the lock for 30 s during a fake land, and the runner stays up, the builders survive, and the land is marked "lock timeout" with a retry.

- **Crash the runner at every state-write boundary in CI** — FIX — value 5 — effort M — risk low — category: crash recovery
  Why: orphaned lanes sat in "building" for 5 h to 475 h (18 lanes), and T-7284 showed a pool pass overwriting shared state. Crashes between writes are the likely cause, and nothing tests them.
  Done when: a CI job kills the runner after each numbered write in a scripted run, restarts it, and asserts every lane reaches a terminal or resumable state within one pass.

- **Check invariants on every lane transition and quarantine the lane, not the pool** — FIX — value 4 — effort M — risk low — category: state integrity
  Why: a bad transition (for example, "building" with no worktree) currently spreads through the pool. Assumption: the pool survives a single bad lane if its failure is contained.
  Done when: a lane with a forced impossible state is moved to "quarantined" with a reason, and the other 15 lanes keep building in the same run.

- **Bulkhead the pool by work kind** — FEATURE — value 4 — effort M — risk med — category: isolation
  Why: builders, pilots and lands share one 16–32-wide pool, so a slow land or pilot can starve builds. This is why the backlog grew after builders returned.
  Done when: with 8 lands blocked, a new builder still starts within one pass.

- **Add `sampo fsck`, a read-only integrity report of state, git and task store** — FEATURE — value 4 — effort M — risk low — category: integrity check
  Why: state, worktrees, locks and tasks drift apart silently (22 dirty lanes never taken back, leftover ANDON.md files). Each case was found by hand.
  Done when: `sampo fsck` on a seeded broken folder lists each defect once with its fix command, and `--dry-run` changes no files.

- **Diff lane state against git truth on every runner pass** — FEATURE — value 4 — effort S — risk low — category: drift detection
  Why: T-7292 and T-7414 were state that disagreed with trunk for days. Each mismatch between recorded state and git should become a finding.
  Done when: a lane recorded "open" whose tip is already on trunk produces one discovered task on the next pass, and no duplicate on the pass after.

- **Strictly type-check the shared pass state** — FIX — value 3 — effort S — risk low — category: static safety
  Why: T-7284: a gapped bool overwrote a gapped dict in `_run_pool`. A static type check on that state would have caught it before the crash.
  Done when: a deliberately mistyped assignment to the pass state fails the type-check gate.

- **Re-run one lens in twenty and file a finding when verdicts flip** — FEATURE — value 4 — effort S — risk low — category: reviewer reliability
  Why: a lens answered "changes needed" for lanes with no real problem (T-6296 batch; T-7386, T-5960, T-6032). Flipping verdicts show reviewer noise nobody measures.
  Done when: a sampled lens run that disagrees with its original verdict files a finding with both replies attached.

- **Cap each child's memory and file descriptors with rlimits** — FIX — value 3 — effort S — risk low — category: resource limits
  Why: assumption: a runaway builder or lens at 32-wide can exhaust the machine; no per-child limit is recorded in the pack.
  Done when: a child that allocates past its cap is killed alone, and the lane gets "resource limit" as its reason.

- **Race a second runner against the real one to test mutual exclusion** — FEATURE — value 3 — effort M — risk med — category: adversarial testing — wild
  Why: the lock, slot and lease rules are only as good as their tests. A hostile second runner on a scratch clone would test them under real contention.
  Done when: over 1,000 races on a scratch clone, no two runners ever hold the same lane, and each violation is reported with the interleaving.

- **Replay runner decisions from the event journal to prove each pass is deterministic** — FEATURE — value 4 — effort L — risk med — category: deterministic replay — wild
  Why: a pass that decides differently on replay means hidden state or time dependence. Replay would turn "it happened again" into a reproducible case.
  Done when: replaying the last 100 passes from the journal reproduces every decision exactly, or names the first pass that differs and the input it read.

- **Make the runner predict its next pass, and halt the pool when the prediction is wrong** — FEATURE — value 3 — effort M — risk high — category: self-monitoring — wild
  Why: assumption: a surprise (a lane moving that the model said wouldn't) is the earliest sign of a state bug, earlier than a crash.
  Done when: a seeded bug that moves a lane out of its predicted state halts the pool within one pass and files a finding with the prediction and the observed state.

Next question: Which lanes ran with no timeout at all, and what would a per-stage timeout catch that the progress leases and the 5 s lock don't?
Next question: What does the runner write on every exit path, including a SIGKILL, and can a next start prove from disk alone which lanes it owned?
