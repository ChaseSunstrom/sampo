# Brainstorm — lens: blind spots

- **Register every external default Sampo assumes, with a probe** — TEST→ use FIX — value 5 — effort M — risk low — category: assumptions
  Why: the num_ctx bug (T-3753) was Ollama's 2048/4096 default silently cutting prompts, and the pane colour #262626 (T-1217) is Claude Code's behaviour. Question missed: "which third-party default does this code rely on without having checked it?" Nothing lists them.
  Done when: `sampo assumptions` lists at least 15 entries (Ollama defaults, llama.cpp loader support, Claude Code paint and hook limits). Each has a one-command probe, and a changed upstream default turns one red in the nightly run.

- **Log prompt tokens against window on every model call** — SECURITY→ use FIX — value 5 — effort S — risk low — category: truncation
  Why: T-3753 was found by the user, not by Sampo. The same class covers the 10 KB hook budget and notes trimmed mid-sentence (T-3690).
  Done when: each local or frontier call records tokens sent and window, flags anything above 90%, and a test sends an oversize prompt and sees the flag in the ledger.

- **Census every decision site by intelligence type** — CLEAN — value 4 — effort M — risk low — category: capability map
  Why: "does Sampo not natively use embeddings?" (T-3761, T-3765) came because no map showed which decisions are rule, lexical, embedding, classifier or frontier. Question missed: "for each decision Sampo makes, what kind of mind makes it, and was that chosen or inherited?"
  Done when: `sampo decisions` prints each decision site (intake tier, test selection, lesson injection, reviewer lens, model routing…) with its current type and the measure that justifies it. Unmeasured ones are marked.

- **Require a tripwire name on every closed FIX** — FEATURE — value 5 — effort M — risk med — category: regression
  Why: the CPU complaint (T-3757) was "fixed 600 tasks ago", and nothing stopped it returning. Question missed: "which fixed problem has no automatic way to come back loudly?"
  Done when: `sampo task finish` on a FIX refuses without a probe id or an explicit "none, because…". `sampo doctor` lists the FIXes with no probe.

- **Inventory every surface the user first sees, and gate each** — FEATURE — value 4 — effort M — risk low — category: visual QA
  Why: the empty grid slot beside TESTS (T-3755) and the crowded pane were caught by the user. Question missed: "which output reaches the user's eyes with no automatic look at it?"
  Done when: a manifest lists Board panels, the pane, the site, README render, CLI close receipts and the morning card, each with a render or snapshot check. A seeded empty-slot defect fails the gate.

- **Cluster benchmark failures into Sampo gap tasks** — FEATURE — value 4 — effort M — risk low — category: benchmarks
  Why: T-3748 asks to improve Sampo "from what local models do" on SWE-bench and Terminal-Bench, but nothing turns failed traces into backlog items. Question missed: "where is Sampo graded by someone else's yardstick, and who reads the failures?"
  Done when: after a bench run, failures are embedded and clustered, and each cluster over a size threshold files one captured task citing its trace ids.

- **Stamp each guard with a cost-and-regret card** — FEATURE — value 3 — effort M — risk low — category: guards
  Why: the risk budget needed a typed off switch (T-3752). The user fought a guard, not a bug. Question missed: "which guard costs the user more than it saves?"
  Done when: each guard card shows blocks, user overrides, false-refusal rate and CPU. Any guard above a regret threshold is flagged in `sampo doctor`.

- **Add time-boxed overrides that restore themselves** — FEATURE — value 3 — effort S — risk low — category: user control
  Why: `/fm-risk off` is permanent until retyped, and users forget. Assumption: users want "off for this task or 2 h".
  Done when: `/fm-risk off 2h` lapses on its own, logs both transitions, and the morning card names what ran unguarded.

- **Derive each purpose-routing choice from a measured score** — CLEAN — value 4 — effort M — risk low — category: routing
  Why: T-3750 added purposes from model cards (claims), not from Sampo's own exam. Question missed: "is this choice a measurement or a vendor claim?"
  Done when: `for_purpose` shows each model's source (card or measured) and date. Card-only entries are flagged and queued for the exam.

- **wild — Score how predictable each of the user's asks was from the repo** — RESEARCH — value 4 — effort M — risk low — category: meta
  Why: assumption: most recent asks had no precursor signal such as a TODO, ponytail or failing metric. For the last 50 asks, a local model searches the pre-ask repo state for a precursor. The asks with none define what Sampo can't see.
  Done when: a report gives the predictable fraction and groups the unpredictable asks by missing signal type, each producing a new detector task.

- **wild — Run a weekly stranger session on a fresh repo with no GPU** — FEATURE — value 4 — effort M — risk low — category: cold start
  Why: assumption: first-run stumbles are invisible to someone fluent. A throwaway agent installs Sampo cold, does a small task, and records every moment it would have had to ask or stall.
  Done when: a weekly stumble list is filed as tasks, and the count trends down.

- **wild — Keep a leaderboard shadow of other agents on the same benchmark slice** — FEATURE — value 3 — effort L — risk low — category: benchmarks
  Why: nothing compares Sampo to anyone outside its own exam. Publicly reported scores for rival harnesses on the T-3746/T-3747 slices sit next to Sampo's own, refreshed monthly.
  Done when: `sampo bench standing` prints Sampo+model against the cited external scores and flags any slice where Sampo trails.

Next question: Which constants (k=7, 4 votes, 5-letter stems, 110-char cuts, 10 KB) were picked by guess and never measured, and can the replay bench tune them?
Next question: When the user reads Sampo's answer, what do they check by hand that Sampo could check first?
