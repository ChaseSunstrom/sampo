# Brainstorm — lens: user value

- **Resolve the user's own vocabulary before listing readings** — FEATURE — value 4 — effort S — risk low — category: intake
  Why: asks are dense with project terms (close, lane, tower, train, Ward, moon, shim) that each have two or three senses. Assumption: some of the misreads that later become FIX tasks are term collisions, not missing angles.
  Done when: an `ambiguous` scenario using "close" (task close vs lane close) lists both senses, picks one from a glossary built from the user's messages, and the glossary hit appears in the Approach section.

- **Split a dense ask into numbered parts at intake** — FEATURE — value 5 — effort M — risk low — category: intake
  Why: T-3874 arrived as one paragraph and was split by hand into parts 1–3 (update verb, auto-update, install.sh). T-3857..T-3867 are also multi-clause. Each part should get its own done-when, order and dependency before work starts.
  Done when: a 3-clause ask yields 3 child briefs with distinct done-when lines and a stated order, and the parent closes only when all three do.

- **Put a paste-and-see demo line in every Approach** — FEATURE — value 4 — effort S — risk low — category: verification
  Why: the user keeps finding gaps themselves ("A running session never learns a skill…"). A single command with its expected output lets them confirm in 10 seconds without trusting prose. Assumption: most S/M tasks have such a command.
  Done when: closing a task refuses if its Approach has no runnable demo line, or records a stated reason for none. The line is run at close and its output is stored.

- **Quote the user's own steer in each kill reason** — FEATURE — value 3 — effort S — risk low — category: traceability
  Why: ~60 standing steers exist, and rejected options are most convincing when killed by something the user said. Assumption: a kill that cites a steer is easier to trust and to overturn.
  Done when: for a scenario where a steer rules out an option, the kill line names the steer's date and quotes its clause. A kill with no citation is flagged as a judgment call.

- **Show a mock transcript of the finished behaviour before building** — FEATURE — value 4 — effort M — risk med — category: preview
  Why: the user's UI/CLI asks are about how something looks and reads (update output, install.sh "✓ done, • skipped, ! needs you"). A drafted transcript is cheaper to reject than a built feature.
  Done when: an M/L CLI task writes a mock of its output to the brief. A cold read compares it to the user's words, and the built output matches the mock's structure in a test.

- **Promise wall-clock time, not tokens** — FEATURE — value 3 — effort S — risk low — category: expectation
  Why: the user's complaints are about waiting and stalls (hours with no ship, lanes stuck unmerged), not token counts. Assumption: "thinking ≤4 min, then a provisional plan" is the number they care about.
  Done when: each thinking pass prints a minute budget by tier, stops at it, and the close receipt shows actual vs promised minutes.

- **Coach the user's phrasing, privately** — FEATURE — value 3 — effort M — risk med — category: user model
  Why: the same classes of ask keep needing rework. Assumption: a one-line template ("name the surface, the failure you saw, the number") would cut re-asks. wild
  Done when: after 10 closed tasks, `sampo coach` prints at most 3 phrasing patterns that correlated with reopen or split, each with the task ids. It is silent when there is no signal and never injected into a session.

- **Flip the decision after the fact with one verb** — FEATURE — value 4 — effort M — risk med — category: control
  Why: the user steers often ("Rename Foreman to Sampo…", plugin ids). If the loser is parked as a lane, "I want B" should cost minutes. wild
  Done when: `sampo flip T-n B` promotes the parked B lane, re-runs the task's gates, and records the flip as a steer. The A lane is parked with its kill reason.

- **Cross-harness plan diff** — FEATURE — value 3 — effort L — risk med — category: second opinion
  Why: Sampo already drives Codex, Gemini CLI and opencode. A plan from another engine is a cheap, truly independent reading source. wild
  Done when: for L tasks, a tool-less plan from a second engine is diffed against the primary Approach. Only the disagreements are shown, and at least one exam scenario's missed reading is recovered this way.

- **Explain "use what exists" as a how-to, not a closure** — FEATURE — value 3 — effort S — risk low — category: answers
  Why: dropped items such as "premise outdated: a land close already reuses the train gate's pass" leave the user with a closed task and no usage line. The reason to stop is only valuable if they can act on it.
  Done when: a task closed as "exists" ends with the verb, flags and file path that already do it, and an exam `exists` scenario scores the usage line.

- **Publish a worked "how Sampo thinks" example** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: the README is moving to real screenshots and diagrams (readme-visuals ask). One real task, with its readings, killed options and probe results, is something the user can show others. Assumption: they want this.
  Done when: the site has a page generated from a real closed task's decision tree, with redactions, and `sampo doctor` flags it stale after 60 days.

- **Wild: a "second reader" voice note for L tasks** — FEATURE — value 2 — effort M — risk low — category: devices
  Why: the user reviews on a phone and in the morning. A 30-second spoken or card summary stating "chose X over Y because Z, unsure about W" lets them veto an L plan without opening the repo. wild
  Done when: an L task's plan produces a ≤90-word card with exactly one named uncertainty, and a reply of "no" re-opens the task.

- **Count rework the user avoided, honestly** — FEATURE — value 4 — effort M — risk med — category: proof of value
  Why: the user asked whether Sampo earns its tokens, and cache reads are 70% of spend. Assumption: the best evidence is the rate at which a deeper pass changed the shipped answer and that answer survived.
  Done when: `sampo scorecard` prints "thinking changed the answer on N of M tasks, K survived 30 days", counting only changes with a recorded before and after. The two-tick rule applies before it files a task.

Next question: How many of the user's last 50 reopened or split asks were misreadings of a project term, compared with a missed sibling case, and does the answer set the order of the first two ideas?
Next question: Does the user want to be shown thinking at all on S tasks, or only the cases where it changed the answer?
