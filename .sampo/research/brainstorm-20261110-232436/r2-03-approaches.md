# Brainstorm — lens: approaches

- **Route by verdict, not task size** — FEATURE — value 5 — effort M — risk med — agent
  Why: the "local models do queue work" ideas gate on task S/M, but the pack's real gap is *which* attempts need frontier judgment. Split each task into a cheap act (local model executes) and a verdict act (frontier judges only the delta). The user's "cheap… I shouldn't even need to send this" maps to paying frontier tokens only where disagreement or risk appears. Trade-off: a wrong cheap act costs a redo; mitigated by the verifier already proposed. Best-first because it attacks cost *and* the "think before reporting" root at once.
  Done when: on a held-out task, frontier-token spend drops ≥80% with ≥90% of local attempts passing the verdict gate unchanged.

- **One self-question, never a frontier turn** — FEATURE — value 5 — effort S — risk low — agent
  Why: the hard limit says "one short self-question, not more frontier-model turns." Make the pre-action preflight a single local-model call that answers three fixed fields (next-steer forecast, class-match, verify-target) in one shot. Reuse the existing T-4109 head instead of a new scaffold. Trade-off: single-call loses multi-step reasoning; the user explicitly ruled that out as too costly, so this *is* the compliant approach.
  Done when: the preflight adds <1s and <500 local tokens per decision and surfaces the class-match on a planted re-steer.

- **Distill as context, not weights** — FEATURE — value 4 — effort M — risk med — local-model
  Why: every "distill frontier traces" idea assumes fine-tuning; the cheapest path that works *in every project with no setup* is retrieval — index the frontier model's steer-moment traces, and at decision time inject the two most-similar traces into the local model's context. No training run, no model swap. Trade-off: stale traces; fixed by the steer-classification pass that already files clusters.
  Done when: a local model with injected traces matches frontier verdicts on ≥70% of replayed steer moments, no retraining.

- **Best-of-N with a hard verifier as the default executor** — FEATURE — value 4 — effort M — risk med — agent
  Why: the pack wants small models to "reach frontier results." The distinct approach here is search-over-attempts: local model runs N cheap candidates, a deterministic verifier (test, gate, diff-check) keeps the best. No frontier model in the loop at all for S tasks. Trade-off: N× compute on local hardware; idle-capacity lanes absorb it. Best-first for S tasks.
  Done when: best-of-4 local ≥ frontier single-shot on 80% of S tasks, at <10% the frontier cost.

- **Do less: collapse the 13-capability grid into 3 load-bearing ones** — CLEAN — value 4 — effort M — risk med — simplicity
  Why: the standing rules require a coverage grid across 13 capabilities × surfaces × stages — that machinery *is* the "exists but not effective" trap the user named. The unconventional approach: keep only think-before-act, verify-real, cheap-exec as first-class; demote the rest to "no gap recorded yet." Fewer cells means the sweep actually bites. Trade-off: looks like scope-cut to the steering rules; framed as "the grid is measured by steer-stopped, not cell-filled."
  Done when: the grid's empty-cell count is driven by steer-root coverage, not by a templated capability row.

- **Reuse: the guard *is* the reasoning preflight** — FEATURE — value 4 — effort S — risk low — agent
  Why: Sampo already has a guard that types refusals and a risk budget. Reuse that exact machinery as the "think before acting" checkpoint: the guard's parse of the *intended* act returns the class-match and the verify-target for free. No new preflight; the guard becomes load-bearing at decision time (the pack's "exists→used→effective" gap). Trade-off: inherits guard's current parse-gaps (T-4162) — so pair with that fix.
  Done when: the guard's decision-time parse returns a class-match on a planted repeated-steer act with no new call.

- **Forensics-first: replay the session before proposing any fix** — FEATURE — value 5 — effort M — risk med — reliability
  Why: the distinct approach to "find issues before I do" is not a new detector but a replay: on idle, Sampo re-runs the last session's user messages against its own decisions and logs every point where a steer was *nearly* needed. This is the "catch it earlier" the user keeps dropping (T-3956) as a *method*, not a test. Trade-off: compute on idle; bounded by idle-capacity lanes.
  Done when: on a replayed long session, Sampo flags ≥70% of the actual steers at the turn before the user typed them.

