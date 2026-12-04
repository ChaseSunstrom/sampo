# Brainstorm — lens: reliability

- **Ship a 200-line rescue drain that runs without the main runner** — FEATURE — value 4 — effort M — risk med — category: recovery
  Why: wild. When serve.py or a pool pass is broken, the lanes sit still until someone hand-fixes code. A tiny standalone script that only lands green tips already in lanes, reads the same state files, and refuses anything it does not understand would keep trunk moving while the runner is down.
  Done when: with serve.py's import deliberately broken, the rescue drain lands one green lane and refuses one red lane, and both outcomes appear in the land log.

- **Give every runner generation a fencing epoch that stale writers must present** — FIX — value 4 — effort M — risk med — category: concurrency
  Why: assumption: an old runner that survived a restart, or a builder that outlived its runner, can still write lane state after the new runner has taken over. Compare-and-swap catches the write only if the stale writer rereads first.
  Done when: a test starts runner epoch 2, replays a write from epoch 1, and the write is rejected and logged with its epoch.

- **Gate every launch on disk and inode headroom** — FEATURE — value 4 — effort S — risk low — category: resources
  Why: assumption: 16 to 32 worktrees, each with build output and bytecode, can exhaust disk or inodes. A full disk fails builds in ways that look like code failures and fill the refusal backlog.
  Done when: with the headroom floor set above free space, the runner parks new lanes with the reason "disk", files one discovered task, and starts them again once space is freed.

- **Make every wake and captured finding idempotent by content hash** — FIX — value 4 — effort S — risk low — category: capture
  Why: the lead has re-filed the same finding several times across lanes (T-7231 and T-7244 read as near-duplicates of earlier asks). A runner retry after a crash can also file a second copy.
  Done when: replaying the same finding twice produces one task and one wake, and the second call prints the existing task id.

- **Keep a last-known-good copy of every state file and fall back on parse failure** — FIX — value 4 — effort S — risk low — category: durability
  Why: a corrupt or half-written JSON state file currently blocks the whole runner, not just the lane that owns it. Atomic rename prevents most tears but not disk-level corruption or a hand edit gone wrong.
  Done when: corrupting one lane's state file makes the runner read the previous copy, mark the lane "restored from last-known-good" on the Board, and keep the other 15 lanes running.

- **Give the supervisor a restart-or-stop exit-code contract** — FEATURE — value 4 — effort S — risk low — category: supervision
  Why: assumption: systemd restarts the runner on every exit, including the deliberate "drained, do not restart" exit. The runner has no way to say which kind of exit it made.
  Done when: the runner exits 0 after a drain and 75 after a crash, the unit's restart policy is set to restart only on 75, and a test checks both codes.

- **Quarantine flaky tests by comparing repeated runs** — FEATURE — value 4 — effort M — risk med — category: test reliability
  Why: assumption: a test that goes red on one run and green on the next blocks lanes at random. Lanes that fail for that reason get refused and then sent back to builders, which is wasted spend.
  Done when: a test that flips across three repeat runs of the same tree is tagged flaky, a task is filed with its failure log, and a lane that fails only on that test lands with the flag recorded on its verdict.

- **Publish runner liveness as a git ref every minute** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: wild. A dead runner is only visible on the machine running it. A ref updated from any clone shows the heartbeat to the user's other machines and to the LAN box, with no server.
  Done when: killing the runner makes the ref's timestamp stop advancing, and a clone on another machine shows it as stale within 3 minutes.

- **Recover the whole pipeline from a sealed daily snapshot with one command** — FEATURE — value 4 — effort M — risk med — category: recovery
  Why: wild. Repeated state bugs (orphaned lanes, dirty worktrees, stale locks) each have a hand fix. One sealed, verified daily snapshot of state plus the lane refs would reset everything to a known point in one step.
  Done when: `sampo restore --date` on a scratch clone rebuilds the lane table and every lane's tip matches the snapshot, and the restore prints what it discarded.

- **Let the runner's own bugs fail forward into a filed task, not a stalled pool** — FIX — value 3 — effort S — risk low — category: fault isolation
  Why: a single exception in one pool pass already crashed the runner (T-7284), and the pass with the bug stops every lane behind it. Fencing the pass limits the blast radius but does not turn the crash into work.
  Done when: an injected exception in one pass files a discovered task with the traceback and the other lanes in that pass still advance.

- **Batch every state write into one fsynced flush per pass** — CLEAN — value 2 — effort S — risk low — category: durability
  Why: assumption: many small writes per pass amplify fsync cost and widen the window where a crash leaves the state files disagreeing with each other.
  Done when: a pass makes exactly one fsync per state directory, and a kill at any point in the pass leaves the files mutually consistent on restart.

Next question: Which of these failures has actually happened in the last month, and which only exists in the code? That decides which of the above to build first.
Next question: When the runner, the land and a builder disagree about a lane's state, which one does the Board believe, and does the user know?
