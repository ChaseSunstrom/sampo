---
id: T-4109
type: FEATURE
tier: L
status: captured
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-10T14:14:28Z
updated: 2026-11-10T14:43:50Z
---
# FEATURE: Sampo's own tiny decision model: one shared feature step per request (hashed…
## Raw request
> FEATURE: Sampo's own tiny decision model: one shared feature step per request (hashed word and character n-grams in pure Python, plus a cached embedding from the installed nomic or bge-m3 embedder when it helps) feeding small per-decision heads (calibrated logistic or a 1-layer MLP with an abstain threshold) for every decision Sampo makes: type, tier, placement (joins task X / merges / duplicate / new), lead triage, close-holds, model routing, next-request guess; trained from the lake in seconds each night, about a millisecond per decision on the CPU with no model server; it becomes decide()'s first backend, Jeff the second opinion when it abstains, and the existing leave-one-project-out bench (exam models --loo --adopt) decides per decision whether it beats the rules and Jeff. User 2026-11-10, verbatim: 'can we make a custom NN or somnething, or a different architecture, that is insanely quick, and very lightweight, that does everything I have been wanting with sampo? etc.?'
## Interpretation
The steward: Sampo's own small, fast models do everything except writing code, so a Claude session just does the work.
- Decisions (ms, CPU): intake type and tier, fold/merge/dedupe into an open task, retier, lead triage, priority, which gate to run.
- Monitor: every 60 s it reads the orchestrator's event stream (land log, lanes, parks, CPU, JARVIS idle) and labels it ok / stalled (over 1.5x typical) / false park / idle builders / needs restart; it acts only through an allow-listed set of sampo verbs and reports the rest.
- Text (small generator, Jeff base + LoRA): briefs from a request (ACs, verify commands, steps), close fields, changelog lines, commit messages, moons and their funnel.
- Bookkeeping off Claude: brief, evidence and finish are written from the request, the diff and the test runs, so a session makes no sampo task calls.
Assumptions: the training labels come from Sampo's own history (about 4,100 tasks, the ledger, decisions.md, the moons funnel); HF sets only warm-start (licences checked per set); training runs where the Jeff LoRA trains (the GPU), never by installing anything new on the desktop.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a Claude session finishes a task with zero sampo task calls of its own: the steward writes brief, evidence and finish — verify with `python3 plugin/tests/run.py test_steward`
- [ ] each steward head is live only when its leave-one-project-out exam beats the rule (baseline in the Approach) — verify with `sampo exam models --loo`
- [ ] the monitor flags a stalled land, a false park and idle builders on replayed ledger windows — verify with `python3 plugin/tests/run.py test_steward -k monitor`
## Non-goals
## Approach (options → choice → why)
Options:
A. One small generalist LLM for everything: simplest, but seconds per call, GPU-bound, and nothing to gate per decision.
B. One shared tiny feature step (hashed n-grams plus a cached small embedding) feeding per-decision heads (logistic or a small MLP): ms on CPU, each head gated alone.
C. Nearest past example: do what was done for the most similar past item; no training at all.
D. A sequence head over event windows for the monitor.
Choice (amended after the user's "it doesn't need to just be a classification model"): two tiers. Tier 1, B with C as each head's first feature and D for the monitor: microseconds, every hook, every decision. Tier 2, a small acting model (Jeff base + LoRA, tool calls over an allow-list of sampo verbs) that does the non-code work itself: writes briefs, evidence and finishes, unparks and restarts the land loop, writes moons and runs their funnel; tier 1 decides when tier 2 is needed, and Claude is called only to write code.
Why: the exam already says what wins per decision, a head is live only when its leave-one-project-out exam beats the rule (exam models --loo --adopt) and live agreement stays over its floor, and a head costs microseconds, so it can run on every hook.
Labels: tier from what the task turned out to be (files and lines in its diff), not the guessed tag; monitor actions from what the session did next after each event window; fold/merge from tasks later merged or dropped as duplicates.
Warm start (HF): GitHub issue classification sets for type; bigcode/commitpackft for commit and changelog lines; princeton-nlp/SWE-bench problem statements for brief writing; log anomaly sets for the monitor.
Baseline to beat (exam m20261110-081044128, 159 held-out items over 9 projects): intake-type rule 70.4%, best small models tev1:4b 83.5% on 53.5% of items and d3:4b 78.6% on 70.4%, kev:4b adopted then demoted by its live agreement (160/280); intake-tier rule 38.4% = the majority guess, no model beats it (the tag labels are noise); Jeff not measured (its server was down: 159/159 errors).
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-10T14:14:28Z created
- 2026-11-10T14:14:36Z set priority=urgent
- 2026-11-10T14:19:13Z steer (user 2026-11-10): "how can we make a small model to monitor the orchestrator ... and other things, like moons, etc.? basically everything besides writing code, and also, we can use HF training sets, etc. and make it so you don't need to plan tasks or worry about sampo stuff, you can just do" -> scope widened from per-decision heads to a steward: small models own all of Sampo's non-code work, Claude only codes
- 2026-11-10T14:21:07Z steer (user 2026-11-10): "and it doesn't need to just be a classification model" -> the steward is generative and acting too: a small tool-calling model (Jeff base + LoRA) that runs the sampo verbs itself (writes briefs, evidence, finishes, unparks, restarts the land loop, writes moons and their funnel), with the classifier heads as its fast cheap first pass and the exam as its gate
- 2026-11-10T14:30:29Z steer (user 2026-11-10): "how come the other models are big and still suck? how big would this model be? and its architecture? also you can train on JARVIS" -> answered: the 4-9B models are prompted, not trained on Sampo's labels, and size is project-relative (in 4 of 9 held-out projects the pooled majority is right 9-14% of the time while the project's own top size is right 59-78%), so tier needs the project's own history as a feature and a time-split exam (earlier tasks train, later ones test) beside the whole-project holdout. Sizes: tier 1 about 1-5M params (hashed n-gram table, heads), 5-20 MB, about 1 ms on CPU plus a cached embedding; tier 2 = Jeff's base (Qwen3.5, hidden 1024, 1.7 GB bf16, about 0.8B) + LoRA adapters of 10-40 MB. Training on JARVIS: 2x RTX 3090 24 GB (about 20 GB each held by loaded models now), 10 cores, 46 GB RAM: train in a window when a card is free, never by unloading the user's Ollama models
- 2026-11-10T14:30:29Z steer (user 2026-11-10): "and the sampo model could be that reasoning/neuralese layer I was asking about earlier, for smaller models" -> tier 2 also serves T-3005's reasoning layer: for any model it writes the compact thought state (goal, facts, hypothesis, next check, confidence) as text; for open-weight models whose forward pass we run (llama.cpp or HF on JARVIS) a learned projector (a few M params per base family) turns its hidden state into a few soft prefix tokens in the worker's embedding space, trained Coconut-style (text thoughts replaced by latent ones step by step) with the worker frozen and tests as the reward; each form its own exam arm against native thinking on Louhi held-out. Joins T-3005 (umbrella), T-3007 (hidden-state probes), T-2996 (own small model, blocked on T-2878/T-2971 since 2026-11-05)
- 2026-11-10T14:37:28Z steer (user 2026-11-10): "no, I meant training on the JARVIS sampo session, train the models on this PC, also, how are we going to make it so this works on every project right away, and doesn't need to run forever to classify tasks in new projects" -> corrected: JARVIS is a data source, not the trainer: its Sampo session (705 tasks, 23,755 ledger events, 223 transcripts, 1.2 GB) is copied read-only to this PC beside this machine's own (4,100+ tasks, the lake's 9 projects) and kept out of every repo; training runs here (RTX 5070 Ti 16 GB: tier 1 on the CPU in seconds, tier 2's LoRA on the GPU). Cold start, so a new project is served from its first capture: (1) at first contact read the repo's git history (about 1,000 commits in a second or two): each commit's message and diffstat is a labelled example of that project's own scale and a nearest-neighbour row; (2) read the repo itself (file and symbol index): at capture, how many files the request's words match is a size feature that means the same in every project; (3) the shared heads use only features that transfer (normalised by the project's median commit, not raw counts) and are trained once over every project; (4) each new task is a new neighbour at once (no retraining), the heads retrain nightly in seconds; (5) under the confidence bar the rule answers, so a new project is never worse than today; (6) the exam gets a cold-start arm: a held-out project with only its git history, scored on its first 20 tasks. Classifying is about 1 ms; the 3-hour exam was the 4-9B models answering, not the method
- 2026-11-10T14:38:27Z steer (user 2026-11-10): "what if its a complete new project with no git history" -> cold-start ladder, no history needed: (1) the shared heads read what every request carries: its words (type transfers well across projects), its scope signals (named paths, how many parts and verbs, schema/API/security words), and the repo's state (empty repo: early tasks are scaffolding); (2) borrow the scale of the nearest projects in the lake by stack and wording (a new Rust CLI takes other Rust CLIs' size mix); (3) re-size after the plan (steps and files planned) and after the first diff (its real size), so a wrong first guess fixes itself inside the task (T-4106's retier); (4) every finished task is a labelled example at once, so about 5-10 tasks give the project its own scale; (5) under the bar the rule answers. Exam arm: a held-out project with no git and no tasks, scored on its first 20
- 2026-11-10T14:40:23Z steer audit T-4115: the steward's monitor is the actuator the audit's cross-cutting finding asks for (detectors only print); its miss head replaces selfaware.py's regexes (17% recall on steers)
- 2026-11-10T14:43:50Z steer (user 2026-11-10): "why does everything have to be nightly, what if the user only has sessions open during the day" -> no clock schedules: cheap work runs at its event, retraining after enough new examples, heavy work in the next idle stretch with a deadline (see the need-and-idle task)
## Follow-ups captured
