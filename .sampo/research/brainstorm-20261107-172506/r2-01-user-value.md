# Brainstorm — lens: user value

- **Mine the user's corrections into a labelled corpus** — FEATURE — value 5 — effort M — risk low — category: measurement
  Why: the pack says Sampo only improves after the user names a miss, yet no data set of those misses exists. A local model labels each user message as correction, new ask or praise, and links it to the output it corrected. Every critic, rubric and cascade in the earlier slates would be gated on this one corpus.
  Done when: `sampo corrections` lists the last 30 days of corrections with the labelled output, and a hand-checked sample of 50 agrees on at least 85%.

- **Check every message's asks against the close** — FEATURE — value 5 — effort M — risk low — category: intake
  Why: the user's messages bundle 3–4 asks ("how come… also… and other things…"). Split each message into atomic asks at intake, embed each one, and at close match each to evidence. The receipt reads "4 asks: 3 done, 1 deferred because X".
  Done when: a replayed 4-ask message yields 4 ledger lines, and the close fails if one has neither evidence nor a stated deferral.

- **Re-verify standing claims on a schedule** — FEATURE — value 5 — effort M — risk med — category: trust
  Why: the user asked "I thought performance was fixed 600 tasks ago". "Fixed" was never a claim with an expiry. Each closed "X is fixed or holds" stores a probe command and a re-check interval, and a stale or failing claim is flagged at session start.
  Done when: reverting a CPU fix on a scratch branch makes the claim register show it red within one cycle, naming the original task.

- **Lint the standing steers against each other** — CLEAN — value 4 — effort M — risk low — category: rules
  Why: there are 60 or more standing rules, and some pull against each other (never interrupt vs confirm outward actions, push without asking vs ship gates). Embed them, find near-duplicates and tensions with a local judge, and propose merges or an explicit precedence.
  Done when: `sampo decide --lint` reports at least one real duplicate or tension from the current rules, and each finding quotes both lines.

- **Answer "can Sampo do X, and why not?" from the repo** — FEATURE — value 4 — effort S — risk low — category: self-knowledge
  Why: the user had to ask whether Sampo uses embeddings natively and why it never did. `which.py` finds verbs but doesn't answer capability or history questions. Retrieve code, ponytail notes and closed briefs, then answer yes/no with file pointers and the recorded reason.
  Done when: `sampo can "use a reranker"` answers "no" and cites the recall.py ponytail note. `sampo can "ward a venv python"` answers "yes" and cites T-3714.

- **Explain a recurring problem and where it came back** — FEATURE — value 4 — effort M — risk med — category: diagnosis
  Why: "why is it still a problem" has no verb. Retrieve past fix tasks for the symptom, re-run their tripwires, and bisect the first commit where the property failed.
  Done when: given "CPU is high again", it names the earlier fix task and the first regressing merge, with the numbers.

- **Run new models through the steers before routing them** — FEATURE — value 4 — effort M — risk low — category: routing
  Why: `models.newest` adopts new models automatically, and purposes are routed from model cards. The user's standing rules are the real acceptance test, so replay steer-shaped scenarios against a candidate and route it only if it passes.
  Done when: a model with a failing steer score is not selected by `for_purpose`, and the reason shows in `sampo louhi models`.

- **Add a quality dial per project** — FEATURE — value 3 — effort S — risk low — category: settings
  Why: local critics are free and frontier tokens are scarce, but the user has no way to say how thorough they want a project. The dial has three positions (fast, careful, exhaustive), each mapping to how many local critics and cascades run before showing output.
  Done when: switching the dial changes which stages appear in the pipeline trace, and the fast position adds no hook latency.

- **Trim the close receipt to what the user reads** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: the user has complained about legibility and the pack has a "Close-out legibility" deferral. Track which receipt lines the user's next message responds to, and drop sections never referenced while keeping safety lines.
  Done when: after 20 closes, never-referenced optional sections are collapsed. Failures and deferrals still always show.

- **Point at a screenshot to teach a layout rule (wild)** — FEATURE — value 4 — effort M — risk med — category: UI QA
  Why: the empty grid slot beside TESTS was found by the user, not by a gate. Circling the flaw and typing one phrase compiles a deterministic layout lint, plus a critic prompt, run on every later UI change.
  Done when: one annotated screenshot makes the lint fail on the original flaw and pass on the fixed render.

- **Raise rigor automatically when the user sounds exasperated (wild)** — FEATURE — value 4 — effort S — risk med — category: adaptation
  Why: phrases like "I shouldn't even need to say that" signal a systemic miss, not a one-off. A local tone classifier triggers a sibling sweep, switches the quality dial to exhaustive for the session, and files the class as a standing check.
  Done when: replaying those two messages from today triggers the sweep and the dial change, and a neutral message does neither.

- **Build an "unasked" branch overnight (wild)** — FEATURE — value 4 — effort L — risk high — category: initiative
  Why: Sampo can predict next asks from the correction corpus and the inbox. It prepares the top 3 on an unmerged branch with proofs, and the user sees it as a diff in the morning card, never auto-merged.
  Done when: the branch exists with passing gates, nothing has touched main, and the next-ask hit rate is reported against what the user actually asked.

Next question: Once the correction corpus exists, which 3 classes of correction does the user repeat most, and does a cheap pre-ship critic catch them at 80% precision or better?
Next question: What is the smallest sign, in the user's own next message, that proves a given close needed no correction, and can Sampo log it without asking?
