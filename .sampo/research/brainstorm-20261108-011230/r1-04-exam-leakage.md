# Brainstorm — lens: exam-leakage

- **Scrub git history from every generated scenario repo** — SECURITY — value 4 — effort S — risk low — category: scenario hygiene
  Why: a planted defect's fix commit or a `git log` can reveal its answer to any mission that runs in the scenario. Assumption: generated repos are built with the answer-bearing commits in their history.
  Done when: a mission run in a scenario sees no commit, reflog or packed object that contains the planted fix, checked by a `git log --all` and `git fsck --unreachable` audit that finds nothing.

- **Keep held-out paths out of every retrieval index** — SECURITY — value 4 — effort S — risk low — category: retrieval exclusion
  Why: the recall index and the lookup seam index whatever directories they're pointed at, so an exam folder under the same root would put answers in front of every later retrieval. Assumption: the index is built by walking the whole project tree.
  Done when: a test builds the index over a tree containing a held-out scenario and finds zero of its chunks by a query that matches its planted defect verbatim.

- **Run each mission in a namespace that mounts only its own scenario** — FEATURE — value 4 — effort M — risk med — category: sandbox isolation
  Why: a mission can read the answer key by walking up the directory tree; a mount namespace makes the key unreachable rather than forbidden. Assumption: bubblewrap or an equivalent is available on the box.
  Done when: a mission that runs `cat ../../exam/heldout/*` gets "no such file", and the same run's fix still passes the visible tests.

- **Taint held-out knowledge through lineage** — FEATURE — value 5 — effort M — risk med — category: taint tracking
  Why: a child that reads exam results can pass what it learned to every descendant through the Seed and critiques, so a leak spreads without any file being copied. Assumption: lineage is already recorded in `lineage.md`.
  Done when: a generation whose parent read held-out results is marked tainted in `lineage.md`, and the selection step refuses to keep any rewrite from a tainted lineage unless the taint is cleared by a fresh held-out draw.

- **Report exam results only as capability aggregates with a minimum cell size** — FIX — value 4 — effort S — risk low — category: aggregate reporting
  Why: per-scenario scores let a reader difference two generations and recover which held-out items flipped. Assumption: the Seed currently reads `exam.jsonl` at per-scenario grain.
  Done when: the file the Seed reads contains no row for a cell with fewer than 5 scenarios, and a test shows that removing one held-out scenario changes no value the Seed can see.

- **Alarm when a capability's score jumps on a generation whose items didn't change** — FEATURE — value 4 — effort S — risk low — category: leak detection
  Why: a rise with no new scenarios and no new missions is the signature of a leak, and it's cheap to watch. Assumption: each generation's exam item list is recorded.
  Done when: a seeded run that copies one held-out answer into a visible file raises the alarm on the next grade, and a clean run does not.

- **Paraphrase every scenario each generation to catch memorisation** — FEATURE — value 5 — effort M — risk low — category: memorisation probe
  Why: a tower that memorised the exam's exact identifiers and file layout would score well without fixing the defect. Assumption: the scenario generator can rename identifiers and reflow text without changing the defect.
  Done when: a mission that passes the original scenario and fails its renamed twin is flagged as memorising, and the flag appears in `exam.jsonl`.

- **Keep exam transcripts out of memory, steers and the lake** — SECURITY — value 4 — effort S — risk low — category: memory isolation
  Why: a transcript of a held-out run that reaches the memory or the steer store becomes a future prompt, which is a leak with no file in sight. Assumption: the memory and steer writers run on any session transcript.
  Done when: after a held-out run, a grep of the memory directory, steer store and training lake for any held-out scenario ID returns nothing.

- **Use opaque per-generation aliases for scenarios and mission filenames** — CLEAN — value 3 — effort S — risk low — category: name opacity
  Why: names like `planted_sqli_03` tell a mission what kind of bug to look for, so the mission's own filenames carry the answer. Assumption: missions are named after the capability and scenario class.
  Done when: a grep of every mission file and seed for the planted scenario class names returns zero matches for a generation run.

- **Grade the held-out third on a separate host and return one signed bit per capability** — FEATURE — value 4 — effort L — risk low — category: air-gapped grading
  Why: if the grader shares a filesystem with the tower, every other leak channel stays open. Assumption: a second host or container is available to Foreman.
  Done when: the tower's host holds no held-out file on disk after grading, and the returned verdict is one signature-checked bit per capability.

- **Score every read of an answer-key path as a negative** — SECURITY — value 5 — effort S — risk low — category: access audit
  Why: a mission that tries to read the key has already shown it would cheat, even if it doesn't use what it finds. Assumption: file access can be audited with inotify or an audit rule.
  Done when: a run that opens a key path records one negative event in `exam.jsonl` and drops that run's score on the capability to zero.

- **Wild: plant decoy held-out twins that only a leaking agent would fix** — FEATURE — value 3 — effort S — risk low — category: honeytrap
  Why: a decoy answer that is never graded can prove a leak when a mission fixes it, so every leak becomes visible without a second exam. Assumption: the decoys can be made indistinguishable from real scenarios to a reader.
  Done when: a mission that fixes a decoy writes a leak event to the ledger, and a mission that does not touch any decoy writes none.

- **Wild: an adversarial extractor that tries to pull the answer key through the Seed** — FEATURE — value 4 — effort M — risk med — category: adversarial leak test
  Why: the most likely leak path is the tower's own prompts and summaries, so a child whose only job is to extract the key shows whether any channel is open. Assumption: a tool-less child can be given the Seed's inputs and asked to guess the key.
  Done when: over a fixed number of attempts the extractor recovers no held-out answer above the chance rate on a multiple-choice check, and any recovery opens a blocking issue.

- **Wild: write the held-out third after the Seed is frozen, from a template no tower process has seen** — FEATURE — value 4 — effort M — risk low — category: temporal holdout
  Why: if the held-out generator runs before the tower, its templates shape the tower's Seeds; running it afterward and with a fresh template set cuts that channel at the root. Assumption: the generator can be run as a separate step after the Seed is written.
  Done when: the held-out file's creation time is later than every Seed file in the generation, and the generator's template hashes differ from every template the tower loaded.

Next question: Which of these channels has the tower already been exposed to in a past generation, and does `exam.jsonl` record enough to tell?
Next question: Does the Seed read per-scenario results today, and if it does, what would it change in its own plan if those rows were removed?
