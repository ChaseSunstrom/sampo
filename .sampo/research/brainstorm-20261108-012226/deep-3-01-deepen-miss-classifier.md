# Brainstorm — lens: deepen: miss-classifier

- **Build one labelled miss corpus from the ledger, then freeze it as the classifier's answer key** — FEATURE — value 5 — effort M — risk low — category: miss-classifier
  Why: 18 current `capability_miss` rows, 15 are Sampo's own renamed modules, 3 are outside tools (bc, pytest). Every other idea here needs labels. Weak-label from the next command (a successful `which X`, a `cd`, an install) and the ledger's later `miss_resolved`, with hand review of disagreements.
  Done when: `sampo exam misses` loads ≥150 labelled rows (ledger plus archive) with a recorded label source per row, and a test fails if a label is edited without a reason line.

- **Replace the `_MISSING` regex with a zero-token multi-class classifier (path, rename, missing-tool, header/lib, shim trap, stale-session, needs-hands)** — FEATURE — value 5 — effort M — risk med — category: miss-classifier
  Why: hooks.py:4029 `_capability_miss` fires on three stderr strings, and 15/18 hits were not capabilities. It captures nothing for path errors and misses classes like "No version is set for command python" and a missing `-dev` header.
  Done when: on the frozen corpus, macro-F1 ≥ 0.85 with per-class recall printed, and the hook routes path/rename misses to a debug note and captures no FEATURE task for them.

- **Make the confusion matrix a standing, scored exam row on child-authored scenarios** — FEATURE — value 4 — effort S — risk low — category: exam
  Why: s21-013 is template-authored and grades no #5 kind. Have a tool-less child write misses in languages the regex wasn't built for (Go, Nix, Java, Haskell), held out, and print path-vs-capability confusion in `sampo exam scorecard`.
  Done when: the scorecard prints a matrix on ≥12 held-out child-authored misses, with macro-F1 as the headline, not accuracy.

- **Escalate low-margin calls to Haiku, then Sonnet, and log the tie-break** — FEATURE — value 3 — effort S — risk low — category: miss-classifier
  Why: the zero-token classifier will be unsure on ambiguous stderr; the cold-read rule already uses Haiku-then-Sonnet. Only the margin band costs tokens.
  Done when: calls under the margin threshold invoke Haiku, the tie-break rate is under 10% of misses on the corpus, and each escalation records both verdicts.

- **Self-heal renames: turn a classified "rename" miss into an automatic fix, not a note** — FIX — value 4 — effort M — risk med — category: self-repair
  Why: 8 `helpers`, 2 `fmguard`, 2 `sampo` misses are Sampo's own moved modules (the foreman→sampo rename continues, T-3874 mods/ paths). A rename class can look up git history (`git log --follow`) and the shim table and name the new path or module in one line.
  Done when: replaying the 15 internal misses gives the correct new location for ≥13, with 0 captured as FEATURE tasks.

- **Gate the classifier with a mutation check so no edit loosens it** — SECURITY — value 3 — effort S — risk low — category: exam
  Why: the open question on tower-writable files that change behaviour. The classifier and its corpus must not be loosenable by the same edit; `bench guard --mutate --flip` already exists (T-3273).
  Done when: flipping any threshold or label-map constant in the classifier makes at least one corpus test fail, with 0 survivors listed.

- **Classify from process evidence (strace/exit codes/PATH snapshot), not just stderr** — FEATURE — value 3 — effort M — risk med — category: miss-classifier
  Why: a wrong working folder and a missing binary read alike in stderr. Compare the PATH, cwd and `command -v` at miss time to separate "not installed" from "not here". Assumption: the hook can cheaply capture them.
  Done when: on 20 cwd-error scenarios the evidence-based class beats the stderr-only class by ≥10 points of recall.

- **Feed classes into `sampo which` so "nothing fits" fires** — FEATURE — value 4 — effort M — risk low — category: tool-find
  Why: 127 of 130 searches hit, so the build branch never triggers. A missing-tool class should set a score floor and say "nothing fits" below it, which starts the build ladder.
  Done when: a `which` on a real missing-tool miss returns "nothing fits" and starts the trial step; on the 3 outside-tool misses at least 2 reach the build or grant branch.

- **Wild: Miss weather report — a daily class mix that retunes the whole tower** — FEATURE — value 3 — effort M — risk low — category: self-improvement — wild
  Why: assumption: the class mix (e.g. 83% internal rename) is a signal about Sampo's own health. When one class passes a bar for two ticks, the hourly tick files a task (as `sampo scorecard` does), e.g. a rename storm after the folder rename.
  Done when: a seeded rename burst makes the tick file exactly one task naming the class and its top three modules.

- **Wild: Pre-mortem the miss — classify the plan's commands before they run** — FEATURE — value 5 — effort L — risk med — category: foresight — wild
  Why: Mission 2 wants needs seen from the plan. Run the same classifier over a planned command's tokens against the live inventory, so "this will be a missing-tool miss" shows before the step, using the corpus as training.
  Done when: on 30 held-out plans, ≥70% of later-occurring misses were flagged before running at ≤10% false flags.

- **Wild: Miss immunization — every classified miss becomes a replayable regression scenario automatically** — FEATURE — value 4 — effort M — risk low — category: exam — wild
  Why: the idea "replant fixed Sampo-internal renames as classifier scenarios" generalises: each miss that resolves is redacted into a scenario with its fix as the key, so the exam grows from real failures Sampo didn't author.
  Done when: closing a task with a `miss_resolved` event adds one redacted scenario, and the count appears in the next scorecard.

- **Wild: Cross-machine miss library — a signed, opt-in table of "this stderr means install X" shared across Sampo users** — FEATURE — value 3 — effort L — risk high — category: tool-grant — wild
  Why: assumption: many users hit the same misses. Local-only until the user turns it on; entries carry provenance and go through the grant guard, never auto-install, since T-2373 is unresolved and typosquats are the threat.
  Done when: with the setting off nothing leaves the machine (a test asserts no network call), and with it on a lookup returns a pinned package plus its hash.

- **Add a needs-hands class that names the one human line, with the fallback running** — FEATURE — value 3 — effort S — risk low — category: tool-grant
  Why: MCP login and physical gaps can't be solved by Sampo; the Seed wants one user-only line with the fallback in use, never a command handed over.
  Done when: a login-required miss yields one queued line plus a running fallback, and the exam row for needs-hands passes on its scenarios.

Next question: Which stderr formats (non-English locales, wrapped shells, container logs) does the corpus never see, and does the classifier fail safe to "unknown" rather than guess?
Next question: When the classifier is right but the resolve step still never runs, is the blocker the trigger, the build, or the proof, and where in the `miss_resolved` pipeline can it be measured?
