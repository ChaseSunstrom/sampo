# Brainstorm — lens: unspoken needs

- **Answer "why not?" from a ledger** — FEATURE — value 4 — effort S — risk low — category: docs
  Why: the user asked "how come you never did that either?" and the honest answer (ponytail notes, "if synonyms start to matter", never measured) sits in code comments nobody can query. assumption: a short why-not record per considered-and-skipped capability is enough, with no new model.
  Done when: `sampo why-not embeddings` prints the date the idea was first noted, the stated reason, and whether a measure was ever attached, and says "never measured" if so.

- **Check every clause of a multi-part ask** — FIX — value 4 — effort S — risk low — category: intake
  Why: the latest message has four separate asks (embeddings, classifier, other AI/pipelining, quality without feedback), and the pack shows earlier asks being closed on one slice.
  Done when: a fixture message with 4 clauses produces 4 tracked items, and closing the task with one uncovered clause is refused with its quoted text.

- **Predict the "also" follow-up before it's asked** — FEATURE — value 4 — effort M — risk med — category: intake
  Why: the user's pattern is "also, what about…", "and the classifier too", "that either?". The adjacent ask is the real need. assumption: closed tasks and chat history contain enough follow-up pairs to mine.
  Done when: on 20 held-out past asks, the predicted adjacent list covers at least 30% of what the user actually asked next, and the intake note shows it.

- **Give every "fixed" claim an expiry and a re-measure** — FIX — value 5 — effort M — risk low — category: regression
  Why: "I thought performance was fixed like 600 tasks ago." Each fix cut one cost and nothing re-checked the claim. A claim like "CPU ok" needs the command that proves it and a last-verified stamp.
  Done when: `sampo doctor` lists each fixed-class claim with its measure and age, and re-runs any claim older than N merges or whose measure moved by more than X%.

- **Turn "won't X help?" into a number with `sampo try`** — FEATURE — value 4 — effort M — risk med — category: experiments
  Why: the user asked whether embeddings would help "massively" and got no figure. The ledger has thousands of closed briefs, lessons and queries to replay. assumption: a replay over closed-task titles and briefs is a fair proxy.
  Done when: `sampo try "embeddings for recall"` replays past queries against lexical and hybrid retrieval and prints recall@k for both plus the verdict, in under 2 minutes and without Ollama failing the run.

- **Back off local model and test jobs when the box is busy** — PERFORMANCE — value 3 — effort M — risk low — category: scheduling
  Why: the T-3711 commit note shows a load of 66 from one lane's probe, and the CPU goal is 10% at 100 agents. A rerank or embed stage adds to that unless it yields.
  Done when: with a synthetic load above threshold, embed, rerank and classifier stages defer or skip to their cheap arm, and the skip is logged with its cause.

- **Treat vectors as sensitive data** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: `vectors.jsonl` holds embeddings of briefs and user text, and extending it to steers, inbox and messages widens that. assumption: nothing currently sets its permissions or purges it with a project.
  Done when: vector stores are 0600, are keyed by project, and are deleted by the project-forget path. A test shows no vector file outside `~/.cache` and the state dir.

- **Record and replay model calls for tests** — CLEAN — value 3 — effort M — risk low — category: developer experience
  Why: every new pipeline (retrieve → rerank → classify → verify) needs tests that work with no GPU and no Ollama. The suite is already CPU-bound, so live model calls would make it worse.
  Done when: the pipeline suite passes with Ollama stopped, using recorded cassettes, and a flag re-records them against the real models.

- **Route the reviewer lens by what this user complains about in this area** — FEATURE — value 3 — effort S — risk low — category: review
  Why: the UI layout flaw ("I shouldn't even need to say that") was a miss a layout lens would have caught, but the single reviewer pass picks lenses generically. assumption: past steers and complaints are tagged enough by area to retrieve.
  Done when: a diff touching the Board pane selects the layout and empty-slot lens first, and the reviewer output names which past complaint triggered each lens.

- **wild — Hold a one-time taste calibration session** — FEATURE — value 4 — effort M — risk low — category: user model
  Why: the user corrects flaws one at a time. A 10-minute session of A/B pairs (screens, wording, plan shapes) would draw out preferences before they get named. assumption: the user will do it once.
  Done when: the session emits a rubric file of at least 15 dated preferences, each quoted from a choice, and the next UI task's pre-ship check cites at least 3 of them.

- **wild — Write a correction autopsy for every user complaint** — FEATURE — value 4 — effort M — risk low — category: meta-miss
  Why: each named miss (empty grid slot, CPU, missing embeddings) is fixed, but nobody asks when it first became detectable. That gap is exactly what the user keeps paying for.
  Done when: the next complaint produces a note naming the earliest commit where a check could have caught it, the check that would have, and a filed task to add it.

- **wild — Run a weekly competitor-diff bot** — FEATURE — value 3 — effort L — risk med — category: landscape
  Why: "how come you never did that either?" implies other tools had it. A local model reads the public changelogs of comparable agent tools and files "they ship X, Sampo doesn't" items with a measure. Off by default, since it makes network fetches. assumption: changelogs are fetchable and public.
  Done when: with the setting on, one run produces at least 5 deduped candidate gaps with source URLs, and none duplicates an existing open task.

Next question: Which of the user's past complaints were a missing measure, and which were a missing capability? The fix differs, and the pack doesn't separate them.
Next question: How many of the 325 inbox items are the user's own asks, and how many did Sampo file itself? Dedupe and priority depend on that split.
