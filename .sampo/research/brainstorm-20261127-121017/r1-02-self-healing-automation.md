# Brainstorm — lens: self-healing automation

- **Hold the project lock as a lease the runner can outlast** — FIX — value 5 — effort S — risk low — category: runner lock
  Why: T-7195: a land holding the project lock past 5 s makes the runner exit, and that exit kills every live builder. Assumption: the lock is a plain file lock with no owner or heartbeat, so the runner cannot tell a slow land from a dead one.
  Done when: a fake land holding the lock for 30 s leaves the runner and every builder running, and the runner waits on the lease instead of exiting.

- **Detach builders from the runner's lifetime** — FIX — value 5 — effort M — risk med — category: runner supervision
  Why: T-7195 again: builder processes die with the runner. Restarting the runner should not be a fleet-wide kill.
  Done when: `kill -9` on the runner leaves its builders running, and a restarted runner adopts them by lane id without relaunching them.

- **Turn resume_cause into a table of pilot reasons** — FIX — value 4 — effort S — risk low — category: lane recovery
  Why: 8 lanes whose pilot reason reads "changes needed … after N fix round" miss resume_cause's string match and stay stuck. Pilot reasons are free text, so every new wording is a silent miss.
  Done when: a test maps every reason the pilot can emit to a resume action, and an unmapped reason fails the test instead of being skipped.

- **Snapshot dirty worktrees into a WIP commit and resume them** — FIX — value 4 — effort S — risk med — category: lane recovery
  Why: 22 lanes with uncommitted files are never taken back. The uncommitted work is usually a builder's last edits, so it is recoverable but gets abandoned.
  Done when: a lane with a dirty worktree gets a `wip:` commit on its own branch, and the runner resumes it on the next pass without a human.

- **Climb a recovery ladder before parking a lane** — FIX — value 4 — effort M — risk med — category: recovery policy
  Why: 5 lanes sit at the recovery cap and 12 are blocked, and nothing acts on either group or files a task. RECOVERIES_MAX = 2 is the only rung.
  Done when: a lane at the cap moves through rebase, then a re-brief, then a filed `discovered` task, and no lane stays parked with no owner for more than one runner pass.

- **Classify denied tool calls as infrastructure errors, not verdicts** — FIX — value 5 — effort S — risk low — category: pilot reliability
  Why: E: the lens reviewers' Read and Grep calls are silently denied outside the allowed dirs, and the cheap lens then answers "changes needed" by default. That pushes lanes into exception on a sandbox problem, not a code problem. Filed as T-6296 and still planned.
  Done when: a lens run with a denied tool call is marked infra-error and re-run with the lane directory added, and a denial alone never produces a "changes needed" verdict.

- **Re-run stale audits when the tip moves** — FEATURE — value 4 — effort S — risk low — category: close gates
  Why: C: audits go stale after the tip moves, and the close then needs a human to re-run them. That is part of the ~52 hand closes.
  Done when: an audit whose recorded tip differs from the current tip reruns during close and records pass or fail, with no hand step.

- **Fill NUMBERS for hot-path lanes by measuring them** — FIX — value 3 — effort S — risk low — category: speed gate
  Why: F: a lane touching hooks.py or lanes.py with an empty NUMBERS line blocks with no prompt back to its builder. T-7386 is stuck on this.
  Done when: a hot-path lane with an empty NUMBERS line gets a measured line from the bench within one runner pass, or a builder prompt that names the missing field, and never a silent block.

- **Let a dead-ended lane re-enter when trunk moves** — FIX — value 3 — effort S — risk low — category: train retries
  Why: D: train.EXCEPTION_TRIES = 3 dead-ends a lane at one tip for 45 minutes with no follow-up, even after trunk has changed underneath it.
  Done when: a dead-ended lane re-enters within one runner pass after trunk's tip changes, and the 45-minute cooldown applies only while the tip is unchanged.

- **Refuse zero-test verify commands and name the likely one** — FIX — value 3 — effort S — risk low — category: verify commands
  Why: C: some verify commands match no tests, so a lane passes with nothing proven. Assumption: the repo's manifests and test layout are enough to guess the right command.
  Done when: a verify command that collects zero tests fails the close loudly and includes a discovered candidate command in its message.

- **Archive leftovers from merged lanes instead of keeping them alive** — FIX — value 3 — effort S — risk med — category: lane cleanup
  Why: C: ANDON.md and ignored or uncommitted files keep merged lanes open. Deleting them outright would lose evidence.
  Done when: a merged lane's leftovers move to a dated backup folder, the lane closes, and restoring the backup brings the files back byte for byte.

- **Wild: Build an immune memory of repairs** — FEATURE — value 4 — effort M — risk med — category: learned repairs
  Why: wild. Many failures here repeat the same causes (T-7414 and the lock-held-past-5-s case are the same family). Each time one is repaired by hand, the signature and the fix are lost.
  Done when: a seeded repeat of a recorded failure signature closes with zero model calls and a line naming the earlier repair.

- **Wild: Triage each stuck lane with a local model and a whitelist** — FEATURE — value 4 — effort M — risk med — category: local triage
  Why: wild. The lead currently reads stuck lanes by hand hours or days later. A local model could name one likely cause and pick one action from a fixed list.
  Done when: every lane parked for more than two hours gets a one-line diagnosis and one whitelisted action, and the action runs only if it is on the list.

- **Wild: Run a scheduled fault drill on a scratch clone** — FEATURE — value 3 — effort M — risk low — category: resilience drills
  Why: wild. Recovery paths are only exercised by real incidents, and the incidents above show several were never tested.
  Done when: a nightly job kills the runner, holds the lock and denies one tool call on a scratch clone, then reports the time to full recovery.

Next question: Which of these recovery paths has ever run successfully on a real lane, and which only exists as code that no test or incident has reached?
Next question: When a self-heal action works, how does Sampo later learn that it worked, and is that signal kept anywhere a future run can read?
