# Brainstorm — lens: grid

Grid: **surfaces** are the build stages (brief, build, review, fix, select, land), the web UI, the CLI and plugin, and the LAN box. **Actors** are the user, the lead, builders and reviewers, the local 27B, and unattended runs. These are crossed with **missing, wrong, slow, unsafe and unclear**.

- **Constrain the local model's act turns with a grammar** — FIX — value 5 — effort S — risk low — category: build × local model × wrong
  Why: the parse rate is 89.1% against a 95% gate. "Small-model mode" changed only the prompt. Schema- or grammar-guided decoding on the LAN box changes the decoder, so the broken tool-call JSON cannot be produced. It costs no extra tokens.
  Done when: shadow-lane parse rate is at least 99% over 200 act turns, with turn latency within 5% of today.

- **Train a ledger verifier and run it in the select stage** — FEATURE — value 5 — effort M — risk med — category: select × unattended × wrong
  Why: in SWE-Gym, an outcome model trained on the agent's own trajectories lifted results from 20.6% to 32%, and LoRA beat full tuning. CodeMonkeys loses 12 points at selection. The ledger already labels every lane: accepted first time, changes asked, red train or reverted. Assumption: there are enough lanes per label after redaction.
  Done when: on held-out ledger lanes, the local verifier predicts "changes asked" with AUC ≥0.75. Kill it if AUC <0.65.

- **Use the 65 h review wait for local pre-review** — FEATURE — value 4 — effort M — risk low — category: review × lead × slow
  Why: review to last accept has a p90 of 65 h, so a 200 s local call costs nothing on the critical path. The local model runs the five lenses on the diff and attaches its findings. The Haiku reviewer confirms or drops each one, and reads less to do it.
  Done when: reviewer tokens per lane fall and the changes-round count does not rise, over 2 weeks of A/B.

- **Precompute an Agentless localization for the brief** — FEATURE — value 4 — effort M — risk low — category: brief × builder × missing
  Why: Agentless localization reached 32% at $0.70 per issue. The local model ranks candidate files and functions off-line while the task is queued. The builder gets about 300 tokens of "start here" instead of exploring. This targets first-pass quality, which the pack names as the biggest sink.
  Done when: builder read-turns before the first edit fall by ≥30%, and first-time accept does not drop.

- **Generate distinguishing tests when a fix round opens** — FEATURE — value 4 — effort M — risk med — category: fix × builder × wrong
  Why: in S*, distinguishing tests carried a 32B model close to o1. Fix rounds have a p90 of 14. When the reviewer and builder disagree, the local model writes a test that separates the two readings. The fix builder starts from a red test instead of prose.
  Done when: the median fix round count on lanes that receive such a test is ≤ that of matched controls minus 1.

- **Wild: grow candidate fixes during the wait** — FEATURE — value 5 — effort L — risk med — category: fix × local model × slow
  Why: SWE-Search gave +23%, and the wait is free compute. When changes are asked, the LAN box tree-searches N patches against the lane's tests while the lane sits idle. The fix builder is offered the best green candidate to accept or edit.
  Done when: ≥25% of fix rounds start from a local candidate that the builder keeps, measured as diff overlap of at least 50%.

- **Wild: nightly self-distillation on the LAN box** — FEATURE — value 5 — effort L — risk high — category: unattended × local model × wrong
  Why: DeepSWE shows RL on real repos lifts a 32B model to 42.2% pass@1. Each night the box takes ledger failures, rejection-samples rollouts, keeps the green ones and trains a LoRA. A new adapter is promoted only if it beats the old one on the held-out exam.
  Done when: the local model's solo exam score rises from 4/88 to ≥12/88 with no prompt changes.

- **Wild: an adversarial test twin** — FEATURE — value 4 — effort M — risk low — category: review × local model × missing
  Why: escaped bugs and reverts show that weak tests pass `prove`. During the wait, the local model writes mutants of the diff. Any mutant the task's tests don't kill goes to the reviewer as "your tests miss this".
  Done when: the reverted-after-land rate falls on lanes that had surviving mutants reported.

- **Keep the LAN model warm and its prefix cached** — PERFORMANCE — value 4 — effort S — risk low — category: unattended × local model × slow
  Why: a cold first call takes 168–235 s, and context grows from 3k to 40k tokens. Three changes: pin the shared system-prompt prefix in the KV cache, keep one resident session, and summarize the lane every 8k tokens.
  Done when: p50 first-token latency is under 20 s and turn latency at 30k context is ≤2× that at 3k.

- **Build a cost-matched, post-cutoff exam arm** — FEATURE — value 4 — effort M — risk low — category: exam × unattended × wrong
  Why: the pack cites contamination ("SWE-Bench Illusion") and notes that almost no published comparisons are cost-matched. Scenarios are drawn from this repo's ledger after the model's cutoff, and the exam reports cost per pass. That is the only fair test of "smarter than frontier".
  Done when: the exam scorecard prints dollars and seconds per passed scenario for every arm. Claude arms run only after the user says yes.

- **Show the first-pass scoreboard in the web UI** — FEATURE — value 3 — effort M — risk low — category: web UI × user × unclear
  Why: today the user learns about quality losses from alarms that mix cases (T-8885). One page per lane shows the verifier's prediction, the actual outcome, fix rounds, cost, and which local helper ran. It has states for empty, loading and error.
  Done when: a screenshot shows calibration (predicted against actual) for the last 100 lanes.

- **Redact and fence the training corpus** — SECURITY — value 4 — effort S — risk low — category: unattended × local model × unsafe
  Why: ledger trajectories can hold secrets; `resume` already holds secret-looking files. The redaction from T-0035 eval capture runs before any LoRA run or verifier dataset is built. A verifier can only reorder or flag work until it is calibrated, never block it.
  Done when: a planted fake key in a trajectory is absent from the training shard, and a test proves it.

- **Expose selection as a harness-agnostic `sampo select`** — FEATURE — value 3 — effort S — risk low — category: CLI/plugin × other agents × missing
  Why: the standing rule says Sampo isn't specific to Claude Code. Codex, Gemini CLI and opencode lanes get the same verifier ranking.
  Done when: `sampo select` ranks candidate diffs with no claude on PATH.

**Empty cells and why:**
- Web UI × unsafe: no new exposure; the UI reads the ledger only.
- User × slow on the CLI: no evidence of slowness there.
- Land × wrong: the train-red question is open, but it isn't about intelligence.
- Phone, voice and car: there are no such surfaces.

**Earlier question (lens-answerable):** the 381 unreturned reports can't be sized from the pack. Running the verifier idea over those lanes' committed diffs would give the salvage value directly.

Next question: Of lanes with changes asked, what share of review findings would a test have caught, as opposed to a judgment about taste or design? That split decides whether to invest in test generation or in the verifier.
Next question: How many GPU-hours per night are free on the LAN box after shadow lanes? That caps the tree-search and distillation ideas.
