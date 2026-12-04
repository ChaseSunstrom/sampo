# Brainstorm — lens: approaches

I’ll focus on **distinct solution architectures** for the stated targets (10x cheaper, faster, one-shot, no silent breakage, general), including reuse, unconventional, and do-less options, and I’ll avoid repeating the ideas already listed.

- **Run Sampo as a “compiled chore compiler” that emits a tiny DSL, then executes it deterministically** — FEATURE — value 5 — effort L — risk med — category: architecture
  Why: The user keeps asking for “one shot” and “not back-and-forth”; today the lead spends turns on review rounds, plan-gate retries, re-queuing, and flake diagnosis. A compiler step could transform brief+repo facts into a plan graph where each node is a card/checker/apply step, and the executor runs with no LLM turns unless a node emits a typed failure. Evidence: lead spends most turns on chores; 59% of weekly limit used; 3-4 plan-gate refusals per M plan.
  Done when: a new brief produces a compiled plan and the run completes with ≤1 LLM turn for a low-risk task, with a recorded turn count in the receipt.

- **Reuse the user’s existing “sampo code” headless runner as the entire orchestration backend, and treat Claude Code as an optional front-end** — FEATURE — value 5 — effort M — risk med — category: reuse
  Why: The user explicitly wants “if I ask you to do something, you should be able to do it without me running a command,” and the pack notes headless runs currently can’t edit because of sensitive path refusals. If we make `sampo code` the default engine (with a guarded apply path), Claude Code becomes just one of many harnesses, satisfying generality. Evidence: headless resolver refused 9/16; “not just Claude Code plugin.”
  Done when: a task launched from a plain prompt runs end-to-end on `sampo code` with no `claude` on PATH, and the same brief passes a conformance test on both harnesses.

- **Replace “reviewer rounds” with a single adversarial verifier model that emits a typed verdict and a patch** — FEATURE — value 4 — effort M — risk med — category: one-shot
  Why: Round trips are a major cost: builders return, reviewer finds issues, fix round, second review; security fixes needed 2-4 rounds. A single adversarial pass that returns (pass/fail, minimal patch, proof) could collapse 2-4 rounds into 1. Evidence: “reports with a typo in a close field fall to a hand close,” 2-4 rounds for security fixes.
  Done when: the median number of review rounds per landed task drops from 2+ to 1, measured over the next 50 closes.

- **Do less: stop trying to make every lane parallel and instead serialize “hot” lanes on shared modules, parallelize only disjoint ones** — CLEAN — value 4 — effort M — risk low — category: reliability
  Why: The pack shows 11+ lanes parked on conflicts in a few giant shared modules (cli.py, train.py, lanes.py, core.py). Forcing parallelism on those files creates the conflict parks and the 42-minute gates. A scheduler that detects file overlap and serializes those lanes while parallelizing disjoint lanes would reduce conflict parks and gate time without touching model cost. Evidence: conflict parks; 42-minute gate blamed 16 lanes for one flake.
  Done when: conflict parks per day drop by ≥50% and mean gate time stays under 15 min on the next 5 trains.

- **Unconventional: use a “state token” as the only context, and make every agent (lead, builder, reviewer) read/write only that token plus a diff** — FEATURE — value 5 — effort L — risk high — category: token economy
  Why: The lead’s 180k context re-read is a major cost, and the user wants 10x cheaper. If we define a compact state token (tree hash, open briefs, recent verdicts, next actions) that is <2k tokens and is the only thing passed between agents, we eliminate the bulk of context re-reads. This is a different approach from “batch independent chores”; it changes the data model. Evidence: 59% of weekly limit used; 180k re-read mentioned in “Ideas so far” (which I am allowed to go past).
  Done when: a full task run completes with total context passed across all agents ≤20k tokens, and the state token is the only persistent artifact.

