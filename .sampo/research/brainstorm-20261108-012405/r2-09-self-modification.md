# Brainstorm — lens: self-modification

- **Gate every publish of tower data on a private-term scan** — SECURITY — value 4 — effort S — risk low — category: privacy
  Why: a standing rule publishes `site/genesis` data to the public main after every tower change, and the steers carry the user's verbatim words, home paths and account details. Assumption: nothing scrubs that path today.
  Done when: a planted email, home path and verbatim private steer in tower data make `fm genesis live` refuse to publish and name the term and the file.

- **Snapshot the exact rendered child input for every template** — FEATURE — value 4 — effort M — risk low — category: developer experience
  Why: the profile digest cut off the user's direction after eight items (T-3839), and a prose edit can't show that. Each Seed, Mission and brainstorm template renders with fixture inputs, and a self-edit shows the byte diff of what the child actually receives, including steers injected and the truncation point.
  Done when: editing a template fails the gate until its rendered-snapshot diff is committed, and moving a must-survive line past a cap shows up as a diff.

- **Map file globs to required proof recipes in an append-only table** — FEATURE — value 4 — effort M — risk med — category: self-edit gate
  Why: the pack's self-edits touch very different things (`install.sh`, hooks, the live page server, site, templates, Kalevala constants), but one gate treats them alike. Each glob maps to its proofs: hooks need bench plus Ward parity, `install.sh` a clean-room run, templates a render snapshot plus cold read, site a screenshot diff. The tower may add rows but not delete or loosen them.
  Done when: a self-edit to `install.sh` can't land without the clean-room receipt, and a self-edit deleting a row is refused.

- **Stamp tower artifacts with a template version and migrate on read** — FIX — value 4 — effort M — risk med — category: tower robustness
  Why: several towers sit past spec waiting on session steps (T-3841), while self-edits keep changing the spec, Seed and Mission templates. In-flight artifacts have no version, so a template change can silently misread a half-built tower. Readers accept N and N-1 and rewrite on read.
  Done when: a fixture tower written under the previous template resumes under the new one with no manual step, and an unknown version halts with a one-line reason.

- **Land framework self-edits only at quiesce** — FIX — value 4 — effort M — risk med — category: reload safety
  Why: the live page server ran stale code for hours, and a running session never learned a later skill or a renamed plugin. A framework edit that changes hook output, verbs or the live server is held until no lane or session is mid-step, then lands with a reload receipt. Tightening edits may land at once.
  Done when: a behavioural edit queued during a live lane shows as held with the blocking session named, and lands within one tick of idle.

- **Collect rule-friction lines from every child and rewrite the rules they trip on** — FEATURE — value 4 — effort M — risk low — category: agents
  Why: the standing rules number in the dozens and some collide, and every brainstorm or session child has no history to resolve a conflict. Each child ends with one line naming the rule it found ambiguous or contradictory, and a rule named by three children becomes a clarification task.
  Done when: a seeded contradiction between two steers is named by a majority of children in a fixture round, and a task is filed for it.

- **Infer host limits from observed failures** — FIX — value 3 — effort M — risk low — category: premise drift
  Why: `SESSION_K` went from 2 to 4 only because the user said Claude Code's 5-hour window was gone. Log every rate-limit and overload message with timestamps and fit the real window empirically. When the fit disagrees with the premise stamped on a constant, file a task instead of waiting for a human to notice.
  Done when: replaying a log with no window-shaped resets flags a constant that assumes a 5-hour window.

- **Tag learned overlays and ledger rows with a data class** — SECURITY — value 4 — effort M — risk med — category: privacy
  Why: steers, corrections and memories hold the user's words, and Sampo already ships to GitHub, a site and rival harness adapters. Rows are tagged user-words, path, code or derived. Each outbound path (publish, child prompt, shared bundle, other-harness adapter) declares the classes it accepts, and an untagged row is treated as user-words.
  Done when: a user-words row can't reach a Codex or Gemini adapter prompt or the site export, and a test proves it.

- **Add `sampo self try`, a warm worker that runs only what a working diff reaches** — PERFORMANCE — value 3 — effort M — risk low — category: developer experience
  Why: a test run costs about 0.33 CPU-s per job and the self-edit gates run many checks. One resident worker keeps the imports warm and runs the checks reachable from the diff, with an idle-priority exit timer.
  Done when: a one-hunk edit to a hook gives a verdict in under 10 s and the same verdict as the full gate on a 20-edit fixture set.

- **Store three before/after exemplars from real inputs with every behavioural self-edit** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: weekly digests describe edits in prose. A permanent record of real recorded hook, ward or digest inputs whose output changed makes "what did this edit do to me" answerable and gives a revert a ready test.
  Done when: a landed hook edit carries three exemplars readable via `sampo self show <edit>`, and reverting restores all three outputs.

- **Keep a crutch registry for current-model weaknesses** — FEATURE — value 3 — effort M — risk low — category: model change (wild)
  Why: prompts and rules added for today's model flaws outlive the flaw. Each such line is tagged with the failure it patches and a probe, and a new model id triggers a replay with each crutch off, listing which are now dead weight.
  Done when: adding a crutch without a tag fails the check, and a model-id change produces a per-crutch keep/drop list.

- **Back-propagate the user's hand edits into the instruction that should have prevented them** — FEATURE — value 4 — effort L — risk med — category: learning (wild)
  Why: the user hand-fixes Sampo's output (closes, README visuals, merge-train triage). Treat each edit as a labelled mutation: a tool-less child, given only the original brief and the edit, proposes the one instruction line that would have produced it. A repeat of the same edit class files it as a template or skill change.
  Done when: replaying five past hand edits yields proposals the user accepts for at least two, with each proposal pointing at its source diff.

- **Ask the user one yes/no constitution question a week** — FEATURE — value 3 — effort S — risk low — category: steers (wild)
  Why: rule-friction lines surface contradictions, but resolving them now takes a user message. A single weekly question, with a default that stands, becomes a steer plus its automatic check.
  Done when: answering (or not answering) a question changes at most one rule, the default applies after seven days, and the answer is stored with the check.

Next question: which of the tower's self-edits have already been undone by hand, and what did they have in common?
Next question: which paths can a Kalevala session child read that contain the user's private words, and is each one named in a privacy check?
