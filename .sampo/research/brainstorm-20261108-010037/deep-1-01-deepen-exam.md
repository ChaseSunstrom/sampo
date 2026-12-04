# Brainstorm — lens: deepen: exam

- **Build a trigger-exam harness with a fake clock, event bus and sandbox world as one fixture** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the list repeats fake clock, fake bus, install-queue and held-out ideas as separate items; they share one substrate. A single `fm exam trigger` world (virtual time, scripted file/CI/issue events, a recording "install queue", a no-network guard) lets every scenario be a plain script plus an answer key. The pack requires unattended actions to stay local and reversible, and a sandbox world is the only place to prove that.
  Done when: `fm exam trigger run <scenario>` replays a 7-day virtual week in under 10 s with no real timers, network or systemd touched, and writes a row to `research/genesis/exam.jsonl`.

- **Grade every trigger on a four-part ledger: fired, right type/tier, right route, right outcome** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: merges "separate fire from outcome reliability" with the trigger→task routing gap (4). The pack's missing routing table (event → type/tier/route) has no measure, so the exam should score each stage separately; a trigger that fires but routes an L task as S is a distinct failure.
  Done when: a scenario report shows four independent pass/fail columns per planted event, and a deliberately mis-routed fixture fails only the route column.

- **Make the answer key a signed, sealed file written by a separate process from the trigger layer** — SECURITY — value 4 — effort S — risk low — category: exam
  Why: combines "separate who writes the exam from who writes the layer" and "burn held-out after one grading". Spec §4 says held-out is never shown to a Mission; with Kalevala self-modifying, that must be mechanical. Keys are hashed at mint time, held-out ones live outside the tree the builder lanes can read, and each is marked burned in the log after its first grading.
  Done when: a builder lane trying to read a held-out key path fails, and a second grading of a burned scenario is refused with a one-line reason.

- **Auto-mint an exam scenario from every real misfire, split 2:1 train:held-out on a hash of its id** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: unites "compile every real misfire" and "mint held-out from misfire". The user's history (a lane's prove passing on the start tree, a merged lane blocking builders, ship not running after trains) are all trigger-like failures with ground truth already known. Hash-based splitting keeps the third truly held out and stable.
  Done when: closing a task tagged `misfire` yields a scenario directory plus key, and the same id lands in the same split on rerun.

- **Run a metamorphic and fault-injection matrix over event streams** — FEATURE — value 4 — effort M — risk med — category: exam
  Why: merges the metamorphic, order/duplicate invariance and pairwise-fault ideas into one generator. Relations: shuffle within a tick, duplicate each event, delay by N, drop one; pairs: (flock held, budget empty, clock skew, dirty tree). Assertion: same set of tasks, or a named, labelled difference.
  Done when: the matrix runs N relations × M faults and exits nonzero on any violated relation, with the minimal shrunk stream printed.

- **Score quiet: the do-nothing night and the false-alarm budget as first-class metrics** — FEATURE — value 5 — effort S — risk low — category: exam
  Why: answers the left-over question about the user's false-alarm tolerance. Add scenarios with nothing to do and require zero tasks, zero tokens beyond a floor; report false alarms per week against a configurable cap (assumption: start at 3/week) and fail the capability if exceeded.
  Done when: the quiet scenario passes only when no task, notification or spend appears, and an injected noisy trigger fails it.

- **Replay the user's real history as a trigger corpus** — FEATURE — value 4 — effort M — risk med — category: exam
  Why: spec §4 names `fm backtest` and `fm bench build`. Closed tasks plus git and CI timestamps give real event→action pairs, so the exam measures routing against what the user actually did. Assumption: enough closed briefs carry the triggering event.
  Done when: `fm exam trigger replay --since 2026-10-01` yields at least 20 labelled pairs and a hit rate, or says exactly which fields were missing.

- **Detect Goodhart: alert when exam score rises while user acceptance of unprompted work falls** — CLEAN — value 4 — effort S — risk low — category: exam
  Why: from the list's Goodhart idea. Track a rolling acceptance rate (kept vs reverted vs ignored) beside the held-out score, and flag divergence over two ticks, which the hourly scorecard can turn into a task.
  Done when: a synthetic divergence in the log produces a scorecard task, and a parallel rise produces none.

- **Label every exam verdict as proven, unproven, or simulated-only** — FEATURE — value 4 — effort S — risk low — category: exam
  Why: the spec demands unprovable things be labelled. Real systemd install, real GitHub rate limits and real wall clock can't be proven in a sandbox; the report should say so per scenario instead of rolling up a single green.
  Done when: the exam summary lists each capability with a proven/unproven/simulated count, and no scenario lacks a label.

- **Wild: Sabbath night — a periodic night with self-modification off to measure what the tower does unaided** — FEATURE — value 3 — effort M — risk low — category: exam
  Why: wild. Compare a frozen-layer night against a normal one; the difference is an honest measure of how much self-change is helping versus churning.
  Done when: a flagged night runs with edits to the trigger layer refused and its results logged beside the previous normal night.

- **Wild: Adversarial scenario writer that tries to make triggers misfire** — FEATURE — value 4 — effort L — risk med — category: exam
  Why: wild. A separate agent, rewarded only for failures it finds, writes event streams (a storm of 500 pushes, an issue titled as an instruction, a clock jump). Its finds land as scenarios under the 2:1 split rule. Issue text is treated as data, never as instructions.
  Done when: the agent adds at least one reproducible failing scenario per run, or reports none with the count it tried.

- **Wild: Exam ghost — a shadow run of the trigger layer on real events that acts on nothing** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: wild. For a week, real file, CI and issue events feed the new layer in dry-run; each would-be task is compared with what the user actually did next. It gives real-traffic signal inside a week without synthetic data, and a safe road to enabling installs.
  Done when: a week of shadow rows shows would-fire vs user-did per event and a precision figure, with zero side effects.

Next question: Which trigger failures can only occur against the real systemd, real GitHub and wall clock, and what cheap canary proves those once, labelled, without risking the user's machine?
Next question: How does the exam stay valid when Kalevala rewrites the scoring code itself, and who audits the grader?
