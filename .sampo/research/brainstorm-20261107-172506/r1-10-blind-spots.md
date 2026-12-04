# Brainstorm — lens: blind spots

The eight missed asks fall into six classes. For each class I name the question a brainstorm should have asked, then give the ideas it surfaces.

| Class | Missed asks | Question to have asked |
|---|---|---|
| Assumed-but-absent capability | T-3761, T-3765 | What would a newcomer assume Sampo already does? |
| Declared-but-not-applied | T-3753, T-3750 | Which declared setting never reaches the wire? |
| Fixed-but-not-held | T-3757, T-3755 | What stops this fix from rotting? |
| Automatic-but-unswitchable | T-3752 | What does Sampo do on its own that the user can't turn off? |
| New hardware or model unused | T-3748 | What on this box could Sampo use and doesn't? |
| Same-flaw-elsewhere | T-3755 | Where else does this flaw live? |

- **Probe for assumed capabilities** — FEATURE — value 5 — effort M — risk low — category: capability audit
  Why: the user's "does sampo not natively use embedding/reranking?" came from a standard-stack assumption Sampo never checked.
  Done when: `sampo assume` lists about 40 capabilities an agent harness is assumed to have (embeddings, rerank, cache, screenshot QA and others), each marked present, partial or absent with a file path, and the list is re-run at every Rune.

- **Attach a measure to every ceiling comment** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: ponytail notes say "upgrade if synonyms start to matter", but nothing measures whether they do.
  Done when: a scan finds every ponytail or "if X starts to matter" comment, each has a registered measure and trigger threshold, and `sampo doctor` shows which are binding.

- **Score every lookup with recall@k from closed tasks** — FEATURE — value 5 — effort M — risk low — category: retrieval eval
  Why: recall, which, callcards, lib, capture dedupe and find --rank are all lexical, and none has a recall number.
  Done when: each lookup is scored by using closed task titles as queries and their briefs or lessons as gold, comparing BM25, bge-m3 and rerank. Output is one table, and a lookup switches only where the margin is above a set floor.

- **Add a local reranker stage, then a classifier** — FEATURE — value 4 — effort M — risk med — category: pipeline
  Why: no reranker exists, and Louhi's k=7 vote ignores rank order.
  Done when: retrieve (top 50) → rerank (top 7) → decider is benched against the plain vote, and it falls back to BM25 with no Ollama and stays inside the hook budget.

- **Assert declared settings against the captured request** — CLEAN — value 4 — effort S — risk low — category: reliability
  Why: num_ctx was declared in the profile but never sent, and purposes tags were only just added.
  Done when: one test per backend captures the real outgoing body and fails if any profile field (context, sampling, model id) is missing from it.

- **Make every fix leave a tripwire** — FEATURE — value 5 — effort M — risk low — category: regression
  Why: CPU was "fixed 600 tasks ago" and regressed, and the UI layout flaw recurred.
  Done when: `sampo task finish` on a task labelled perf, UI or reliability refuses without a named standing gate or a recorded reason none is possible.

- **List every automatic guard with its off switch** — FEATURE — value 4 — effort S — risk low — category: user control
  Why: the risk-budget off switch was asked for, and similar guards exist (pace, round-first, models.newest, Ward).
  Done when: `sampo switches` prints every automatic behaviour with its on/off state and the command that flips it, and the doctor flags any behaviour with no switch.

- **Sweep for siblings of every named miss** — FEATURE — value 5 — effort M — risk low — category: feed-forward
  Why: the user named one empty grid slot beside TESTS, and the same flaw may sit in other panels.
  Done when: closing a UI-flaw task runs a class-level detector (empty cell, overflow, overlap) over every Board panel and files each hit.

- **Retro-validate each steer's check** — FEATURE — value 4 — effort M — risk med — category: rubric
  Why: steers become rules only after the user names them, so nobody knows whether a rule would have caught the original miss.
  Done when: each stored steer compiles to an executable check, which must flag the diff or screenshot that provoked it, or the steer is marked untested.

- **Bench new models on arrival** — FEATURE — value 3 — effort M — risk low — category: model routing
  Why: LFM3 and the Qwen3.5 variants were each evaluated by hand, one at a time.
  Done when: a newly pulled Ollama model triggers a per-purpose mini-bench and proposes a routing change as a filed task, never applied silently.

- **Run a deterministic layout lint before any screenshot critic** — FEATURE — value 4 — effort M — risk low — category: UI QA
  Why: the user saw the empty slot, which a DOM and grid check would have caught with no model.
  Done when: the lint checks empty grid cells, clipped text, zero-size panels and contrast, and gates the Board render before a local vision model sees it.

- **wild — Spend idle-GPU hours attacking Sampo's own ceilings** — FEATURE — value 4 — effort L — risk low — category: self-improvement
  Why: assumption: free local compute sits idle overnight, and the ceiling ledger gives it targets.
  Done when: an overnight run re-embeds with all three installed embedders, benches each binding ceiling, and leaves a morning report naming a winner or "no change".

- **wild — Mine the user's surprise phrases as a detector** — FEATURE — value 4 — effort M — risk med — category: unspoken needs
  Why: "how come you never", "I shouldn't need to say", and "I thought this was fixed" are all labelled absence signals.
  Done when: a tiny classifier trained on those message spans runs at brainstorm and close time, and flags a diff or plan that resembles a past absence.

- **wild — Let two embedders disagree on purpose** — FEATURE — value 3 — effort M — risk low — category: retrieval
  Why: bge-m3, qwen3-embedding and nomic are all installed, and their nearest-neighbour disagreement marks ambiguous lookups.
  Done when: lookups where the two embedders' top-1 differ are logged and become the hard cases for the reranker bench.

Next question: Which of the 40 assumed capabilities does the user's own history show them actually relying on, so the probe ranks by expected surprise?
Next question: Which automatic Sampo behaviour has no measured cost, so that a user asking "why is it still slow?" can't be answered from data?
