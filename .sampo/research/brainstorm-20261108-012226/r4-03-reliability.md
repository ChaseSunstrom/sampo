# Brainstorm — lens: reliability

- **Report held-out verdicts with an interval, and make "regressing" need n** — FIX — value 5 — effort S — risk low — category: statistics
  Why: 12 held-out scenarios over 4 kinds is 3 per kind. `--regressing N` and the scorecard's top-gap rule would fire on one flipped scenario, so Kalevala would spend session arms on noise.
  Done when: a kind with fewer than 6 held-out scenarios prints `ungraded (n=3)` with a Wilson interval, and a unit test shows a 1-of-3 flip cannot trigger `--regressing`.

- **Fuzz the live miss hook's regex and output handling** — SECURITY — value 4 — effort S — risk low — category: hook robustness
  Why: `_MISSING` in hooks.py:4029 runs on stderr from every failing Bash call. Huge stderr, binary bytes, ANSI, or a pathological line could stall every hook. The pack's hook-bench ideas cover latency, not hostile stderr.
  Done when: a fuzz test feeds 1 MB lines, NULs and nested-quote strings and the classifier returns within a fixed time budget, falling open without raising.

- **Run the arms under hostile process environments and require identical verdicts** — FIX — value 4 — effort S — risk low — category: determinism
  Why: the arms are meant to be zero-token and reproducible. Set-ordering under different `PYTHONHASHSEED`, a different locale or TZ, or a different cwd are classic flake sources, and "Run each free arm twice" doesn't vary them.
  Done when: one test runs every arm under 3 seed/locale/TZ combinations and the verdict bytes are equal, or the diff names the unstable arm.

- **Tolerate a torn `exam.jsonl` and report it** — FIX — value 4 — effort S — risk low — category: crash safety
  Why: a Kalevala session killed at its cap, or a timeout booked at the cap, can leave a half-written last line. If the reader chokes, the scorecard and the next round fail with no explanation. Assumption: appends aren't atomic today.
  Done when: a test truncates the file mid-record and `sampo exam scorecard` still prints, skipping the torn line and printing `1 torn record skipped`.

- **Give each exam run its own output directory with a single merging writer** — FIX — value 4 — effort M — risk med — category: concurrency
  Why: waves of K sessions per tower plus lanes can run exams at once, all writing the root exam files. Locks exist in general, but nothing here gives #5 runs isolation.
  Done when: two exam runs started simultaneously both finish and their records appear exactly once each in the merged scorecard.

- **Gate every exam run on a built-in known-answer canary** — FEATURE — value 4 — effort S — risk low — category: arm health
  Why: a silently broken arm (an import error swallowed to fail-open) would score a clean 0 findings that looks like a pass. Adding one known-positive and one known-negative scenario per arm means a dead arm is distinguished from a healthy zero.
  Done when: patching an arm to return nothing makes `sampo exam` exit non-zero with `arm X failed its canary` before any grading.

- **Version the scenario schema and replay old scenarios through a migration** — CLEAN — value 3 — effort M — risk low — category: durability
  Why: the Sampo rename and `sampo update` migrations touch names (`fm`/`sampo`, helper modules) that scenarios and answer keys cite. An old scenario that cites `fm which` would turn into a false miss-classifier hit.
  Done when: a frozen s21-era scenario file loads, migrates, and grades identically before and after a simulated rename.

- **Fail loudly when the child author returns thin or broken output** — FIX — value 4 — effort S — risk low — category: authoring yield
  Why: tool-less children return truncated JSON when capped. A kind with 2 valid scenarios would still produce a graded line.
  Done when: malformed output is quarantined with a reason, one retry runs on a different model, and a kind below its minimum valid count shows `authoring failed` rather than a score.

- **Race the resolve ladder against a mid-run change in the environment (wild)** — FEATURE — value 4 — effort M — risk med — category: TOCTOU
  Why: assumption: `which` finds a tool, then the step runs seconds later. A tool-less author can write a scenario where the binary, cache or MCP server is gone by then. This is the realistic way a "resolved" miss reopens.
  Done when: a scenario removes the tool between plan and use, and the ladder re-resolves once and reports `lost mid-run` rather than failing on the original error.

- **Run an exam under a read-only HOME, a full disk and a skewed clock** — FIX — value 3 — effort M — risk low — category: degraded host
  Why: the trial folder, calling cards and ledger all need writable space. Today the failure mode is unknown, and an unwritable ledger could turn into a false pass.
  Done when: each degraded condition yields `unproven: <reason>` on every affected scenario and none yields a pass.

- **Let a third-family judge settle arm-versus-oracle disagreements and file the minimal repro (wild)** — FEATURE — value 3 — effort L — risk med — category: self-diagnosis
  Why: when an arm contradicts the oracle on a child-authored scenario, either the scenario or the arm is wrong, and today a human or session has to guess. A cheap different-family judge sees only the scenario and the arm output, not Sampo's code.
  Done when: a seeded contradiction yields one filed task naming scenario-fault or arm-fault with a repro command, and a held-out scenario is never shown to the judge.

- **Run a daily synthetic miss through the real hook as a dead-man's switch (wild)** — SECURITY — value 3 — effort M — risk low — category: liveness
  Why: the standing intent says a capability counts only if real sessions reach it. The classifier can rot silently after a rename (15 of 18 misses were already Sampo's own moved modules).
  Done when: a throwaway session emits a fake "command not found" and the ledger shows the matching note within a minute, otherwise the next `sampo doctor` names the hook as dead.

- **Check stderr dialects for CI-only and Windows/WSL shells (wild)** — FEATURE — value 2 — effort M — risk low — category: coverage
  Why: assumption: the classifier is tuned on Linux bash strings. A cold read of other shells' phrasing ("is not recognized as an internal or external command", fish's "Unknown command") would show where it silently returns nothing.
  Done when: a fixture of 10 dialect strings each classifies as missing-tool or path-error, and unknown shapes are logged as `unclassified` rather than dropped.

Next question: What does the exam do when the machine under test has no network, no Ollama and no `claude` on PATH, and does each #5 verdict say which of those it assumed?
Next question: Which of the free arms' failures would a real user see first: a missing note, a wrong note, or a slow hook?
