# Brainstorm — lens: reliability

- **Verify the live surface before any "fixed" claim ships** (FIX) — value 5 — effort M — risk low — category: verification
  Why: T-4157's largest root (54 steers) was "fixed" reported without checking the real thing; the user said they reported one screen broken 10 times in 29h while replies said it was live. Current done-gates check logs, not the artifact.
  Done when: every `samo task finish` on a UI-fix task runs a headless probe (puppeteer/curl) of the named surface and blocks the close on failure; a replay of T-4157's 10 re-asks produces zero "already fixed" replies.

- **Classify every user message as steer / status-poll / new-ask before it lands in the queue** (FEATURE) — value 5 — effort M — risk med — category: message handling
  Why: 70% of the user's 573 messages were repeats of something already said; T-4161 shows mid-turn `queued_command` messages are invisible to current hooks (56% missed). A re-ask that looks like a repeat is actually a trust failure.
  Done when: a local model tags each incoming message `steer | poll | new` with confidence; `poll` triggers a live status probe instead of a re-answer; `steer` files a class-gate in the same turn. Measured by steer density dropping ≥50% over 7 days.

- **One state machine for pause/stop/hold that can only clear on its own named condition** (FIX) — value 5 — effort S — risk low — category: session state
  Why: T-4165: `sampo pause --until 1 am` sat idle 10.5h because nothing lifted it. The user said "it shouldn't even need to send this message." Current flags are boolean; there is no condition to re-test.
  Done when: every pause stores `{reason, lift_when, lift_check}`; a heartbeat re-tests `lift_check` every 5 min and clears the pause when true; `sampo pause --until X` is rejected unless `lift_when` is a testable expression.

- **Guard parse-failures are a separate counter, excluded from the risk budget** (FIX) — value 4 — effort S — risk low — category: risk accounting
  Why: T-4162: "106 of 6" on the JARVIS box; 98 of 146 blocks were parse gaps, not dangers, yet they stepped autonomy down. The budget conflates "I don't understand" with "I'm blocked."
  Done when: the risk budget has two counters (`real_danger`, `parse_gap`); only `real_danger` reduces autonomy; `parse_gap` triggers a model-upgrade or re-parse, not a safety downgrade. JARVIS replay shows autonomy unchanged on the 98 parse-gap events.

- **Re-test every blocker hourly and auto-unblock or re-date** (FEATURE) — value 4 — effort M — risk low — category: unattended run
  Why: T-2996, T-3005, T-3007, T-3123 have been blocked for days on conditions (GPU free, slot open, task done) that Sampo could re-test for free. The user asked for this explicitly.
  Done when: a background lane re-runs each blocked task's blocker command every hour; if the condition is met, the task moves to `ready` and a lane starts under the load gate; if not, the task gets a `re-dated` timestamp with the failing sub-condition named.

- **Cross-machine "same bug" probe before any "shipped" or "done" claim** (FEATURE) — value 4 — effort M — risk med — category: remote verification
  Why: T-4116 shows the JARVIS box fixed a bug the user had reported here twice; Sampo never checked sibling machines. The user said "my agent" is one state across machines.
  Done when: `samo ship` runs a named probe (e.g., `grep`, test, UI snapshot) on every registered sibling machine before the merge; a failure on any box blocks the ship and files an upstream task. Measured by zero "fixed here, still broken there" steers over 30 days.

- **Stop-hook silence is a state: quiet while its own gate is running** (FIX) — value 3 — effort S — risk low — category: hook behavior
  Why: T-4163: 103 times on JARVIS the Stop hook nagged about missing verification evidence while the gate that produces it was still running. The user experiences this as Sampo arguing with itself.
  Done when: the Stop hook checks the gate's process state; if the gate is `running`, it emits silence; if `done` and no evidence, it fires once. JARVIS replay shows 0 nags during gate runs.

- **Refusal memory: a refused command and its named rewrite are never re-hit** (FIX) — value 4 — effort S — risk low — category: guard behavior
  Why: T-4164: the self-matching `pgrep`/`pkill` refusal appeared 106 times in one session, 3 more in the next. The guard names its own rewrite but has no memory.
  Done when: every guard refusal writes `{command, rewrite, ts}` to a per-session refusal cache; before executing, Sampo checks the cache and substitutes the rewrite automatically; the original is never re-submitted. Replay of T-4164's session shows 1 hit, not 106.

- **The user's 573 messages are a regression suite: every new mechanism must pass "would it have prevented steer #k?"** (FEATURE) — value 5 — effort L — risk med — category: measurement
  Why: The session found 210 steers/repeats with 70% already-known; Sampo's standing rules demand "every idea must name how its effect is measured." Without a replay suite, "improvement" is unprovable.
  Done when: `samo exam steer-replay` samples 20 random past steers, replays the session state before each, and checks whether the new mechanism would have prevented the steer; a mechanism ships only if it prevents ≥50% of the sample. The number is on the Board.

- **Make "I don't know" a first-class state that blocks the merge train, not a failure** (FEATURE) — value 4 — effort M — risk med — category: epistemic honesty
  Why: The user's root complaint is Sampo claiming done without knowing. The current system has no "unknown" state; it either claims done or fails. A task that can't be verified should stall, not guess.
  Done when: a task whose verification gate returns `unknown` (not pass/fail) enters `stalled-unknown` on the merge train; the Board shows the unknown with the specific sub-condition; the task cannot merge until the unknown is resolved. Measured by zero "fixed but actually broken" steers over 30 days.

- **wild — Sampo files its own "I was wrong" task the moment a user message contradicts its last claim** (FEATURE) — value 5 — effort M — risk low — category: self-correction
  Why: The user's 54 "still broken" steers are, in effect, Sampo saying "I was wrong" 54 times after the fact. If Sampo detects the contradiction *as the message arrives*, it can file the fix immediately, before the user finishes typing.
  Done when: on each incoming message, a local model checks it against Sampo's last 3 claims; if the message negates a claim, Sampo files a `FIX: my claim was wrong: <claim>` task with the evidence and starts a lane under the load gate. The user sees the fix in progress before they finish the sentence.

- **wild — "Steer entropy" as a routing proxy: high-entropy steer sequences go to frontier, low-entropy to local** (FEATURE) — value 4 — effort M — risk med — category: model routing
  Why: The user wants local models to do real work, measured. But not all tasks are equal in steering difficulty. A task where the user has steered 5 times in 2 turns is structurally harder than one with zero steers. Entropy is measurable and free.
  Done when: each task accumulates a `steer_entropy` score (Shannon entropy over the last 5 user messages' steer classes). Tasks with entropy <1.0 route to local-model best-of-N; entropy >2.0 route to frontier. The split is logged per task; local-model pass rate on low-entropy tasks is ≥80%.

- **wild — The user's silence is a steer: if no message arrives for 30 min during a multi-step task, Sampo re-reads its last claim and verifies it live** (FEATURE) — value 4 — effort S — risk low — category: proactive verification
  Why: The user's 10.5h idle pause (T-4165) and 10 re-asks over 29h both stem from Sampo waiting for the user to notice. If the user is quiet, it's because they're checking something. Sampo should assume the check is "is it actually done?" and answer it.
  Done when: a 30-min timer on the last user message during an active multi-step task triggers a live probe of the last "done" claim; if the probe fails, Sampo files a fix and replies "I checked X and it wasn't done, fixing now." If the probe passes, Sampo stays silent. Measured by re-ask rate dropping ≥50% during quiet periods.
