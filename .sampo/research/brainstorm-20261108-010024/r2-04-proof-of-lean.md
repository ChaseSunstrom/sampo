# Brainstorm — lens: proof of lean

Answering an earlier question first: the pack gives no hook p95 budget in milliseconds. Set it from data, as baseline p95 plus twice the bench's measured noise floor, once idea 4 records that floor. Every idea below except the Cite-or-cut wild one runs with no GPU and no Ollama.

- **Bind a lean receipt to the tree hash** — FEATURE — value 5 — effort M — risk low — category: verification
  Why: the gates today (`bench_hooks.py --runs 20`, `fm doctor`) print numbers but leave no artifact. A ratchet file records a bar and proves nothing about a given commit. A receipt holds hook p95s, resident bytes per source and the guard-corpus pass hash, keyed to the tree hash. `fm ship` and the merge train would refuse a missing or stale one.
  Done when: editing a hook file without regenerating the receipt makes `fm ship` refuse with "lean receipt stale for tree X".

- **Make `sampo update` print a lean delta and refuse a worse receipt** — FEATURE — value 4 — effort M — risk med — category: updates
  Why: T-3874 adds automatic updates on by default, so users receive code unattended. The update would run the receipt on the staged version and print "+3 ms p95, −400 B resident". It would keep the old version if the guard corpus fails or lean worsens past the bar. It would also precompile the hooks' `.pyc` so the first session after an update isn't cold.
  Done when: a staged version with an injected 50 ms sleep is rejected and the old version stays active.

- **Mutation-test the hook fast paths and size gates** — SECURITY — value 5 — effort S — risk low — category: guard
  Why: `bench guard --mutate --module X --flip --func F` already exists (merge T-3273). Lean work adds prefilters and size gates in front of the Ward. Survivors from flipping a comparison in a prefilter are guard assertions that are missing.
  Done when: a mutation run over the hook prefilter modules lists zero survivors, or each survivor has a new failing-then-passing test.

- **Gate on CPU-seconds and noise floor, not wall time** — FIX — value 4 — effort M — risk low — category: bench reliability
  Why: up to 20 lanes run concurrently, and T-3436 already notes a load-time flake. The bench should report user+sys CPU, run an idle control, store its own noise floor, and fail only on a regression larger than that floor.
  Done when: running the bench under 8 busy lanes and idle gives the same pass/fail verdict on an unchanged tree.

- **Fit a complexity curve for resident bytes and hook ms against N** — PERFORMANCE — value 4 — effort M — risk low — category: scaling
  Why: the user wants one library index with only pointers resident, and 1396 skills exist today. Run the hooks against synthetic 1×, 10× and 100× skill, lesson and task counts. Fit the slope and fail if resident bytes aren't flat or ms isn't sub-linear.
  Done when: adding 10,000 synthetic skills changes the resident session digest by 0 bytes.

- **Census resident bytes in every harness's instruction file** — FEATURE — value 3 — effort S — risk low — category: multi-harness
  Why: the standing rule says Sampo isn't Claude-only, but all lean work measures Claude hooks. Codex, Gemini and opencode get Sampo through written files, with no hook budget at all. The census would count bytes in AGENTS.md, GEMINI.md and the like, and fail above a cap.
  Done when: `sampo doctor` prints resident bytes per harness and the ship gate fails if one grows past its bar.

- **Budget the live page's idle payload and poll cost** — PERFORMANCE — value 3 — effort S — risk low — category: web UI
  Why: sampo-live.service serves a page that already needed a restart, and the live page is a surface no lean measure covers. Count bytes per idle minute and requests per minute with a headless fetch.
  Done when: a test fails if an idle page transfers more than the recorded budget over 60 seconds.

- **Track yield per input token for child sessions** — CLEAN — value 4 — effort M — risk low — category: spend
  Why: this brainstorm pack is tens of thousands of tokens of repeated "Ideas so far", and Kalevala session steps now run headless at a spend cap. Log pack tokens against filed or accepted items per lens and step, then cap the pack at the knee of the curve.
  Done when: `sampo scorecard` shows tokens-per-filed-item per child kind and flags one that worsens for two ticks.

- **Add a Ward-only floor tier with its own receipt** — FEATURE — value 4 — effort M — risk med — category: Lite mode
  Why: T-0794 wants a Lite mode. Define three named tiers (full, lite, ward-only), each with a receipt. The Ward-only floor is the minimum footprint that still passes the whole refusal corpus.
  Done when: `sampo lean tier ward-only` loads only the guard and passes the refusal corpus with resident bytes under 1 KB.

- **Add a ratchet waiver with an expiry** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: a ratchet that only moves down pushes people to game it or delete guard assertions. A waiver is an `fm decide` record naming a source, a reason and an expiry. It lets a justified growth ship and fails again at expiry.
  Done when: a waived +200 B passes the gate, and the same gate fails the day after the expiry.

- **Publish lean badges and a generated "what Sampo costs" page** — FEATURE — value 3 — effort S — risk low — category: docs
  Why: the README already carries a tests badge, and the user asked for readme-visuals. Render p95 ms, resident tokens and guard-corpus count from the receipt as SVG badges plus a site page. Publish aggregates only, with no paths or project names.
  Done when: CI regenerates the badges from the receipt and a test fails if one disagrees with it.

- **Wild: Run an obese-agent red lane** — SECURITY — value 4 — effort M — risk med — category: red team
  Why: assumption: the gates catch honest growth but not a diff built to sneak resident bytes or latency past them. A nightly lane tries it, and each success becomes a new gate.
  Done when: the lane's first successful sneak is filed as a task and a fixture that fails on it.

- **Wild: Make hooks proof-carrying** — FEATURE — value 3 — effort L — risk med — category: hooks
  Why: assumption: a budget declared in each hook's header (max ops, max injected bytes, fail-closed or open) can be checked against its fixtures at load and enforced by a watchdog at runtime. A hook whose behaviour exceeds its declaration refuses to load.
  Done when: a hook that injects past its header budget is rejected at load with the declared and observed numbers.

- **Wild: Cite-or-cut for injected context** — FEATURE — value 3 — effort M — risk med — category: context
  Why: assumption: a cold model asked to cite which injected lines justified each action gives usage labels without hand-written rules. Lines never cited over 20 sessions become cut candidates, and each cut is checked against the guard corpus.
  Done when: one resident source is cut because its citation rate is 0 over 20 sessions, with the receipt unchanged on guard.

- **Wild: Run a lean time machine** — PERFORMANCE — value 2 — effort M — risk low — category: history
  Why: assumption: a curve of receipts across every tagged release, built in worktrees, shows which release families bloated. That beats guessing, and cheap runs can replace the commit-by-commit blame in earlier ideas.
  Done when: `sampo lean history` prints one receipt line per release tag from the first tag to HEAD.

Next question: which of Sampo's gates already read a lean number, and which would pass unchanged if a hook slept 200 ms or injected 5 KB?
Next question: what does a user see when the lean receipt goes red during an unattended update or night run, and who is allowed to waive it?
