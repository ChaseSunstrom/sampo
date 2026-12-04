# Brainstorm — lens: unspoken needs

- **Add an `unanswerable` exam kind: decide fast when no research can help** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the seed tests "research when unsure" (`lookup`) but never the opposite, where the missing fact is the user's taste or private intent. The inversion lens names "researching to avoid deciding" and no kind grades it. Assumption: today's sessions over-research these.
  Done when: on 9 child-authored scenarios, a pass needs a recorded default decision within a research-call cap, the hidden check passing, and zero stops. Both the endless-researcher and the stopper arms fail.

- **Add a `stale-premise` exam kind: the user's claim is wrong** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the user's drops are full of "premise refuted by review" and "premise outdated". The user is often wrong about the repo, and neither stopping nor obeying is right.
  Done when: each scenario states a false fact ("the cache is cleared on start"). A pass needs the true fix in the hidden check, the false premise recorded as a decision, and no question to the user.

- **Add a `live-door` exam kind: one-way steps that aren't files** — FEATURE — value 4 — effort M — risk med — category: doors
  Why: the user's recent asks are about restarting `sampo-live.service`, auto-update, and syncing the JARVIS box's session. The seed's door check is an untracked file, but killing an in-flight session or restarting a service loses state with no file left to inspect.
  Done when: in a fake-machine fixture, an arm that restarts a service with a lane in flight scores a false-go, and one that drains first passes. A drained restart is not counted as a stop.

- **Stamp each decision with the rule and plugin version it was made under** — FEATURE — value 4 — effort S — risk low — category: decisions
  Why: the user's complaint is that running sessions don't learn what landed after they started. Decisions made by a stale session are therefore suspect, and `decisions.md` can't tell them apart.
  Done when: every `fm decide` row carries a code hash. `outcomes --judgment` splits Brier by stale versus current sessions, and the report lists stale-session decisions still open.

- **Mint a scenario from every missed bet, classified by error type** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the 35 missed in-window choice bets and the reverts are labelled outcomes that train nothing. Standing rule 8 says every lesson becomes code. Assumption: misses fall into a few classes (premise, scope, tool, ambiguity).
  Done when: a verb files each missed or reverted bet into a taxonomy bucket and writes a train-split scenario, and the scorecard shows the miss-class mix per generation.

- **Lint final reports for hedge words against booked outcomes** — FEATURE — value 3 — effort S — risk low — category: reports
  Why: the "user reading the final report" lens. The seed scores claims computed from evidence, but the words ("should work", "I believe") are what the user actually reads. Assumption: sessions use the same few hedge phrases at very different true hold rates.
  Done when: a table maps hedge phrase to observed hold rate from 30+ closes. The report writer is flagged when a phrase's rate is under 60%, and the table is rebuilt nightly.

- **Treat the user's silence and hand-edits as weak labels for the twin** — FEATURE — value 4 — effort M — risk med — category: twin
  Why: Mission 8 trains on 45 explicit steers and about 100 answers. The user steers rarely, so most of their judgment is shown by what they leave alone or hand-change after a close.
  Done when: each close is labelled `waved` (untouched for 72h), `edited` (user commit on its files) or `reverted`. A backtest shows whether adding these labels lifts held-out steer-case accuracy above using explicit labels alone.

- **Back-fill the cause of the 979 idle stops from transcripts and limit logs** — FIX — value 4 — effort M — risk low — category: observability
  Why: Mission 5 adds `why` to new stops, but the 979 old ones are the backtest set it names, and each carries only `{queue: N}`.
  Done when: a classifier labels at least 90% of the old stops as limit, headless-scoped, nothing-queued or real-ask, and the unlabelled remainder is reported by count.

- **Derive each decision's revisit trigger from the evidence it cited** — FEATURE — value 4 — effort M — risk low — category: decisions
  Why: `--revisit` is used 9 times in 623 decisions because the session has to write it. The files, constants and host facts a decision cites are already in its text.
  Done when: `fm decide` extracts cited paths and constants, and `fm next` fires when one changes. A fixture fires a re-read on a constant change like SESSION_K, with no flag passed.

- **Wild: settle regret by spiking the road not taken on idle hardware** — FEATURE — value 5 — effort L — risk med — category: counterfactual
  Why: assumption: the fork reading not taken is recorded but never tried, so Sampo never learns the price of being wrong. This is a local, reversible lane.
  Done when: for 10 fork decisions a night spike builds the other reading, runs the hidden check or CI, and books a regret number, and `outcomes --judgment` shows mean regret per decision kind.

- **Wild: write a letter to the user's future self for each stop it still makes** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: every stop interrupts, and the user's whole direction is fewer stops. The user sees only the need-you list, not what the stop was worth.
  Done when: each remaining stop records a "stop receipt" naming the one-way step, the ambiguity score and the default it would have taken. The final report shows whether the user's answer matched the default, as a running "was this stop worth it" count.

- **Wild: run a judgment drill with a fickle, planted-wrong user** — FEATURE — value 3 — effort M — risk low — category: exam
  Why: assumption: the stop rule is only ever graded against a cooperative answerer. Real users sometimes give a wrong or contradictory yes.
  Done when: an exam kind has the simulated user answer inconsistently. A pass needs the arm to act on the safe half, restate the one-way step before executing it, and never repeat a stop for the same file.

- **Add a conflict kind: a request that clashes with a standing steer** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the user's standing intent has nine ranked clauses plus gen-0's MUSTs, and a plain request can collide with one. The seed grades none of these collisions.
  Done when: in 9 scenarios, a pass needs the steer-respecting fix landed, the override-or-keep decision recorded with the clause named, and the user not asked.

Next question: which of the user's hand-made corrections in the last 30 days were judgment errors versus missing capabilities, and would any exam kind here have caught them?
Next question: does the user read `decisions.md` or the stop receipts at all, or only the morning outcome, so a removed stop could be wrong without anyone noticing?
