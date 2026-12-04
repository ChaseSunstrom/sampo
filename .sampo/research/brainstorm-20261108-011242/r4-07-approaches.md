# Brainstorm — lens: approaches

- **Ship the thinking protocol as an on-demand category skill, not resident rules** — FEATURE — value 5 — effort M — risk low — category: skills
  Why: the user asked for category skills "loaded at the moment they fit" and for lean context, so the protocol is loaded by a hook at the first non-trivial edit intent. It carries readings, approaches, falsify and crossbreed in about 40 lines. Trade-off: the hook can misfire on S tasks, so the zero-model classifier in the next idea gates it.
  Done when: a session on an L brief loads the skill once (logged in the skill-use ledger), an S brief never loads it, and resident rule bytes don't grow.

- **Route by kind with a zero-model classifier and a 5-line protocol each** — FEATURE — value 4 — effort S — risk low — category: depth
  Why: the exam has three kinds (ambiguous, exists, race) and the protocol is one-size. Each kind gets only its own steps (ambiguous: list readings; exists: run the existence probe; race: spawn lanes), and "obvious" gets nothing. Trade-off: a misclassified brief gets the wrong protocol, so an unsure result falls back to the full one.
  Done when: the classifier labels the 27 scenarios at ≥ 80% agreement with their kind, and tokens per verified result drop on the "obvious" scenarios.

- **Arm the exam with native effort settings** — FEATURE — value 4 — effort S — risk low — category: baseline
  Why: the "use what exists" option is untested. Map tier to the model's own reasoning effort and run three arms: effort only, scaffold only, both. Trade-off: if effort alone wins, much scaffolding is deleted, which is the point.
  Done when: `fm exam` reports the three arms' readings recall and tokens per result on the 9 held-out scenarios.

- **Reuse the exam's scenario writer as a runtime ambiguity generator** — FEATURE — value 4 — effort M — risk med — category: reuse
  Why: a tool-less child already writes ambiguous scenarios without seeing Sampo's code. Asked "what is the nastiest second reading of this brief?", it supplies readings the planner's anchoring hides. Trade-off: it must never see held-out scenarios, so the runtime prompt is fenced to a fresh context.
  Done when: on train scenarios the child's readings raise recall over the planner alone, and a leak check finds no held-out text in its input.

- **Take the union of K cheap readings samples, deduped, then one strong pick** — FEATURE — value 4 — effort M — risk low — category: recall
  Why: the exam scores recall against an answer key, and union-of-samples raises recall where a vote throws away minority readings. Dedupe uses a canonical key per reading. Trade-off: precision drops, so the strong pick must prune.
  Done when: recall on train rises by a set margin over a single pass with precision no lower than baseline minus a stated tolerance.

- **Score readings with a free embedding arm** — CLEAN — value 3 — effort M — risk low — category: exam
  Why: the standing rule prefers free arms for selection. Match each emitted reading to the answer key by local embedding plus rerank, with no judge tokens, and use the judge only on disagreements. Trade-off: paraphrase misses lower measured recall.
  Done when: the free arm agrees with the judge on ≥ 85% of reading matches across the 27 scenarios.

- **Test plans with a cold restate pass** — FEATURE — value 3 — effort S — risk low — category: falsify
  Why: a tool-less child sees only the plan and must restate the request and list what the plan does not cover. Gaps against the brief are dropped readings. This is cheaper than a full falsifier and checks the plan's text, not the code. Trade-off: it only catches omissions, not wrong choices.
  Done when: on planted-omission scenarios the restate pass flags the omission ≥ 70% of the time.

- **Gate depth on the model's own uncertainty (local models)** — PERFORMANCE — value 3 — effort M — risk med — category: depth governor
  Why: assumption: smith on a local engine exposes logprobs. A confident first-approach statement skips depth and a flat distribution deepens it. Trade-off: confidence is poorly calibrated on some models, so it needs an exam check first.
  Done when: logprob-gated depth matches fixed-depth recall on train at lower tokens, or the idea is dropped with the numbers recorded.

- **Borrow rival harnesses as free readers** — FEATURE — value 3 — effort M — risk med — category: cross-model
  Why: Codex, Gemini CLI and opencode are already supported, and readings from another vendor's quota cost nothing against the Kalevala cap. Assumption: they are logged in, and T-0336 (live verification) is blocked. Trade-off: the brief leaves the box, so it needs an explicit setting and a redacted brief.
  Done when: with the setting on, a brief's readings include at least one from a non-Claude agent. With it off, nothing is sent.

- **Grade the Approach section against the train rubric before editing** — SECURITY — value 3 — effort M — risk high — category: self-check
  Why: a cheap judge scores the plan against the public half of the rubric. Goodhart is the risk, so held-out judging stays hidden and a drift alarm compares the two. Trade-off: it can teach the planner the rubric's vocabulary instead of the thinking.
  Done when: train and held-out scores rise together, and a lint finds no exam-corpus vocabulary in the plans.

- **Wild: plan from an anonymised brief** — FEATURE — value 3 — effort S — risk low — category: anchoring
  Why: assumption: first instincts anchor on names and terms. Plan twice, once on the real brief and once with entities and verbs renamed. The diff in approaches shows what the names were driving.
  Done when: on 9 train scenarios, the anonymised pass produces at least one approach the plain pass missed on a measurable fraction of them.

- **Wild: let a literal genie execute the plan** — FEATURE — value 3 — effort M — risk med — category: falsify
  Why: a sandboxed child carries out the plan text as literally as possible and reports where the plan allowed a wrong result, which shows underspecified readings more concretely than critique does.
  Done when: on planted-underspecification scenarios the genie's report names the planted gap in ≥ 60% of runs.

- **Wild: sleep on it for L tasks** — FEATURE — value 2 — effort S — risk low — category: time-shift
  Why: assumption: the queue already waits between ticks. The L plan is written, parked, and re-read by a fresh context on the next drive tick before the first edit. Fresh eyes act as the falsifier, at no extra planning tokens.
  Done when: the second read changes the chosen approach on a measurable share of L tasks, or the idea is dropped.

Next question: which of these arms (skill, effort setting, union, exemplars) wins per exam kind on train, and what is the cost-per-recall ordering?
Next question: does the held-out third move with the train third once any arm ships, or does it flatten (a Goodhart signature)?
