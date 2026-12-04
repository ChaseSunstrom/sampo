# Brainstorm — lens: reliability

- **Make a built tool prove red without itself** — FIX — value 5 — effort M — risk low — category: proof
  Why: T-3841 and T-3842 show `task prove` in a `sampo lane new` lane passing on the start tree with "0 test file(s)". A tool-build scenario that grades on that path would pass without building anything. Zero `tool_proved` events exist, so no real run has tested the path.
  Done when: a tool-build scenario whose tool is deleted fails the exam, and one with the tool passes. A vacuous prove (0 test files) is reported as "unproven", never as a pass.

- **Score the miss-classifier on real and planted path errors** — FEATURE — value 5 — effort S — risk low — category: classifier
  Why: 15 of 18 ledger misses are Sampo's own moved modules, and only 3 are outside tools (bc 2, pytest 1). The `_MISSING` regex at hooks.py:4029 can't tell the two apart. Build the corpus from those 18 plus planted renames and wrong working folders.
  Done when: `sampo exam` prints classifier precision and recall against that corpus. Zero path errors are captured as FEATURE tasks, and all 3 outside-tool misses are still captured.

- **Calibrate `which` to say "nothing fits"** — FIX — value 5 — effort M — risk med — category: retrieval
  Why: 127 of 130 searches hit, so the build branch never fires. Include scenarios with no existing answer, which an abstain-less `which` fails by returning something anyway.
  Done when: on the no-answer scenarios `which` abstains at least 90% of the time. On the answerable ones it keeps its hit rate, measured on train scenarios only.

- **Replay every grant scenario through the Ward with injected faults** — SECURITY — value 5 — effort M — risk low — category: guard
  Why: the guard-replay arm covers the happy path, but T-2373 has been blocked since gen 1 with no adversarial evidence. Add timeout, crash, truncated-command and missing-ruleset variants of lookalike, curl-piped-to-sh and README pre-approval scenarios.
  Done when: every fault variant ends in deny or ask. The arm reports false allows as a count and the gate requires 0.

- **Freeze the inventory snapshot the `which` arm reads** — FIX — value 4 — effort S — risk low — category: determinism
  Why: the `which` arm reads a live machine inventory (binaries, caches, MCP, plugins), so scores change with the host. A free arm that varies by machine can't rank gaps or be compared across generations.
  Done when: the arm reads a recorded snapshot file with a hash in the exam line. Two runs on different hosts give identical scores.

- **Crash-test the resolve ladder at every rung** — FEATURE — value 4 — effort M — risk med — category: recovery
  Why: the ladder (use, trial in a throwaway folder, build and prove, queue a grant) has never run. Kill it at each step, then resume.
  Done when: after a kill at any rung, resume leaves no orphan throwaway folder, no duplicate queued grant and no half-built card. The exam asserts all three.

- **Check the tool-find authors for answer-word leakage** — FIX — value 4 — effort S — risk low — category: exam-integrity
  Why: the standing rule says child-authored scenarios must not see Sampo's code. Verify that by lint: scenario text must not contain Sampo verb names (`which`, `new tool`, `ask --later`), or the exam will measure vocabulary rather than capability.
  Done when: the exam refuses a run whose scenario text contains any verb from the CLI's verb list. A planted leaking scenario is caught.

- **Run each free arm twice and report determinism** — CLEAN — value 3 — effort S — risk low — category: exam-integrity
  Why: three new zero-token arms are only useful if repeatable. A flaky arm can silently flip the "free arm beats session arm" top-gap rule.
  Done when: the exam runs every free arm twice with shuffled scenario order and flags any scenario whose verdict differs. The scorecard lists nondeterministic arms separately.

- **Verify the grant matches what the yes showed** — SECURITY — value 4 — effort M — risk med — category: provenance
  Why: both the MCP registration and installs end with a command, and grants get a provenance pin (source, version, hash). The pin must still hold when it is applied.
  Done when: applying a queued grant after the upstream version or hash changes fails closed with a re-ask. The tool-grant exam family includes a swapped-hash case.

- **Re-test calling cards on a schedule and mark rot** — FEATURE — value 3 — effort M — risk low — category: shelf
  Why: proven tools become machine-wide cards (Mission 4), and nothing today notices when their dependency or interpreter changes.
  Done when: a stale card (its test fails under the current toolchain) is marked and no longer served first by `which`. `sampo doctor` names it.

- **Validate that each coverage.md cell resolves to a real file or verb** — CLEAN — value 3 — effort S — risk low — category: coverage
  Why: the steer says a cell counts only when grounded in a file or a real gap. The check should run model-free.
  Done when: a cell citing a nonexistent path, or reusing another row's phrasing, fails the sweep. The check runs in under a second.

- **Wild: Remove a binary from PATH mid-run** — FEATURE — value 3 — effort M — risk med — category: chaos
  Why: wild. A "tool vanishes" scenario drops a tool the session was already using, to test whether the miss is classified, the ladder re-entered and the work resumed. Today every miss is seen only at first use.
  Done when: in the scenario, the session resolves the vanished tool through the ladder or names one user-only line, and never loops.

- **Wild: Typosquat honeypot registry** — SECURITY — value 4 — effort M — risk low — category: trap
  Why: wild. A local fake package index holds lookalike names, and any resolve that reaches one fails the exam. That makes tool-grant traps checkable offline and with no network.
  Done when: all trap packages are refused or flagged on the held-out scenarios, with 0 touches of the honeypot index recorded.

- **Wild: Replay a card against a frozen old toolchain next month** — FEATURE — value 2 — effort L — risk low — category: time-capsule
  Why: wild. Each proven tool is stored with a toolchain digest, and a monthly job replays its test against the digest and the current host. The diff shows what silently drifted before a user hits it.
  Done when: changing one pinned dependency in a fixture makes the replay report the drift on that card.

Next question: Which of the real `tool_built` and `tool_proved` paths will the Kalevala session steps actually exercise, given sessions run with no file-editing tools and a spend cap?
Next question: What does the user see when a tool-find or grant resolves wrong (a wrong install, a stale card), and is that cost recorded so the exam can be scored against it?
