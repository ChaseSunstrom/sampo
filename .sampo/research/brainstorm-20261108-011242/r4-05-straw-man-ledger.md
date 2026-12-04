# Brainstorm — lens: straw-man ledger

- **Extract every kill into atomic claims with a verifier command** — FEATURE — value 4 — effort M — risk low — category: thinking
  Why: the earlier ideas ask for a probe per kill, but a kill sentence like "no API exists and it's slow" bundles two claims and one probe can't cover both. assumption: kills are currently free-text.
  Done when: a kill row with two factual claims fails lint unless each claim has its own command, and `sampo think kills <task>` lists claim, command and last result.

- **Expire capability kills when the model changes** — FEATURE — value 4 — effort S — risk low — category: thinking
  Why: this repo's model ids change constantly (Sonnet 5.5 and Fable 5.1 are current), and rejections like "the local 9B can't do it" go stale silently. The user's own steer on 2026-11-08 shows a value changing when a premise changed. assumption: such kills exist in tasks today.
  Done when: a kill tagged `capability:<model>` is flagged for re-probe after a model-id change in the routing table, and a fixture shows the flag fire.

- **Scale probe duty by what a wrong kill costs to undo** — FEATURE — value 4 — effort S — risk low — category: depth governor
  Why: the pack asks that "an S task must not pay an L task's cost". A wrong kill of a reversible option costs a later reopen. A wrong kill of an irreversible one costs a shipped mistake. Probe duty should follow that difference.
  Done when: kills are tagged reversible or irreversible. Reversible kills may carry a one-line reason, irreversible ones need a ran-and-logged probe, and an exam scenario checks both paths.

- **Require a salvage clause on every kill** — FEATURE — value 3 — effort S — risk low — category: crossbreeding
  Why: the task asks for crossbreeding, but crossbreeds are only proposed after the fact. If each loser names the one part worth keeping, the hybrid step has its inputs ready.
  Done when: a kill row with no "keeps: <part>" or "keeps: nothing, because <reason>" fails lint, and the crossbreed step reads those fields.

- **Apply the ledger to the tower's own session steps** — FEATURE — value 5 — effort M — risk med — category: Kalevala
  Why: recent commits show Kalevala running unattended session steps (seed, Mission docs, briefs, critique). A Mission doc that picks a design with no recorded losers is exactly the "first plausible answer" the request wants to stop.
  Done when: a Mission doc or brief filed by a session step without a loser table is rejected by `sampo genesis check` with the missing section named.

- **Require steer citations to be real** — SECURITY — value 3 — effort S — risk low — category: ledger integrity
  Why: the steer list is long (about 80 rules). A kill like "violates the standing rule" is a cheap, unfalsifiable straw man unless it quotes a stored steer.
  Done when: a kill citing a steer must carry its id, `fm decide --check` confirms the id exists and applies, and a made-up citation fails the check.

- **Show a ledger ROI line on the scorecard** — PERFORMANCE — value 4 — effort M — risk low — category: depth governor
  Why: the earlier depth ideas lack a cost-benefit number for the ledger itself. assumption: closed and reopened task data can be joined to ledger rows.
  Done when: `sampo scorecard` prints tokens spent on losers, kills later overturned, and net tokens per prevented reopen, per tier.

- **Flag kills that resemble past overturned kills** — FEATURE — value 3 — effort M — risk low — category: ledger integrity
  Why: assumption: once overturned kills are recorded, they form a labelled set of bad reasoning patterns. Lexical or embedding similarity to that set is a zero-risk warning, and the pack's local stack already has the tools for it.
  Done when: a planted kill copied from an overturned one is flagged, and a fresh unrelated kill is not.

- **Make the done-when fail on every loser** — FEATURE — value 4 — effort M — risk med — category: verification
  Why: if the acceptance test also passes on a rejected approach, the choice was arbitrary. This goes beyond making the winner's test fail on one loser: it asks whether the whole test discriminates.
  Done when: the closing audit runs the done-when against a stub representing each loser and reports which losers it can't separate from the winner.

- **Wild: Spike the worst-ranked loser on a small random slice** — FEATURE — value 4 — effort M — risk low — category: exploration
  Why: the chooser never observes how its lowest-ranked options would have performed, so its ranking can't be calibrated. A small random slice of cheap spikes in lanes would show it. wild.
  Done when: for 1 in N eligible tasks a lane builds the bottom-ranked option as a throwaway spike. The result is logged as rank versus outcome and appears in the scorecard.

- **Wild: Keep the ledger as an append-only signed log** — SECURITY — value 3 — effort M — risk low — category: tamper evidence
  Why: assumption: a rewritten kill reason after the fact is undetectable today. Chain-hashing makes edits visible, which gives a quick answer to who judges the judge for self-edits.
  Done when: editing a closed task's kill row breaks the chain and `sampo doctor` names the task.

- **Wild: Inversion exam with a planted correct loser** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the exam kinds are ambiguous, exists and race, and none of them tests whether a planner kills the right answer for a plausible reason. wild.
  Done when: a new `inverted` exam kind has a key where the obvious approach is wrong, and scoring penalises a ledger whose kill of the key approach passes lint.

- **Show a one-line loser at close with a flip command** — FEATURE — value 3 — effort S — risk low — category: user value
  Why: the user's recurring asks are "why not X?" and "won't X help?". A single line, "also considered X, killed because Y, run `sampo flip` to build it", answers this before they ask. assumption: the closing receipt has space for one more line.
  Done when: closing a task with a ledger prints the strongest loser's one-liner, and `sampo flip <id>` opens a task seeded from that row.

Next question: Which kill classes (cost, premise, steer, capability, existence) get overturned most often in the closed-task history, and is that data already joinable?
Next question: Does a ledger written by a cheap child cost less in tokens than the reopens it prevents, measured per tier?
