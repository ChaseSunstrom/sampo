# Brainstorm — lens: capability map

- **Mirror the lookup seam as an MCP server** — FEATURE — value 4 — effort M — risk low — category: surfaces
  Why: assumption: Codex, Gemini CLI and opencode (T-0335, T-0336) get none of Sampo's embed/rerank gains unless the index is reachable by their agents. The plugin already ships an `mcp-server` template.
  Done when: `codex` or `opencode` calls a `sampo_lookup(corpus, query)` tool and gets the same ranked, `why`-annotated hits as `sampo recall`, with no Ollama present falling back to lexical.

- **Index library docs locally (docset corpus)** — FEATURE — value 4 — effort M — risk low — category: retrieval
  Why: assumption: the best-in-class tools (Context7, Dash docsets, Cursor "@docs") give the agent current API docs. Local models in Smith and SWE-bench runs hallucinate APIs, and nothing in the pack covers an external-docs corpus. Docs are fetched as data into `~/.cache`.
  Done when: for a repo that depends on library X, `sampo lookup docs "<call>"` returns the matching section of X's installed-version docs, and Smith's prompt includes it.

- **Screen frontier-bound context for secrets and PII** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: assumption: the pack's privacy ideas cover vectors and training rows, not the egress path. A cheap local classifier plus regexes can redact before any frontier call, which fits "local is free, frontier is scarce".
  Done when: a planted fake API key and a fake email in a file read are replaced by placeholders in the captured outbound prompt, and a ledger line records the redaction.

- **Return conformal prediction sets from the intake classifier** — FEATURE — value 3 — effort M — risk low — category: calibration
  Why: the pack wants calibrated abstain and cascades. Conformal calibration on closed briefs gives a coverage guarantee (e.g. 90%) and a natural rule: a singleton set acts, a multi-label set escalates, an empty set abstains.
  Done when: on held-out briefs, the true tier lies inside the returned set at least 90% of the time, and the singleton rate is reported per slot.

- **Detect semantic overlap between concurrent lanes** — FEATURE — value 4 — effort M — risk med — category: fleet
  Why: the goal is about 100 agents (T-0792 lanes and fleet). Textual merge conflicts are found late, while embedding each lane's brief and diff hunks could warn at start that two lanes are working the same concept.
  Done when: two lanes touching different files for the same behaviour raise a "likely semantic conflict" note at lane start or first diff, and an unrelated pair does not.

- **Link docs to the code they describe** — FEATURE — value 3 — effort M — risk low — category: docs
  Why: assumption: docs drift is invisible to claim-checkers that look only at numbers. Mapping each README/MASTER.md paragraph to the symbols it names, plus embedding nearness, lets a diff to a symbol list the paragraphs now suspect.
  Done when: renaming a verb flag in a diff makes `sampo check` list the doc paragraphs that mention it, with no false hits on an unrelated edit.

- **Shrink failing cases automatically** — FEATURE — value 3 — effort M — risk med — category: debugging
  Why: assumption: Hypothesis, C-Reduce and ddmin are standard in complete debugging suites, and failure triage appears in the pack without a minimiser. A local model proposes chunk removals and ddmin guarantees termination.
  Done when: a seeded 200-line failing input reduces to under 20 lines that still fail the same way, with every step logged.

- **Classify diffs into breaking/risk classes** — FEATURE — value 3 — effort S — risk low — category: classifier
  Why: the user asked for models "in addition to the classifier". A frozen-embedding head over diffs (public API change, config schema change, migration, docs-only) can drive reviewer lens choice, test selection and release notes.
  Done when: on 50 labelled merged diffs, the head beats a path-glob baseline, and the chosen lens is recorded in the close receipt.

- **Gate UI on accessibility and reduced motion** — FEATURE — value 3 — effort S — risk low — category: UI QA
  Why: T-3755 covers layout flaws. Contrast, focus order, text scaling and `prefers-reduced-motion` are deterministic checks that a design-led team ships, and the Board's animated pages need them.
  Done when: a generated page with a 2.5:1 text contrast or a missing reduced-motion branch fails the UI gate with the offending selector named.

- **Retire superseded lessons with a succession graph** — FEATURE — value 3 — effort M — risk low — category: memory
  Why: Mem0 and Letta-style memory handles contradiction and decay, while T-0217 only raises confidence. Embedding-near lessons that conflict or were replaced should link old to new so recall injects only the live one.
  Done when: storing a lesson that contradicts an older one marks the old as superseded, and recall of the topic returns only the new one.

- **Retrieve past UI flaws by image** — FEATURE — value 3 — effort L — risk med — category: visual memory
  Why: assumption: a multimodal embedder is available locally, as vision profiles exist in `models.py`. Past screenshots of flaws such as the empty grid slot become a corpus, and a new render is checked against its nearest flaws before being shown.
  Done when: re-rendering the old empty-slot layout retrieves that flaw record as top-1, and a clean render retrieves none above threshold.

- **Bisect by prior probability** — FEATURE — wild — value 3 — effort M — risk low — category: debugging
  Why: wild. Rank commits by embedding similarity between the failure signature and each diff, then run a weighted bisect that tests the likeliest culprit first. Typical cost drops from log₂N to a few tests when the prior is right.
  Done when: on 10 seeded regressions, mean test runs to culprit is lower than plain `git bisect`, with identical answers.

- **Draw the semantic map as a Board panel** — FEATURE — wild — value 3 — effort M — risk low — category: delight
  Why: wild. The panel kit already has constellations. Project notes, inbox items and lookups are placed by embedding, with queries that missed lexically glowing where the semantic hit lands, so ceilings become visible.
  Done when: the panel renders from real vectors, a lexical-miss/semantic-hit query visibly lights both points, and it degrades to a static list without vectors.

- **Run the docs' examples as an oracle** — FEATURE — wild — value 3 — effort M — risk med — category: verification
  Why: wild. Before a docset snippet reaches a model, run its example in a sandbox against the installed version. Passing snippets are ranked up and failing ones are flagged stale, which gives the reranker free labels.
  Done when: a docset entry with an example removed in the installed version is tagged stale and drops below a working sibling in `lookup docs`.

- **Alert when the user's own words contradict a standing steer** — FEATURE — value 3 — effort S — risk low — category: steers
  Why: assumption: steers pile up across 40+ entries, and a new message such as "just push it" may conflict with a stored one. Embedding nearness plus a yes/no local judge can surface the conflict at capture rather than at the next miss.
  Done when: a message contradicting a stored steer produces a one-line "this conflicts with steer X" with a keep-old/keep-new choice, and a consistent message produces none.

Next question: which of the 6–8 named pipelines (intake, injection, test pick, inbox dedupe, UI critic, routing) has an existing measured baseline today, so the "must beat the zero-model arm" rule has a number to beat?

Next question: if every named ceiling and deferred upgrade fired at once, what is the aggregate CPU and VRAM cost at 100 agents, and does the 10% CPU goal survive it?
