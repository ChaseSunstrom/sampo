# Brainstorm — lens: test-time compute for small models

- **Rehearse the review on the LAN box while the lane waits** — FEATURE — value 5 — effort M — risk low — category: review
  Why: review-to-last-accept p90 is 65 h and changes rounds p90 is 9, so the biggest cost is quality lost at first pass. That wait is idle time the 27B can use with zero critical-path cost. It runs the five-lens fm-reviewer charter K=4 times at temperature 0.7 on the diff and keeps only findings that 3 of the 4 runs agree on (self-consistency). The builder or the fix lane gets those findings before the real review starts. Cost: local tokens only. One fix round avoided saves a full builder session plus a review.
  Done when: over 30 lanes, ledger changes rounds per landed task fall against shadow-off lanes, and frontier review tokens per landed task do not rise.

- **Constrain tool-call decoding with a grammar** — FIX — value 5 — effort S — risk low — category: reliability
  Why: act-turn parse rate is 89.1% against a 95% gate. The LAN box runs llama.cpp/vLLM-style servers, which can force JSON-schema or GBNF output so malformed tool calls cannot be emitted. Prompt tweaks ("small-model mode") already failed; this changes the sampler, not the prompt. Adds roughly zero tokens.
  Done when: the shadow-lane parse rate is ≥99% on the 88 exam scenarios with an unchanged pass count or better.

- **Select among candidates with a hybrid verifier, not generate more** — FEATURE — value 5 — effort M — risk med — category: select
  Why: CodeMonkeys lost 12 points to selection, and R2E-Gym's hybrid verifier beat either verifier alone by about 8 points. Shadow lanes already produce a second patch beside the real lane. The selector combines the execution signal (`sampo task prove` red→green, tests the other candidate wrote) with a local execution-free judge, and it decides which patch enters the train.
  Done when: on the replayed ledger, the hybrid pick's accept-first-time rate beats "always take the real lane" by ≥5 points.

- **Train an outcome reward model from the ledger as a LoRA on the 27B** — FEATURE — value 5 — effort L — risk med — category: verifier
  Why: SWE-Gym raised Best@16 from 20.6% to 32% with a verifier trained on its own trajectories, and LoRA beat full fine-tuning. Sampo's ledger already labels each lane accepted-first / changes / train-red / reverted. The ORM scores a finished diff plus trajectory before review. Low scores route to one Sonnet repair pass instead of a review round.
  Done when: the ORM's AUC for "accepted first time" is ≥0.75 on a held-out month of the ledger.

- **Spend compute by difficulty, not uniformly** — PERFORMANCE — value 4 — effort S — risk low — category: routing
  Why: S* and Best@N gains come from sampling hard problems more. Easy tasks need N=1. The ORM or rehearsal score plus task size sets how many local samples and debug rounds a lane gets (0, 4 or 16). This replaces the fixed Haiku→Sonnet ladder with a measured one.
  Done when: local GPU-hours per landed task stay flat while the hard-bucket first-pass rate rises.

- **Pre-chew briefs at intake: localize, vote, draft tests** — FEATURE — value 4 — effort M — risk low — category: brief
  Why: tasks sit in the queue for hours or days, and nothing new may go on a builder's start path. At filing time the 27B samples K Agentless-style localizations and keeps the majority-vote files and symbols. It drafts candidate failing tests and stores both on the task. The builder then starts from a narrower context and does not have to discover the files itself.
  Done when: builder read/grep turns per lane fall by ≥20% on tasks with a pre-chewed brief.

- **Generate distinguishing tests when two patches disagree** — FEATURE — value 4 — effort M — risk low — category: select
  Why: S* selected among 16 samples by tests that tell candidates apart and nearly matched o1. Sampo already has two candidates (the real lane and the shadow lane). Where their behaviour differs, the local model writes inputs that expose the difference, runs both patches, and asks the task spec which output is right.
  Done when: these tests catch ≥1 real-lane bug per 20 lanes that the review later flagged.

- **Run the local agent as a fixed pipeline, not a free loop** — CLEAN — value 4 — effort M — risk low — category: local lanes
  Why: context grows from 3k to 40k tokens and every turn slows, and the 27B passes only 4/88 on its own. Agentless reached 32% at USD 0.70 per issue with localize→repair→validate. Each stage starts with a fresh, short context, so turn latency stays flat.
  Done when: shadow-lane exam passes rise above 4/88 with a median context ≤10k tokens.

- **Keep the LAN model warm with cached repo prefixes** — PERFORMANCE — value 3 — effort S — risk low — category: latency
  Why: a cold first call takes 168–235 s. Pin the model in memory and keep a prefix/KV cache of the stable prompt head per repo (charter, stack card, map). Re-warm it on trunk advance.
  Done when: p50 first-token time for shadow calls is under 10 s.

- **Draft the train-red repair on the LAN box before anyone looks** — FEATURE — value 4 — effort M — risk med — category: fix
  Why: fix rounds have a p90 of 14 and train reds bounce lanes. On a red, the 27B runs a tree search (SWE-Search reported +23% relative) over minimal edits against only the failing tests. A passing candidate is attached to the fix lane as a suggestion and is never auto-landed.
  Done when: ≥30% of train reds have a local candidate that the fix lane adopts or matches.

- **Replay failed lanes overnight to mint lessons (wild)** — FEATURE — value 4 — effort M — risk med — category: learning
  Why: wild. The LAN box idles at night. It re-runs every failed or many-round lane from that day with high-N search until it finds what passes review. It distils the difference into a lesson or stack-card line, and T-0217 lesson confidence then weights it by later first-time passes.
  Done when: lessons minted this way show a measurable rise in first-pass rate when recalled.

- **Self-improve by expert iteration on your own wins (wild)** — FEATURE — value 5 — effort L — risk high — category: training
  Why: wild. DeepSWE-style RL is out of budget, but rejection-sampling fine-tuning is not. Every week, LoRA-tune the 27B on its own shadow trajectories that the verifier and review accepted. Re-exam each version and keep the adapter only if the held-out exam improves. The project's own code becomes the curriculum.
  Done when: three successive adapters each raise held-out exam passes, and contamination is checked against train lanes.

- **Mutate landed commits into an endless exam (wild)** — FEATURE — value 4 — effort M — risk low — category: eval
  Why: wild. The 88 scenarios limit both measurement and ORM training, and "SWE-Bench Illusion" warns about memorization. The 27B injects plausible bugs into landed code (a reverted hunk, a flipped condition) and keeps a mutant only if the project's tests catch it. Each kept mutant is a fresh, uncontaminated task.
  Done when: ≥500 validated mutant tasks exist and the ORM trained on them generalizes to real ledger outcomes.

- **Debate between two local samples before a review verdict (wild)** — FEATURE — value 3 — effort S — risk med — category: review
  Why: wild. Self-consistency votes, but debate catches correlated errors. One 27B instance defends the diff and another attacks it. Only attacks that survive a rebuttal and quote a line go to the builder, which cuts noisy findings.
  Done when: the precision of forwarded findings (later confirmed by review) is ≥70%.

On the earlier question about the 65 h wait: through this lens it is the free compute budget. Most ideas above spend it, and none touch the critical path.

Next question: What GPU memory and throughput does the LAN box actually have (tokens/s, concurrent streams)? That sets the realistic N for best-of-N, and whether a 27B LoRA can train there at all.
Next question: How many ledger lanes have enough trajectory detail (diff, tool calls, review verdict) to serve as ORM training data, and how many are on repos other than Sampo itself?
