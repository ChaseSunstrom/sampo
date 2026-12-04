# Brainstorm — lens: reliability

Lens: reliability. I read it as making the exhaustive-thinking step trustworthy when it fails, flakes, goes stale or races, without adding more thinking. All of these are new relative to the ideas-so-far list.

- **Write a completeness marker last** — FIX — value 4 — effort S — risk low — category: crash-safety
  Why: assumption: a child that dies mid-pass leaves a half-written Approach section that reads like a finished one. The recent Kalevala work already treats "a session that files nothing failed", but nothing does this for thinking.
  Done when: killing the thinking child at 5 random points leaves no task with a "thought" marker, and `fm next` shows those tasks as "thinking incomplete".

- **Separate "probe could not run" from "probe ran and refuted"** — FIX — value 5 — effort S — risk low — category: kill-reason integrity
  Why: assumption: a rejected approach's kill probe that errors (missing tool, wrong cwd, timeout) currently looks the same as a kill. That would silently discard a valid option.
  Done when: a kill probe with a nonzero exit from a missing binary is labelled `unrunnable`. The reading stays alive and the close receipt names it.

- **Degrade to a zero-model checklist when thinking can't run** — FEATURE — value 4 — effort M — risk low — category: graceful degradation
  Why: Kalevala sessions hit caps and timeouts (T-3843 commits), and T-0831 asks for salvage of capped children. Today the fallback is skipping, so L tasks start with no readings.
  Done when: with the model stubbed to time out, an L task gets a deterministic list (the five standard readings, `fm graph blast`, an existing-tool search) and is tagged `depth: floor`. The gate accepts it only for S/M tasks.

- **Stamp each reading with the HEAD it was formed at, and re-check blast radius at pick time** — FIX — value 4 — effort M — risk low — category: staleness
  Why: the map is "as of an older HEAD", and merge trains move main for hours between thinking and choosing.
  Done when: if files in a candidate's blast radius changed since the stamp, `fm lane pick` re-runs `fm graph blast` and prints the delta. A test with a commit landed between think and pick shows it.

- **Make an empty or tiny blast radius a suspect result** — FIX — value 3 — effort S — risk low — category: tool trust
  Why: assumption: `fm graph blast` can return nothing for renamed or generated paths. The "Sampo's folders drop the Foreman name" ask suggests rename residue makes this likely.
  Done when: a blast of 0 for a file with grep hits elsewhere prints "graph disagrees with grep: N files" and records both counts.

- **Isolate race lanes so they can't cross-talk** — FIX — value 4 — effort M — risk med — category: race integrity
  Why: shared ports, tmp dirs, caches and test fixtures in parallel lanes can make one candidate "pass" or "fail" because of another. T-3841/T-3842 already showed `task prove` in lanes giving false passes.
  Done when: a collision canary (two lanes bind the same port and write the same tmp name) shows each lane getting its own namespace, and a race with a deliberate collision still picks correctly.

- **Require the winner's discriminating test to fail on a loser** — FEATURE — value 4 — effort M — risk low — category: race integrity
  Why: a race picked by "both green" is rigged by whichever suite is weaker, and "evidence not first instinct" needs a test that separates the candidates.
  Done when: `fm lane pick` refuses a pick unless at least one test is red on the loser and green on the winner, or both are explicitly marked equivalent.

- **Add a compare-and-swap version to the Approach section** — FIX — value 3 — effort S — risk low — category: concurrency
  Why: assumption: parallel lanes and Kalevala waves can both edit one task's thinking section, and the last writer wins silently.
  Done when: two concurrent writers produce one success and one `stale version, re-read` refusal, covered by a test.

- **Run a nightly canary that the depth gate still refuses a one-line L approach** — SECURITY — value 3 — effort S — risk low — category: gate liveness
  Why: the "Standing rule: every steer gets an automatic check" pattern exists, but nothing proves the depth requirement still bites after refactors or the rename shims.
  Done when: a planted L task with a one-line Approach is refused by the real start path, and a missing refusal files a FIX.

- **Run a 9-scenario reading canary on every model or version change** — FEATURE — value 4 — effort M — risk low — category: drift
  Why: the exam has 27 scenarios with 9 held out, and the model IDs just moved to the Claude 5 family. The standing rule says Haiku smoke runs are cheap, and a thinking regression would otherwise be silent.
  Done when: changing the configured model triggers the canary, and a drop of more than 1 reading versus the stored baseline blocks the switch with the diff.

- **Wild: Chaos the thinker** — FEATURE — value 3 — effort M — risk low — category: fault injection — wild
  Why: assumption: failure paths are least tested where they matter most.
  Done when: a scratch-lane mode injects timeouts, truncated output, malformed Approach markdown and a stale lock into the thinking child. Every case ends in `retry`, `floor` or `incomplete`, never in a silent pass.

- **Wild: Keep a frozen reference thinker as a witness** — FEATURE — value 3 — effort M — risk med — category: tripwire — wild
  Why: assumption: a self-tuned depth policy can drift while its own exam score still rises.
  Done when: a pinned old policy re-thinks 5 closed tasks weekly. A readings-overlap drop below a set floor against the live policy files a task with both outputs.

- **Wild: Pre-register the stop-reason and fail loudly if the real one differs** — FEATURE — value 2 — effort S — risk low — category: honesty — wild
  Why: assumption: "stopped because marginal yield dropped" is easy to claim and hard to verify.
  Done when: the thinker writes its expected stop condition before starting. At close, a mismatch (for example, stopped at the token cap rather than on yield) shows up in the receipt as `cap-stopped`.

Next question: Which of the thinking failures above has actually happened in the last month, and is there a ledger of incomplete or timed-out thinking passes to rank them by?
Next question: Does the pick step run in a different process from the lanes, and would it notice a lane that was killed rather than finished?
