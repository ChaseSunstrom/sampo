# Brainstorm — lens: inversion: how leanness fails or is abused

- **Count displaced tokens, not just injected ones** — FEATURE — value 5 — effort M — risk low — category: measurement
  Why: the ask is "context small", and cache reads are about 70% of all tokens. Cutting a hook's bytes can push the model into extra Read/grep calls that cost more. Assumption: the transcripts show a tool call following each cut.
  Done when: `sampo scorecard` shows, per cut source, injected-bytes delta and follow-up-tool-call tokens delta, and a fixture cut that raises net tokens is flagged.

- **Lint compressed rules for dropped negations** — SECURITY — value 5 — effort S — risk low — category: guard
  Why: shortening resident rules can drop "never", turning a prohibition into a suggestion. The standing steers are full of MUST/NEVER.
  Done when: a test fails if a trimmed rules file has fewer MUST/NEVER/refuse tokens than its parent. A fixture that drops one "never" fails.

- **Detect dark pointers** — FEATURE — value 4 — effort M — risk low — category: skills
  Why: lean routing keeps only pointers resident (skill index, calling cards). If the model never opens a pointer, the capability is silently gone. Assumption: the open events are loggable.
  Done when: a report lists pointers offered N times and opened 0 times in 14 days, and each is demoted or reworded as a task.

- **Isolate one hook's overrun from the Ward's budget** — SECURITY — value 5 — effort M — risk med — category: hooks
  Why: with a shared hook time budget, a slow neighbour (digest, recall) can starve or time out the guard. Fail-closed only helps if the guard gets its slice first.
  Done when: a test slows every non-guard hook to 10× and the Ward still returns a verdict inside its own measured budget.

- **Put toolchain digests in the memo key** — FIX — value 4 — effort S — risk low — category: caching
  Why: memoizing read-only verbs by git tree hash returns stale answers when Python, rustc or a model digest changes without the tree changing.
  Done when: bumping a pinned tool version in a fixture invalidates the cached result, and the cache key is shown by `--explain`.

- **Write filed-or-nothing for capped Kalevala sessions** — FIX — value 4 — effort S — risk low — category: Kalevala
  Why: a spend cap or timeout can truncate mid-write. "A session that files nothing failed" also rewards filing filler to avoid that verdict. Assumption: the session step writes its output in several steps.
  Done when: a killed session leaves no partial file, and a filler detector (duplicate-line rate, entropy) rejects a padded filing in a test.

- **Block agent-reachable lean switches** — SECURITY — value 5 — effort S — risk low — category: guard
  Why: every skip for speed (`SAMPO_NO_*`, size gates, auto-update off, hook-free mode) is a way for a bypass-mode agent to run lean by turning the guard down. Assumption: some of these are readable from the agent's shell.
  Done when: an inventory lists each switch with who can flip it, and the Ward refuses the agent setting any guard-reducing one (test per switch).

- **Ratchet gate-subset kill power** — PERFORMANCE — value 4 — effort M — risk med — category: verification
  Why: faster gates (skipping subsumed tests, affected-only runs) can quietly erode what they catch. The existing mutation tool (`bench guard --mutate`) can measure it.
  Done when: a gate-trimming change fails if the trimmed subset kills fewer mutants than the full suite on a fixed sample of hot functions.

- **Resurrect a cut on its failure's recurrence** — FEATURE — value 4 — effort M — risk low — category: lean
  Why: a lean cut with no memory of what it protected gets re-argued or repeated. Assumption: each cut can name a failure signature.
  Done when: each lean cut writes a tombstone (what it removed, the failure it risks, a probe), and the probe's red state files a restore task.

- **wild — Run a fat control arm** — FEATURE — value 4 — effort L — risk low — category: measurement
  Why: "lean" claims have no baseline, so some resident bytes may be earning their keep. A weekly session on the same closed tasks with everything resident would show whether lean lost anything.
  Done when: a lean-vs-fat report per rule file gives first-time-pass rate and tokens, and any lean loss above a set bar blocks the next cut.

- **wild — Plant a bloat canary to test the alarms** — SECURITY — value 3 — effort S — risk low — category: monitoring
  Why: the scorecard's two-tick rule only matters if it fires. A weekly planted 30 KB injection (in a sandbox) tests whether the alarm catches creeping bloat.
  Done when: the planted bloat produces a task within two ticks, and a missed alarm files a FIX.

- **wild — Tell a lean cheater from real savings** — FEATURE — value 3 — effort M — risk med — category: Kalevala
  Why: Kalevala optimizes what it is scored on. A towers lane rewarded for fewer bytes will learn to hide cost in subagent returns, spill files or later turns. Assumption: the tower has a lean measure it can see.
  Done when: a red-team lane scored only on injected bytes is run, and the net-token and guard checks above catch each trick it finds.

Next question: which lean switch does an agent in bypass mode already control today, and has anyone tried turning it off from inside a session?
Next question: does any lean measure get computed on sessions the user actually runs, or only on the bench?
