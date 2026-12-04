# Brainstorm — lens: bold bets

- **Make the plan a Makefile, with `make -jK` as the wave runner** — CLEAN — value 4 — effort M — risk med — category: durability
  Why: assumption: the driver hand-rolls crash resume, ordering, parallelism and "step done" bookkeeping. A target whose stamp file is the filed artifact gets all four from an existing tool. "Files nothing" becomes "target not produced", and `-jK` is SESSION_K.
  Done when: on a fixture tower, `kill -9` of the driver mid-round followed by a rerun runs only the targets that have no stamp.

- **Tune session concurrency like TCP congestion control** — PERFORMANCE — value 4 — effort S — risk low — category: scheduling
  Why: the user hand-changed SESSION_K from 2 to 4 the day Claude Code lost its 5-hour window. The next limit change should not need a human. Add K on clean waves, halve it on 429 or limit signals, and cap it by the spend limit.
  Done when: a fake `claude` that returns 429 above K=3 makes K settle at 3 within 10 steps, then climb again once the 429s stop.

- **Jail every session step with Landlock** — SECURITY — value 4 — effort M — risk med — category: sandbox
  Why: Kalevala sessions read repo text that may be hostile, and the kernel here is hardened. Today the guard is "no file-editing tools". Each step would declare its write set, and the kernel would enforce it, including a network allowlist. Assumption: Landlock is available (ABI ≥4 for the network rules).
  Done when: a planted step that writes outside its declared set, or connects to a non-API host, is refused by the kernel, booked as a "jail" failure, and the Ward suite still passes.

- **Count only filings that survive dedupe and a premise check** — FIX — value 4 — effort S — risk low — category: anti-gaming
  Why: the rule "a session that files nothing failed" rewards junk. Five restatements of existing catalogue items currently count as success.
  Done when: a session filing 5 near-duplicates is booked failed, and one filing 1 verified novel item passes.

- **Pipeline generations: start the next brainstorm while the sweep runs** — PERFORMANCE — value 3 — effort M — risk med — category: wall-clock
  Why: the steps run in series (seed, missions, critique, drift, sweep), and the climb spans days. The next generation's idea-gathering step does not depend on the sweep's verdict, only on its inputs.
  Done when: a 3-generation fixture finishes at least 25% faster than serial, and a red sweep discards the speculative output with a recorded reason and no stray files.

- **Make each Kalevala step a library skill, routed by filed-rate per model** — FEATURE — value 4 — effort M — risk low — category: skills
  Why: T-3858 asks for skill use measured and routed for every model, and Kalevala already picks "the cheapest model that does it". Step prompts as indexed skills let one measurement serve both. A step moves to a cheaper model after N passes and back after a failure.
  Done when: `sampo skills stats` shows filed-rate per step per model, and a fixture step is demoted and then promoted by the rule.

- **Hold the machine awake only while a session is in flight** — FIX — value 3 — effort S — risk low — category: reliability
  Why: assumption: a suspend mid-session shows up as a wall-clock timeout, which is "booked at the cap" and counts toward the two-failure hold. Take a `systemd-inhibit` lock per step and release it between steps.
  Done when: a step that spans a simulated suspend is not charged as a timeout, and no inhibitor is left behind after the step exits.

- **Run an off-box dead-man's switch for the whole tower** — FEATURE — value 3 — effort S — risk low — category: liveness
  Why: GitHub got no code for over 10 hours on 2026-11-07 and nothing noticed. On-box alarms die with the box. A scheduled GitHub workflow can open an issue if `main` is stale for 36 hours while the queue is non-empty.
  Done when: with the fixture clock advanced and no commits, the workflow opens exactly one issue and then stays quiet until a commit lands.

- **Give each session role a small persistent notebook** — FEATURE — value 3 — effort S — risk low — category: agents
  Why: headless one-shot sessions forget what the sweeper, critic and drift reader saw last round, so the same false positives recur. Each role gets a capped, use-pruned file (2 KB) injected at the start of its step.
  Done when: a role that marked a pattern as noise in round 1 does not file it in round 2, and the notebook never exceeds its cap.

- **Expose the tower as an MCP server** — FEATURE — value 3 — effort M — risk med — category: surfaces
  Why: assumption: the user also works from Codex, Gemini CLI and the phone. `tower.status`, `tower.next` and `tower.file` let any harness join the climb through the same validated filing path.
  Done when: an MCP client calls `tower.file` and the item lands through the filing gate, with a malformed call rejected.

- **Wild: Use rival tools' user complaints as the finish-line oracle** — FEATURE — value 4 — effort M — risk med — category: market
  Why: the "best-in-class" capability list is guessed by a model. The public issue trackers of Claude Code, Codex, opencode and aider hold what real users beg for. Mine them (fetch only, nothing sent) into the tower's gap input. wild.
  Done when: the next Seed cites at least 5 distinct tracker complaints, each with a link, and each is either filed or recorded as already covered.

- **Wild: Trial a steer on a shadow tower before it becomes standing** — FEATURE — value 4 — effort L — risk med — category: steering
  Why: the steers list is long and some interact, such as the K change and the budget rules. Apply a candidate steer to a copy, run one capped round, and show the user the difference in filed items, spend and holds before accepting. wild.
  Done when: `sampo steer trial "<text>"` prints a side-by-side summary and changes no live state.

- **Wild: Climb around the user's calendar** — FEATURE — value 2 — effort M — risk low — category: scheduling
  Why: assumption: the user has a local .ics. Run heavy waves during meetings and sleep, and wind down before focus blocks, with the .ics read locally and never sent anywhere. wild.
  Done when: with a fixture calendar, no wave starts within 10 minutes of a focus block, and a running wave is allowed to finish its current step but starts no new one.

Next question: how many tower steps in the last month were retried or held only because of the host (suspend, limits, a restart), as opposed to a bad prompt?
Next question: what is the smallest check an outsider could run on a "done" tower that the tower itself cannot reach?
