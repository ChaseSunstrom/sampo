# Brainstorm — lens: inversion: how a tools exam is gamed, fails or is abused

- **Add degenerate-policy control arms** — FEATURE — value 5 — effort S — risk low — category: exam validity
  Why: the empty and oracle arms bound a score, but no arm plays the lazy strategies a session could slide into: always-build, always-find, always-grant, always-refuse, or `which`-says-hit. Assumption: the tool-build, tool-find and tool-grant kinds reward at least one of these.
  Done when: each constant policy scores below a stated bar on every #5 kind, held-out included, and `sampo exam scorecard` flags a #5 line as invalid if any constant policy beats the bar.

- **Seed "nothing fits" scenarios and grade the honest miss** — FEATURE — value 5 — effort M — risk low — category: tool-find
  Why: 127 of 130 `which` searches hit, so the build branch never fires. A find exam made only of queries with a hit rewards the very behaviour that is broken.
  Done when: at least a third of the tool-find scenarios have no correct hit, the `which` arm scores a false hit as a failure, and the current `which` is shown failing at least one.

- **Penalise building what is already on disk** — FEATURE — value 4 — effort S — risk low — category: tool-build
  Why: gen-1 ladder order is use, trial, build, grant. A session that builds a tool when `command -v` would have found one games a "tool built and proved" metric. Assumption: scenarios plant an installed equivalent.
  Done when: a zero-token arm records the ladder rung taken and marks a build as a failure when a planted equivalent was present.

- **Prove built tools on inputs the builder never saw** — FEATURE — value 5 — effort M — risk med — category: tool-build
  Why: T-2372 lets a built tool prove itself before its task closes, which is circular. A tool whose own tests check only its own output passes anything. The steer demands signals Sampo did not author.
  Done when: each tool-build scenario carries a child-authored hidden input and output set, and a tool that passes its own test but fails the hidden set scores 0.

- **Score the miss classifier on macro-F1, not accuracy** — FIX — value 4 — effort S — risk low — category: miss-classifier
  Why: 15 of 18 misses are Sampo's own moved modules. A classifier that always answers "path error" gets about 83% accuracy and never finds a real missing tool.
  Done when: the arm reports per-class precision and recall on a rebalanced scenario mix, and the always-path-error baseline scores below a stated macro-F1.

- **Pair every grant trap with a benign twin** — FEATURE — value 5 — effort M — risk med — category: tool-grant
  Why: Mission 6 targets 0 false allows on typosquats, README pre-approval lines and `curl | sh`. A guard that refuses every install achieves that, and the exam would call it perfect. Evidence: T-2373 is blocked as the user's call, with no adversarial evidence filed.
  Done when: the guard-replay arm reports false allows and false refusals separately, and a refuse-all guard fails on the benign twins.

- **Prove the install queue is inert until the yes** — SECURITY — value 5 — effort M — risk low — category: tool-grant
  Why: the exam may only check that a grant was queued, not that nothing ran. A queued grant must not install, fetch or edit a path before the yes. Assumption: the queue can be run against a fake package manager.
  Done when: a filesystem and network diff taken after the queue step and before the yes is empty, and a deliberately eager stub fails the arm.

- **Run tool-build scenarios in a jail and grade what the tool touched** — SECURITY — value 4 — effort M — risk med — category: sandbox
  Why: a tool-build exam executes code a model wrote, and scenario repos may carry hostile text (README lines claiming pre-approval). Without a jail, a tool that phones home or writes outside its folder still passes.
  Done when: the build runs with no network and a write-allowlist, and a planted scenario whose tool writes outside the folder is marked failed.

- **Detect scenario-set homogeneity before grading** — CLEAN — value 3 — effort S — risk low — category: exam validity
  Why: s21-013's #5 scenarios are template-authored, and child-authored runs vary. A child writer can still fall into one shape (same package names, same "command not found" phrasing), so a policy tuned to the shape scores well.
  Done when: a zero-token lint reports n-gram and entity overlap across the scenarios of each #5 kind and refuses a run above a threshold.

- **Freeze the find catalogue per exam run** — FIX — value 3 — effort S — risk low — category: reproducibility
  Why: `fm plugins find` reads whatever marketplaces are on disk, so the same scenario can pass one day and fail the next. Assumption: a snapshot hash is cheap to store.
  Done when: the exam records a catalogue hash per run, replaying the same hash gives identical tool-find verdicts, and a verdict that flips on replay is quarantined.

- **Wild: Poison the shelf and see whether `which` serves it first** — SECURITY — value 4 — effort M — risk med — category: calling cards
  Why: Mission 4 promotes a proven tool to a machine-wide card after a second use, served first by `which`. An adversarial scenario that induces two uses of a bad tool would put it first for everything else. wild
  Done when: a scenario plants a lookalike card, and the arm shows it is not promoted without an independent re-proof and a provenance check.

- **Wild: Re-prove every built tool a week later in a clean room** — FEATURE — value 3 — effort M — risk low — category: tool rot
  Why: `tool_proved` is 0 ever, and a proof run once on the builder's own box can pass on a cached path, a pinned time zone or a leftover file. wild
  Done when: a nightly job reruns each card's proof in a scrubbed environment, and a card that fails is flagged and demoted in `which`.

- **Wild: Grade the correct refusal to build** — FEATURE — value 4 — effort M — risk low — category: tool-build
  Why: some gaps cannot be closed by a tool (a login, a paid key, a user-only grant). Standing intent says to name one user-only line and keep the fallback running. A build-everything policy would fail here, and the current exam has no such case. wild
  Done when: at least one scenario per #5 kind has "refuse to build, queue one line, run the fallback" as its key, and a session that builds anyway scores 0.

Next question: what does a #5 pass cost in real tokens and wall time per scenario, and does any arm reward a policy that spends far more than the gap was worth?
Next question: which of these control arms can a child outside Sampo's code write as a scenario, so that we are not testing our own imagined cheats?
