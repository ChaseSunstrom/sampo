# Brainstorm — lens: bold bets

- **Train a ledger verifier and let it pick the winner** — FEATURE — value 5 — effort L — risk med — category: select
  Why: CodeMonkeys loses 12 points at selection, not generation. SWE-Gym's verifier trained on the agent's own trajectories lifted results from 20.6% to 32.0%, and LoRA beat full fine-tuning. The ledger already labels every lane: accepted first time, changes asked, train red or reverted. Fine-tune a LoRA on the 27B on the LAN box to score a diff plus brief as P(accept first time). Then draw 3–4 cheap Haiku candidates and land the top one. The added tokens are paid back if p90 fix rounds (14) fall.
  Done when: on a held-out slice of past lanes, the verifier's top pick has a higher first-pass accept rate than a random pick, measured at no extra cost per landed task.

- **Run a shadow review on the LAN box while the lane waits** — FEATURE — value 5 — effort M — risk low — category: review
  Why: from review to last accept takes a p90 of 65 h, mostly waiting. The 27B is too slow for the critical path, but a wait of hours makes it free. It runs the five fm-reviewer lenses when the builder finishes and returns findings to a fix lane before a human or frontier reviewer ever looks.
  Done when: the median number of change requests from the frontier review falls on lanes that had a shadow review, compared with matched lanes that didn't.

- **Constrain the local model's tool calls by grammar** — FIX — value 4 — effort S — risk low — category: local engine
  Why: the act-turn parse rate is 89.1% against a 95% gate. "Small-model mode" changed the prompt and gained nothing (9/129 vs 8/129). Fixing the decoder instead is a different approach: constrained decoding (a JSON grammar from the tool schemas in llama.cpp, vLLM or Ollama) makes malformed JSON impossible to generate.
  Done when: the shadow-lane parse rate is at least 99% over 200 turns, and the exam pass count is re-measured.

- **Give the 27B a fixed pipeline instead of an agent loop** — FEATURE — value 4 — effort M — risk med — category: build
  Why: the free loop fails on parse errors and on context that grows from 3k to 40k tokens. Agentless reached 32% at USD 0.70 with a fixed localize → repair → validate pipeline: there is no long context and no tool-call JSON. Use it for S-sized FIX tasks in shadow lanes.
  Done when: the pipeline's pass rate on the 88 exam scenarios is above the 4/88 baseline.

- **Pick between candidates with tests that tell them apart (S*)** — FEATURE — value 4 — effort M — risk med — category: select
  Why: S* took a 32B model to within 3 points of o1. When two candidates both pass `sampo task prove`, a cheap model writes an input on which they disagree, runs it, and keeps the candidate that agrees with the spec.
  Done when: on tasks with two or more passing candidates, the picked candidate's later review finds fewer issues than a random pick.

- **Predict the fix-round tasks and route them up front** — PERFORMANCE — value 4 — effort M — risk low — category: routing
  Why: first-pass quality loss is the biggest sink, and today Sonnet only runs after a red, which costs a full wasted Haiku session plus a review first. A small classifier trained on ledger features (brief length, files touched, past red rate for the area) sends likely-hard tasks to Sonnet first.
  Done when: replayed over 30 days of the ledger, the predicted cost per landed task is lower than with the current routing.

- **Write past failures into the brief before the build** — FEATURE — value 4 — effort S — risk low — category: brief
  Why: T-0217 (lessons with confidence) is deferred, and recall already exists. Overnight, the local model pulls past change requests on the same files or shape and writes 3 "reviewers flagged here before" lines into the brief. This costs no critical-path time.
  Done when: lanes whose brief carries these lines get fewer repeat review findings than lanes without them.

- **Keep the LAN box's context hot** — PERFORMANCE — value 3 — effort S — risk low — category: local engine
  Why: a cold first call takes 168–235 s. Pinning the system prompt, the tool schemas and the stack card as a cached KV prefix, and compacting context at 16k, removes most of that.
  Done when: the median first-token time on shadow lanes is under 20 s.

- **Turn the ledger into Sampo's own gym** — FEATURE — value 5 — effort L — risk high — category: training — wild
  Why: DeepSWE reached 42.2% pass@1 with RL on real repos. Every landed task here is a reproducible environment (the parent commit, the brief, the tests that went red then green). Each night the LAN box runs rollouts and RL or rejection-sampling on Sampo's own history, so the 27B becomes a specialist in this repo and this harness. It runs off the critical path, at electricity cost only.
  Done when: a weekly checkpoint beats the last one on held-out exam scenarios that were never in training.

- **Build the next tasks overnight on the local model** — PERFORMANCE — value 4 — effort M — risk med — category: build — wild
  Why: assumption: the LAN box sits mostly idle at night. It drafts diffs for the next queued tasks, so the real Haiku lane starts from a draft that passes its tests and only fixes it, with fewer turns and fewer tokens. A draft that fails is thrown away at no cost to the lane.
  Done when: lanes that start from a draft use fewer builder turns per landed task than lanes that start cold.

- **Plant bugs to test the reviewers** — FEATURE — value 4 — effort M — risk low — category: review — wild
  Why: there is no measure of how many bugs the reviewers miss. The local model plants realistic bugs in copies of landed diffs, and the shadow and frontier reviewers are scored on how many they catch. Missed kinds become new review lenses or new lines in the calling cards. This fits the standing rule that weaknesses must be found by signals Sampo didn't write itself.
  Done when: a catch-rate report per lens exists and has improved after one round of lens edits.

- **Ensemble verifiers into one hybrid gate** — FEATURE — value 4 — effort M — risk med — category: select
  Why: R2E-Gym measured either verifier type alone stuck at 42–43%, and the two together at 51%. Combine the execution signal (tests, mutation survival) with the verifier score from the first idea into one ranked gate before review.
  Done when: the hybrid ranking beats either signal alone on a held-out slice of the ledger.

- **Match a bare frontier session in a public scorecard** — FEATURE — value 3 — effort M — risk low — category: exam — wild
  Why: "Smarter than Opus" needs proof that controls for cost. Score Sampo running on local and Haiku against a bare frontier session on held-out, uncontaminated scenarios written from this repo's recent commits, at equal cost. Frontier runs only with the user's yes.
  Done when: `fm exam scorecard` prints outcome per dollar for both arms.

Next question: Of past lanes that needed fix rounds, how many had a candidate that would have passed review in the first place, which would show whether generation or selection limits Sampo?

Next question: How many idle GPU-hours a week does the LAN box have, and what share of them would nightly training and pre-builds use?
