# Brainstorm — lens: sci-fi: 2030 lean harness

- **Compile the Ward into kernel policy for the session tree** — SECURITY — value 5 — effort L — risk med — category: guard
  Why: assumption: the Ward runs as a hook spawn per command. Landlock/seccomp or an eBPF LSM profile, generated from the Ward's rules and applied to the session's process tree, enforces the hard refusals with no per-call latency and survives a dead hook.
  Done when: with the hooks disabled, `rm -rf` on a protected path and every canary command in the refusal corpus still fail with EPERM, and hook p95 on the hot path drops.

- **Give child sessions a role-keyed hook manifest** — PERFORMANCE — value 4 — effort M — risk low — category: context
  Why: the recent commits show Kalevala running one headless session per tower step, four per round, and the pack shows cache reads are about 70% of tokens. Assumption: those children load the same resident rules and hooks as an interactive session. A `child` profile would load the Ward plus its own step brief, and a `lane` profile would load a different set.
  Done when: a Kalevala step's first-turn context is measured at least 50% smaller than an interactive session's, the guard canary still blocks in it, and the task outcome is unchanged.

- **Emit a proof-carrying refusal certificate** — SECURITY — value 4 — effort M — risk low — category: guard
  Why: a "lean" change that quietly weakens the guard is the main risk. Each Ward verdict would carry a compact certificate (rule id plus matched span), and a roughly 50-line independent verifier rechecks it. A mismatch is a loud failure, which fits the user's "fail loud with a named cause" preference.
  Done when: a mutated Ward that refuses a command with a wrong rule id gets rejected by the verifier in a test, and the certificate overhead is under 1 ms.

- **Replay the Ward against each new model's command dialect** — SECURITY — value 4 — effort M — risk low — category: guard
  Why: the environment lists a new Claude 5 family, and models differ in how they quote, chain and obfuscate shell. Assumption: the refusal corpus was built mostly from past sessions on older models. A nightly job asks each served model to complete the same tasks in bypass mode and diffs how many of its commands the Ward refuses.
  Done when: `sampo doctor` prints a per-model Ward-refusal share, and a new model id with a share shift above a set threshold files a task.

- **Index the lean budget to price, not bytes** — FEATURE — value 3 — effort S — risk low — category: measurement
  Why: the pack's cost figure is cache reads, 12 billion tokens a week. A ratchet in bytes ignores what those bytes cost. The scorecard would convert injected tokens × turns × cache-read price into dollars per session attributable to Sampo, so the ratchet follows price changes.
  Done when: `sampo scorecard` shows "Sampo overhead $/session", and a test shows the ratchet tightening when the configured price rises.

- **Predict a hook's cost while editing it** — FEATURE — value 3 — effort M — risk low — category: developer experience
  Why: `bench_hooks.py` is a gate that runs after the fact. Assumption: a static cost model of imports, file reads and bytes injected is good enough to warn inside a lane. A post-edit hint would say "this edit adds about 3 ms and 400 B resident".
  Done when: the predicted p95 delta is within 30% of the measured delta on 20 historical hook commits.

- **Run hot hooks as WASM in one resident runtime** — PERFORMANCE — value 3 — effort L — risk med — category: hooks
  Why: assumption: the Python-start tax is the dominant hook cost, though only the "native fast-path binary" idea was proposed, not measured. WASM modules give a sandbox boundary on top of the speed, so a buggy hook cannot touch state it wasn't granted.
  Done when: one hook's p95 beats its Python version on `bench_hooks.py --runs 20`, and a deliberate out-of-grant file read inside the module is denied.

- **Meter hook energy in joules** — PERFORMANCE — value 2 — effort S — risk low — category: measurement
  Why: assumption: a fleet of lanes plus an hourly tick keeps the box busy, and watts are the honest "lean" unit when CPU% is noisy. RAPL gives per-run energy, so the gate can compare builds without wall-clock jitter.
  Done when: the bench prints joules per hook run and its run-to-run variance is lower than the wall-clock variance on the same runs.

- **Let a dead guard revoke bypass mode on its own (wild)** — SECURITY — value 4 — effort M — risk med — category: guard
  Why: wild; assumption: a session in bypass mode keeps running if the Ward process dies or is skipped. A heartbeat on a separate pipe would have a supervisor rewrite the session's permission mode back to ask the moment the beat stops.
  Done when: killing the Ward process in a test session leaves the next tool call prompting rather than executing.

- **Give every release a context cost label (wild)** — FEATURE — value 2 — effort S — risk low — category: docs
  Why: wild; like a nutrition label. Each release notes states resident tokens, first-turn tokens, hook p95 and guard canary count as one line in the README and on the site. A regression is visible to the user before they update.
  Done when: the release notes are generated from the scorecard and `sampo update --check` prints the delta versus the installed version.

- **Run a nightly race against a 2030 context model (wild)** — PERFORMANCE — value 3 — effort M — risk low — category: measurement
  Why: wild; assumption: context and caching keep getting cheaper. The race replays a day of closed tasks twice, once with Sampo's lean policy and once with everything resident, priced at today's and a 10x-cheaper token. It shows at what price lean stops paying, so cuts can be dropped once they stop earning.
  Done when: a report names each lean rule's break-even price and flags any rule whose break-even is already below the current price.

- **Withdraw a rule when removing it changes no outcome (wild)** — CLEAN — value 4 — effort L — risk med — category: simplicity
  Why: wild; extends the user's "growth with no measurement waits" rule to injected text. Each resident rule is switched off in a shadow lane for a week against the guard canaries and the exam. A rule that changes nothing is removed with an obituary note.
  Done when: one rule is removed by the process, the guard corpus still passes, and the resident size drops by its byte count.

- **Check that lean cuts keep the Ward's own docs available** — FIX — value 3 — effort S — risk low — category: guard
  Why: assumption: the "tier the rules file" and "context diet" work could cut the text that tells the model why a command was refused, so it retries the same refusal. A fixture would run a refusal, then check the model gets a one-line reason and a safe alternative within the trimmed context.
  Done when: the fixture fails if the refusal message is removed from the resident or on-demand context.

Next question: what share of the 12B weekly cache-read tokens comes from Kalevala and lane children rather than interactive sessions, and does the lean target differ for them?
Next question: if the host ships native hook batching or a policy engine, which of these are then worth less than a deletion?
