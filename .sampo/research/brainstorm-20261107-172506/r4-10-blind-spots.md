# Brainstorm — lens: blind spots

Each idea below is tagged with the class of ask the pack says was missed, and the question a brainstorm should have asked to catch it.

- **Backtest every brainstorm against past misses** — FEATURE — value 5 — effort M — risk low — category: meta-quality
  Why: eight asks (T-3748 to T-3765) were not predicted. Question: "Would this slate have contained the last 20 things the user had to say?" Scoring each slate on recall of past misses puts the lens on a number, so the user's pushback is no longer the only measure.
  Done when: `sampo ideas --backtest` prints the share of the last N missed asks a slate covers, and a slate under the floor is flagged.

- **Diff installed assets against wired assets** — FEATURE — value 5 — effort S — risk low — category: utilisation
  Why: the user asked "does Sampo not natively use embedding/reranking models?" while three embedders sat installed. Question: "What does this box have that no code path calls?" The census covers `ollama list`, llama-server endpoints (such as a rerank route), tree-sitter, ripgrep, GPU headroom and CPU threads. Each is marked wired, benched, routed or idle.
  Done when: `sampo assets` lists every installed model or tool with its call sites, and an unused one is an open item.

- **Treat interrogative asks as gap reports** — FEATURE — value 4 — effort M — risk med — category: intake
  Why: "how come you never…?" and "does sampo not…?" were real FEATURE asks phrased as questions. Question: "Which user questions are disguised requests?" Intake would answer from the ledger (why not, and when it was last considered) and also file the gap with a sibling sweep.
  Done when: on a 20-message replay of the user's questions, at least 90% of the disguised asks are filed and every answer cites a task id.

- **Map each capability to an external yardstick** — FEATURE — value 4 — effort M — risk low — category: measurement
  Why: the steer on signals Foreman didn't author, and SWE-bench and Terminal-Bench already running. Question: "What public benchmark would embarrass this capability?" Retrieval gets a BEIR or MTEB slice on Sampo's own corpora, classification a held-out public set, and so on.
  Done when: every row in the capability grid names a yardstick or a recorded "none exists", and `sampo exam` reports each once.

- **Translate the user's feeling words into calibrated lints** — FEATURE — value 4 — effort M — risk med — category: UI quality
  Why: "crowded", "only 2 instead of all 9" and "empty grid slot" were all caught by the user, not the agent. Question: "Which adjectives does this user use for failure?" Each word (crowded, empty, slow, noisy) becomes a metric such as density, blank-cell ratio or panel count versus the declared count, with a threshold fitted to the screens they complained about.
  Done when: replaying the three past UI complaints trips the matching lint on the "before" screens and not on the accepted "after" screens.

- **Capture what the user sees, not what the agent built** — FEATURE — value 4 — effort M — risk med — category: evidence
  Why: the agent can't see the rendered pane, and the user had to say so. Question: "What artefact does the user look at, and did we capture that exact one?" Done evidence for UI, pane and terminal work would be a real render of the surface (pty snapshot or headless shot) attached to the close.
  Done when: closing a UI task without a render artefact of the touched surface is refused.

- **Aggregate real-session CPU per verb into a budget table** — PERFORMANCE — value 5 — effort M — risk low — category: performance
  Why: the user asked why CPU is "still a problem", and T-3757 gates only test-time CPU. Question: "Which cost is measured only in tests, never in live sessions?" A weekly rollup of per-verb CPU-seconds from the ledger, against a 100-agent budget, auto-files the top offenders.
  Done when: `sampo cpu --live` ranks verbs by real CPU share and the top one over budget has a filed task.

- **Prove typed-only switches can't be flipped by an agent** — SECURITY — value 4 — effort S — risk low — category: security
  Why: the /fm-risk off switch is user-typed by design. Question: "Which controls must only the user touch, and does a test try to flip each?" Every typed-only setting gets an adversarial test that attempts the change through tool calls, env vars and file writes.
  Done when: a suite lists each user-only switch and fails if any can be changed without the typed path.

- **Mutate away capabilities and see whether anything notices** — CLEAN — value 4 — effort L — risk med — category: gate teeth (wild)
  Why: absence can't fail a test, which is how "no reranker exists" survived 3,700 tasks. Question: "If this capability vanished, would any check go red?" In a throwaway copy, disable embeddings, the classifier or a hook; where nothing fails, the capability is unmeasured.
  Done when: a mutation run outputs a list of capabilities whose removal changes no exam score, each with a filed task.

- **Run an outsider archetype panel against the product** — FEATURE — value 3 — effort M — risk low — category: coverage (wild)
  Why: all the idea slates are written from inside Sampo. Question: "What would a game dev, a data scientist or a sysadmin have to ask for?" Tool-less children play these users and write the asks they'd have to make. Overlap with the filed inbox shows what's missing.
  Done when: each archetype's top five asks are checked against the inbox and shipped features, and the unmatched ones are filed.

- **Let idle hardware pick up use-it-or-lose-it jobs** — FEATURE — value 3 — effort M — risk med — category: utilisation (wild)
  Why: the 16 GB GPU idles while frontier tokens are the scarce resource. Question: "What free compute is unspent right now?" A scheduler fills idle VRAM with embedding refreshes, benches of installed models and replayed past closes, then yields when a session starts.
  Done when: GPU idle share drops measurably overnight with no added latency on the next session start.

- **Run a "would the user have to say this" backtest on every ship** — FEATURE — value 4 — effort M — risk med — category: feed-forward quality
  Why: the common thread of the whole run is that Sampo improves only after the user names a miss. Question: "Of the user's last 50 corrections, which would this diff trigger again?" Each correction becomes a short fixture, and a ship that matches one is blocked with the source steer cited.
  Done when: reintroducing a known past miss (such as an empty grid slot) fails the ship check naming that steer.

- **Mark guards that have never fired as unproven** — CLEAN — value 3 — effort S — risk low — category: gate hygiene
  Why: ponytail ceilings never fired because nothing measured them. Question: "Which guards or ceilings have zero recorded hits or probes?" A guard or ceiling with no probe over 90 days is shown as unproven, not green.
  Done when: `sampo doctor` shows a count of unproven guards and ceilings, and each one links to its probe task.

Next question: Which of the user's ten most frequent corrections has no fixture that would fail if it happened again?
Next question: What does a project with no GPU and no Ollama get from each of these, and has anyone run that session end to end?
