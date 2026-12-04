# Brainstorm — lens: bold bets

- **Put a threat model in the finish line** — FEATURE — value 5 — effort M — risk low — category: security
  Why: gen-0 §2 #4 says a finished version is "best-in-class", but no idea above makes security part of what "finished" contains. Security is the thin category. Assumption: goals are captured as a structured finish-line file.
  Done when: for a goal like "add webhook intake", `sampo goal plan` emits a threat-model section (assets, entry points, abuse cases). Each abuse case becomes a plan milestone with a runnable check, and the tower can't be DONE with one unchecked.

- **Make tower DONE require a security sweep** — FEATURE — value 5 — effort M — risk low — category: security
  Why: the pack shows DONE rules for zero-examined sweeps and two clean sweeps, but nothing makes secrets, dependency and authz checks a precondition. Assumption: existing finders can be reused for these checks.
  Done when: a tower with a planted hardcoded token in its output reports `stopped: security-sweep` instead of DONE, and the stop is logged with the file and line.

- **Attest done-marks from a verifier session can't forge** — SECURITY — value 4 — effort M — risk med — category: integrity
  Why: sessions that file "done" for plan steps are the same writers that benefit from it, and the plan carries a climb across days. A separate verifier process holding a key outside any session's reach would re-run each step's check and sign the mark. Assumption: a key file readable only by the driver's uid.
  Done when: hand-editing a plan step to done without a valid signature makes the next tick mark it unverified, and the tower resumes that step.

- **Add an attack-surface ratchet** — SECURITY — value 4 — effort M — risk low — category: security
  Why: the idea list has lean ratchets and guard-corpus ratchets, but the entry-point count itself isn't measured. Surface means verbs, hooks, sockets, writable paths and units installed. Growth here (e.g. the update and install paths just added in T-3874) is exactly where security fails quietly.
  Done when: `sampo scorecard` prints the surface count per category. A merge that raises it without a one-line justification in the task Close field fails the ship gate.

- **Run an abuse-case exam on tower-built features** — FEATURE — value 4 — effort L — risk low — category: exam
  Why: the exam plants defects in existing repos, but nothing asks towers to build security-sensitive things (auth, upload, webhook, shell-out) and then attacks the result. Assumption: tool-less children can author the scenarios, as the standing rule requires.
  Done when: 6 scenarios exist, with a held-out third. Each has a hidden exploit test that must fail against a correct build, and `sampo exam` reports per-vulnerability-class pass rates.

- **Carry security lessons across goals** — FEATURE — value 4 — effort M — risk low — category: memory
  Why: a vulnerability found in one climb currently dies with that tower. The plan should start with checks drawn from every class found in earlier goals touching the same stack.
  Done when: after goal A closes with a path-traversal finding, the plan for a new file-serving goal B lists that class as a milestone with a probe, citing A.

- **Keep a risk-acceptance register with expiry** — FEATURE — value 3 — effort S — risk low — category: security
  Why: "done" currently has no way to say "done except these known risks". Silent acceptance is how unfinished security work gets buried. The register makes it explicit and time-boxed.
  Done when: a DONE report lists every accepted risk with owner and expiry date. An expired entry reopens the goal through the hourly tick.

- **Gate dependencies a climb adds** — SECURITY — value 4 — effort M — risk low — category: supply chain
  Why: the standing rules reject supply-chain compromise, yet a multi-day climb can add packages with no review step. A gate checks typosquat distance, maintainer age, install scripts and licence, and requires a stated reason in the plan.
  Done when: a session step that adds a package named one edit away from a popular one is refused with the reason, and a passing add writes a manifest line to the task.

- **Require a user touch to loosen a finish line** — SECURITY — value 3 — effort M — risk med — category: authority
  Why: "fence the finish line against loosening" is listed as an idea but the pack shows no mechanism that a session can't bypass. A passkey or typed-confirm outside any session's reach would be one.
  Done when: lowering a done-when check or removing a milestone fails unless a fresh confirmation from the user's terminal exists. Raising or adding one needs none.

- **Time an assume-breach drill** — SECURITY — value 3 — effort M — risk low — category: resilience
  Why: no idea above measures detection speed. A drill hijacks a sandbox session mid-climb and checks how long until Ward, the egress manifest or a canary notices. Assumption: a scratch lane can host the drill safely.
  Done when: the drill reports time-to-detect and undo for 5 compromise types, and the scorecard tracks the median over drills.

- **Wild: Run a hostile twin tower in a sandbox** — FEATURE — value 4 — effort L — risk med — category: red team
  Why: wild. A twin is given the finished goal as its target and must produce one working exploit before the first tower may claim DONE. The twin never sees the first tower's plan, only the product.
  Done when: a planted flaw in a finished sandbox goal is caught by the twin, and the first tower reports `stopped: exploited` with the reproducer.

- **Wild: Open a bounty window before every DONE** — FEATURE — value 3 — effort M — risk low — category: assurance
  Why: wild. For 24 idle hours, cheap local models earn credit only for a reproducible break of the finished goal. A clean window raises confidence; a hit reopens the goal automatically.
  Done when: a DONE goal shows its bounty-window result (attempts, hits) on the morning card, and a hit files a FIX with the reproducer.

- **Wild: Watch shipped goals against new CVEs** — FEATURE — value 3 — effort M — risk low — category: post-finish
  Why: wild. Each finished goal ships an SBOM. A feed from an offline advisory snapshot compares it nightly and reopens the goal as a lease expiry with the advisory attached.
  Done when: planting a known-vulnerable pinned version in a finished sandbox goal reopens it within one tick, naming the advisory.

Next question: which writable paths can a Kalevala session reach that change what DONE means (plan files, sweep rules, check commands), and does a single check cover them all?
Next question: what does the user consider a security failure of a climb (leaked secret, merged exploit, unexpected network call), and are those the events the scorecard counts?
