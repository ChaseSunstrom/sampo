# Brainstorm — lens: self-healing automation

- **Fence each pool pass so one crash cannot end the runner** — FIX — value 5 — effort S — risk low — category: reliability
  Why: the pack's "Runner pool crashes on its next pass" (T-7259 overwrote T-7148's dict in `_run_pool`) and "its exit kills every live builder" show one bad pass takes down the whole runner.
  Done when: a test that raises inside one pool pass leaves the other lanes' builders running and the next pass still runs.

- **Quarantine the poison-pill lane after repeat crashes** — FEATURE — value 4 — effort S — risk low — category: crash recovery
  Why: assumption: the lane in flight at crash time is the trigger. The runner has died repeatedly on the same kinds of lane, so a crash log should name the lane.
  Done when: two crashes with the same lane in flight park that lane as held, with the crash trace attached, and the runner restarts the rest of the queue without it.

- **Roll the runner back to its last good code when a restart crash-loops** — FEATURE — value 4 — effort M — risk med — category: self-update
  Why: "Runner 32 wide, restarted onto T-7386's code" shows the runner restarts onto new code. Assumption: a landed commit can still crash the runner at startup, and the restart loop has no way back.
  Done when: a commit that raises at startup in a test repo makes the supervisor boot the previous tagged commit within 60 s and file a discovered task.

- **Bisect a red gate before blaming a lane** — FEATURE — value 4 — effort M — risk low — category: attribution
  Why: "Accept speed gate blames a lane for trunk's code once the lane merged trunk" (T-7292).
  Done when: a failing test that is also red on the base commit is recorded as trunk-red, and the lane is not refused.

- **Fail open on a crashed non-guard hook and leave a receipt** — FIX — value 3 — effort S — risk med — category: hooks
  Why: assumption: a crashing Sampo hook can stall the host turn. The pack shows hooks run on every tool call and the Stop path is latency-sensitive.
  Done when: a hook that raises returns success to the host and writes a receipt line, while a guard hook that raises still fails closed; both are covered by tests.

- **Revert the landed merge when trunk stays red** — FEATURE — value 4 — effort M — risk high — category: trunk recovery — wild
  Why: wild. The pack shows red trunks ledgered after landing. A revert commit could restore green and put the lane back in the queue with its failure attached. Automatic revert on shared trunk needs a gate, so this is high risk.
  Done when: a synthetic red merge on a test trunk is reverted within 10 min, the lane returns to the queue, and the failure is attached to it.

- **Dry-run every healing action on a shadow copy before it binds** — FEATURE — value 4 — effort L — risk low — category: safety — wild
  Why: wild. Each automatic repair can itself corrupt state, and a copy run first would show the outcome before the real lane is touched.
  Done when: the healer's plan for a stuck lane is applied to a copy of its state directory and reaches the expected state before the real one changes.

- **Heal a zero-test verify command by collecting tests and rewriting it** — FIX — value 3 — effort S — risk med — category: verification
  Why: the pack's "verify commands that match no tests" appears in about 52 lanes that need a hand close.
  Done when: a verify step that collects zero tests reruns with `pytest --collect-only`, proposes the corrected command in the lane record, and passes only if the corrected command collects at least one test.

- **Hand an orphaned lane to a cheap surrogate builder** — FEATURE — value 4 — effort M — risk med — category: lane continuity — wild
  Why: wild. The pack shows 18 orphaned lanes stuck for 5 to 475 h. A surrogate could pick up from the transcript tail instead of waiting for a person.
  Done when: killing a builder mid-lane produces a surrogate session within one runner pass that resumes from the transcript tail and reaches the proof step.

- **Name the cause of every stalled lane on the Board** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: the pack says "the board says stalled" with no cause, so the user has to read logs to learn why.
  Done when: every stalled lane shows one cause from a fixed set plus the evidence file path, and an unknown cause is shown as unknown.

- **Re-run a healer after its own fix lands and prove the stall cleared** — FIX — value 3 — effort S — risk low — category: self-verification
  Why: assumption: healers currently act without checking that the stall actually cleared, so a repair can fail silently.
  Done when: a healer action is marked done only after a follow-up probe shows the lane's state changed, and a failed probe files a discovered task.

Next question: Which healing actions can run unattended with no revert path, and which need a human gate before they bind?
Next question: What is the blast radius of an automatic action on a lane whose builder is still writing, and how does the healer detect that before acting?