- **wild — The user is the ground-truth dataset, mined continuously** — FEATURE — value 5 — effort L — risk high — delight
  Why: nobody asked for this, but it's the through-line: the 573 messages *are* the spec. Turn the whole steer history into a living eval set where every new user message is scored against what Sampo already knew. The user gets a "you didn't have to say that" number that only goes up. Surprising, personal, and it directly measures the "think before I have to" goal.
  Done when: the "already-knew" rate on new messages rises week-over-week without new rules.

- **wild — Invert the burden: Sampo proves its silence** — FEATURE — value 5 — effort M — risk med — reliability
  Why: the user's complaint is that "fixed" is claimed without checking. The wild flip: Sampo is *permitted* to report done only after producing a falsifiable probe the user could themselves run (a command, a URL, a diff). If no such probe exists, the state is "claimed, unproven" — a first-class state the Board shows. This makes honesty the only low-effort path.
  Done when: every "done" on the Board links to a runnable probe; "unproven" is a visible, distinct state.

- **wild — Sampo runs a shadow twin that only *objects*** — FEATURE — value 5 — effort L — risk high — agent
  Why: instead of adding another model, spawn a cheap local "devil's advocate" twin that does nothing but object to the primary's *stated next step* before it runs. It cannot act, only return "this repeats steer-class X" or "your verify target is the log, not the artifact." Cheap, always-on, and it's the "think through before acting" made adversarial. Trade-off: a noisy objector drowns in false alarms; gated by the class-match from the guard.
  Done when: the twin's objections correctly predict ≥50% of next-turn steers on a replayed session, with <20% false alarms.

- **Do less: cut the frontier model from the common path entirely** — PERFORMANCE — value 4 — effort L — risk high — cost
  Why: the boldest distinct approach — for the 80% of S/M work, the frontier model never runs; only local + verifier. Frontier is reserved for L, novel, or dispute cases. This is the "order of magnitude, not a few percent" cut the user wants, and it only works if the local path is trustworthy (covered above). Trade-off: capability ceiling on hard tasks; the fallback keeps frontier reachable.
  Done when: mean frontier-tokens per finished task drops ≥10× with no drop in task-pass rate on the held-out S corpus.

- **Reuse: the Board is already the "real thing" — verify against it, not the log** — FIX — value 5 — effort S — risk low — reliability
  Why: the largest steer root (54) is "fixed without looking at the real thing." Sampo already renders the live Board from a real snapshot. The cheapest fix: before reporting a UI/web fix, re-render the Board panel from the *current* repo state and diff it against the claimed change. No new model, reuses the existing snapshot path (`snap-5.json` fixture). Trade-off: only covers surfaces the Board renders.
  Done when: a planted "fixed but not shipped" UI change is caught by the Board re-render before the "done" claim is filed.

- **wild — Cost is a visible, live promise, not a report** — FEATURE — value 4 — effort S — risk low — delight
  Why: the user keeps asking about cost without it being tracked per-task. Make the *predicted* cost of the current task a first-class number shown before it starts (from history), with the actual cost beside it at close. The delta is the improvement signal. It's playful, concrete, and forces the "order-of-magnitude" goal to be watched, not asserted.
  Done when: every finished task shows predicted-vs-actual cost, and the median ratio is trending toward 0.5 (under-predicted) with a live number on the Board.

Next question: Does the user want the frontier model *removed* from the default path (aggressive cost cut) or *guarded* (cost cap) — because "cheap" and "reach your capability" pull in opposite directions and no earlier idea disambiguates them?
Next question: Which of the "verify the real thing" targets is the user actually looking at (Board panel, the web UI, the terminal output, or the artifact file) — because the 54 steer-root "fixed without checking" has four distinct real-thing surfaces and the fix differs per one.
