# Brainstorm — lens: bold bets

- **Grant autonomy per model and per card from a certification exam** — FEATURE — value 5 — effort M — risk low — category: local models
  Why: the bench already runs cards-on against cards-off for local models, and a Session caps a model at 3 failed calls per card. Nothing records what each installed model is trusted to do. A model would take a short exam on install and earn a level per card: shadow, suggest, apply behind the checker, then unattended. Assumption: pass rates on a small exam predict real-use pass rates.
  Done when: `sampo card levels` prints a model × card grid, and a model at "suggest" level cannot apply a card until it passes enough checked calls.

- **Let Ward trust a card by its manifest, not its command string** — SECURITY — value 5 — effort M — risk med — category: guard
  Why: T-5379's guard hard-denies ordinary commands in unattended sessions. A card already declares what it reads, changes and creates, and runs jailed with no sockets. The manifest would add network, cost and time effects, and Ward would auto-allow a call whose declared effects fit the grant while still denying the equivalent raw shell.
  Done when: an unattended session's `sampo card call` that stays within its manifest is allowed, and the same edit made through raw bash is still denied.

- **Use card footprints to schedule lanes and prevent conflicts** — FEATURE — value 5 — effort M — risk med — category: lanes
  Why: the user asked to prevent merge conflicts instead of resolving them, and `card.json` already lists files read and changed. The scheduler would refuse to start two lanes whose declared footprints overlap, or serialize them. Registry-edit cards would write append-only entries.
  Done when: two lanes holding cards with overlapping footprints are serialized, and a replay of the last 200 conflicts shows the predicted overlap catches most of them.

- **Turn CI workflows into local cards** — FEATURE — value 4 — effort M — risk low — category: ecosystem
  Why: the project's gates (`fm doctor`, the e2e roundtrip, the hook bench) and the repeated red-trunk classes are CI-shaped. Parse `.github/workflows` and `Makefile` targets into cards whose checker is the job's own exit status. An agent runs the failing job locally before pushing. Assumption: most jobs can run unmodified in the jail with a scratch copy.
  Done when: `sampo card list` shows one card per runnable CI job, and a deliberately broken file fails its card locally with the same message CI gives.

- **Serve cards as a PR check bot** — FEATURE — value 4 — effort M — risk low — category: GitHub surface
  Why: the 36 authored audit cards and the shape checks have no surface outside a session. T-0352 already plans GitHub CI and release pipelines. A GitHub Action would run applicable audit cards on a PR diff and comment card-verified facts, which a human reviewer or a Claude review action could read.
  Done when: a test PR touching CSS or JSON gets a comment listing which cards ran, with pass/fail and the quoted offending line.

- **Add LSP code actions in both directions** — FEATURE — value 4 — effort L — risk med — category: editor
  Why: T-0788 defers LSP for references and renames, and editors are a surface where cards never appear. `sampo lsp` would offer cards as lightbulb actions to a human. It would also wrap a language server's rename, extract and organize-imports actions as cards for agents, with a checker running after apply. Assumption: servers for Python, Rust and TypeScript are already installed.
  Done when: in VS Code a lightbulb on a function offers a Sampo card, and `sampo card call lsp-rename old=… new=…` renames across files and passes its checker.

- **Import tldr and man examples as jailed wrapper cards** — FEATURE — value 3 — effort M — risk med — category: breadth
  Why: assumption. The stock is 37 built-in cards, mostly SVG drawers, and the user wants a "crap ton more". The tldr-pages corpus holds thousands of tested command examples. Each becomes a read-only or scratch-confined wrapper card with its example as a `tests.json` row. Only commands present on PATH are admitted.
  Done when: one import adds 200 or more cards with passing tests, none writing outside the jail, and the catalogue line stays under its byte cap.

- **Make the checker's author a different model family from the generator's** — SECURITY — value 4 — effort S — risk low — category: card quality
  Why: `cardauthor.py` sends a request to a local writer and then to Sonnet, and the same model can write both gen.py and check.py. That lets the checker repeat the generator's blind spots. The standing steers already prefer signals Foreman didn't author. Admission would refuse a card whose gen.py and check.py share an author, and record each author in `card.json`.
  Done when: a drafted card whose author fields match fails admission, and the existing 36 cards are listed with their author pairs.

- **Wild: Dispatch model cards to the strongest machine on the LAN** — FEATURE — value 3 — effort L — risk med — category: devices
  Why: the yardstick commits add a LAN-local arm and the question about a second laptop is still open. A small token-authenticated card server on one box would run model cards on its GPU, and the others would call it with the same typed inputs and checker-gated apply. Assumption: the user owns a stronger machine.
  Done when: `sampo card call` on a weak laptop runs a model card on the LAN host, applies the result only after the local checker passes, and works with the host unplugged by falling back to the local model.

- **Wild: Recommend which local model to pull next from card failures** — FEATURE — value 3 — effort M — risk low — category: local models
  Why: assumption. Ninety-two card requests and failed calls already carry a cause. Failures that cite capacity (context length, schema adherence, timeouts) rather than a bad card would be grouped, and Sampo would name the model size or family that would fix the most of them, with the expected gain from a short test. Nothing is downloaded without a yes.
  Done when: `sampo card gaps` prints a ranked model recommendation with the failure ids behind it.

- **Wild: Publish CardBench, an offline yardstick for model plus cards against a bigger model alone** — FEATURE — value 3 — effort L — risk med — category: evaluation
  Why: the bench, the Yardstick core (paired per-kind gap, LAN-local arm, low-n floor) and the earlier question about a one-number local-versus-Claude scenario all point here. A fixed set of card-gated chores with offline pass/fail, cost and latency would let anyone run it on their own model, and it would give Sampo's card claims a number nobody authored in-house. Assumption: scenarios come from a tool-less child, per the standing steer.
  Done when: `sampo card bench --pack public` reproduces the same pass/fail table on two machines, with no network.

- **Expose cards as a token-gated remote MCP endpoint for cloud and remote lanes** — FEATURE — value 3 — effort M — risk med — category: surfaces
  Why: T-0793 sends overnight and periodic work to cloud routines and remote lanes, and `sampo mcp` has no card tools even locally. Remote runs would call cards through a read-only-by-default endpoint, with apply calls returning a patch to land through the train instead of writing directly. Assumption: remote lanes can reach the user's endpoint.
  Done when: a remote session lists cards and calls a fact card, and an apply-kind call returns a patch file and changes nothing in the remote tree.

Next question: Which card kinds can safely be called with no human or model in the loop, and what does each prove about its own output?
Next question: What would make the user trust a card-applied change enough to stop reading its diff?