- **Reuse the free JARVIS local models as a “cache layer” for all deterministic checks, so Claude is only called for judgment** — FEATURE — value 5 — effort M — risk low — category: cost
  Why: The pack says JARVIS models are free and unlimited, yet 0 of ~120 lanes ran on a local model. If we route all deterministic checks (flake re-runs, shape tests, conflict detection, close-field validation) to local models, Claude is reserved for planning and adversarial review. This is a different approach from “local-model reflex router” (which is about pre-running chores); this is about making local models the default for all non-judgment work. Evidence: 0 of ~120 lanes on local models; JARVIS is free.
  Done when: ≥80% of gate checks run on JARVIS, and Claude token usage per landed task drops by ≥50%.

- **Do less: stop re-queuing parked lanes and instead “age out” lanes that have been parked >2h, then re-baseline them fresh** — CLEAN — value 3 — effort S — risk low — category: reliability
  Why: The pack shows lanes parked for hours (10 GB of worktrees, 60 merged lanes left open). Re-queuing them forces the lead to re-read briefs and re-run diagnostics. If we age them out and re-baseline, we avoid the cost of stale context and the disk pressure. Evidence: 60 merged lanes left open; 10 GB of worktrees; disk fell to 2.6 GB.
  Done when: disk usage from parked lanes stays under 2 GB, and no lane is re-queued after being parked >2h.

- **Unconventional: make the “land” step a two-phase commit where the first phase is a shadow run on a clone, and the second phase is the real merge, with a 24h veto window** — FEATURE — value 4 — effort L — risk med — category: safety
  Why: The pack shows a WIP merge committed conflict markers into cli.py, turning 77 test classes red. A shadow run would catch that before the real merge. The 24h veto window gives the user a chance to intervene without slowing the pipeline. Evidence: conflict markers committed; 77 test classes red; “quality is never traded away.”
  Done when: 0 conflict markers or syntax errors are committed to trunk over the next 50 trains, and the shadow run time is <5 min.

- **wild — Use a “chore market” where agents bid for chores using a token budget, and the cheapest bidder wins** — FEATURE — value 3 — effort L — risk high — category: wild
  Why: This is a different approach to cost control: instead of routing by risk or by model tier, we let agents bid for each chore using a shared token budget. The cheapest agent that can complete the chore wins. This could discover unexpected efficiencies (e.g., a local model beats Claude on a specific chore). Evidence: 59% of weekly limit used; user wants “10x cheaper.”
  Done when: the median cost per chore drops by ≥30% over the next 20 tasks, and at least one chore is won by a local model that was not originally routed to it.

- **wild — Make the pipeline itself a “self-hosting” system where the lead is replaced by a tiny state machine that reads the event bus and calls cards** — FEATURE — value 3 — effort L — risk high — category: wild
  Why: The user keeps asking to “delete the lead,” but the ideas so far treat the lead as an exception inbox. This goes further: the lead is not a model at all, but a deterministic state machine that reads the event bus and calls cards. Claude is only called when the state machine hits a typed failure. Evidence: “give the loop one headless orchestrator; the lead becomes an exception terminal” is in the ideas, but this is a different approach: the orchestrator is not a model, it’s a state machine.
  Done when: a full task run completes with 0 Claude turns for the orchestrator, and the state machine’s decisions are logged and replayable.

- **wild — Use a “cost duelist” that runs two versions of the pipeline (current vs. proposed) on the same task and measures the difference** — FEATURE — value 4 — effort M — risk low — category: wild
  Why: The user wants “10x cheaper,” but there’s no baseline. A duelist would run the current pipeline and the proposed pipeline on the same task, measure token usage, wall clock, and one-shot rate, and keep the winner. This is a different approach from “recover the user’s hand-work as the baseline”; it’s a continuous A/B test. Evidence: 59% of weekly limit used; “10x cheaper” is a goal but not a number.
  Done when: the duelist runs on every new task and reports the cost difference, and the pipeline is automatically updated to the cheaper version if the difference is ≥20%.

Next question: What is the hard per-run token ceiling the user will actually set, so the cost duelist and chore market can be tuned to a number rather than a vibe?
Next question: Which of the five guarantees (undo, seal, lease, fence, redact) is currently *absent* in the apply path, so the two-phase commit can be built in the right order?
