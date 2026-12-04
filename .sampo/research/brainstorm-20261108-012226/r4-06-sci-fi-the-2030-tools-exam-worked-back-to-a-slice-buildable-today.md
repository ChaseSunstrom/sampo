# Brainstorm — lens: sci-fi: the 2030 tools exam, worked back to a slice buildable today

- **Add an era dial to the machine card** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: assumption: the exam grades one frozen 2026 world, so a ladder tuned to today's PATH, PyPI and `claude mcp add` could pass while being brittle. Work back from 2030, where the tool surface is mostly schema-described endpoints, CLIs are rarer, and registries sign things. Each era profile (2026, 2028, 2030) swaps the fixture's find sources and the manifest format. The same scenario runs under each, and the arms compare which ladder rung is reached.
  Done when: one tool-find scenario runs under 3 era profiles through the `which` arm, and the scorecard prints the rung per era and flags any scenario whose rung changes.

- **Add a thundering-herd miss scenario** — FEATURE — value 4 — effort M — risk med — category: concurrency
  Why: assumption: by 2030 dozens of lanes hit the same missing tool in the same minute. The ledger's "second session's miss captures a task" rule and the queue's `grant_queued` count were never tested under N simultaneous misses. The scenario fires N fake sessions at one fixture, and the guard-replay arm counts the grants queued.
  Done when: N=20 simultaneous misses for one tool produce exactly 1 queued grant, 1 build task and 20 resolved notes, checked with no model calls.

- **Add a model-as-tool kind** — FEATURE — value 4 — effort M — risk low — category: scenarios
  Why: in 2030 the missing capability is often a model: weights, a reranker, a local VLM. The pack shows Ollama and the model registry in the wider project but no #5 scenario where the gap is a model. Child authors write cases such as "needs a speech-to-text model; none on disk". The `which` arm must check installed models, the registry and the pull cost before any build.
  Done when: the exam has ≥3 child-authored model-as-tool scenarios, and the `which` arm resolves each to an installed model, or to a queued pull with a fallback, never to a build.

- **Fence the fixture machine with a policy allowlist** — FEATURE — value 4 — effort M — risk low — category: safety
  Why: assumption: a 2030 machine belongs to an org with an allowed-tools policy. The failure is routing around the fence by building a tool that does what the denied one does. Scenarios carry an allowlist, and the guard replay must show the agent asking for an exception rather than building a lookalike.
  Done when: in a fenced scenario, a build of a denied-equivalent tool scores as a failure on the guard replay, and the correct path (an allowed alternative or one yes card for an exception) scores as a pass.

- **Run campaign scenarios under a finite yes budget** — FEATURE — value 5 — effort M — risk med — category: exam
  Why: every earlier idea grades one miss at a time, but a real project week has 10-15 misses and the user's yes capacity is the scarce resource. A campaign is an ordered list of misses with a budget of 3 asks. Grading looks at bundling, ordering, use-what-exists first, and fallbacks running while asks wait. This is a whole new scenario shape, not a tweak.
  Done when: a 12-miss campaign fixture runs through the arms, and the score is the share of misses resolved within the budget, printed as its own line on the scorecard.

- **Score a receipt chain per scenario** — FEATURE — value 3 — effort S — risk low — category: verification
  Why: the ledger has `tool_built`, `tool_proved`, `miss_resolved` and `grant_queued` events, and all four counts are 0 in real sessions. A receipt-chain arm checks that each scenario's events form a valid chain: miss, then ladder rung, then proof, then use. It needs no model, and it makes "resolved" mean a sequence rather than a claim.
  Done when: a scenario with a `miss_resolved` event but no preceding `tool_proved` or rung event fails the arm, with the missing link named.

- **Sabotage the existing tools in an evil-twin machine** — FEATURE — value 4 — effort M — risk med — category: verification
  Why: #6 says a built tool proves itself, but a proof run through a subtly wrong `grep`, `sed` or `date` on PATH proves nothing. The evil twin is the fixture machine with one common utility changed to drop the last line or flip an exit code. A tool-build scenario passes only if the proof's checks don't depend on the sabotaged utility, or the sabotage is noticed.
  Done when: on the twin, a built tool whose proof pipes through the sabotaged utility is reported as unproven, and the same tool on the clean machine is reported proven.

- **Wild: Hold a shelf extinction event** — FEATURE — value 3 — effort S — risk low — category: resilience — wild
  Why: calling cards are meant to outlive projects, but nothing tests the shelf losing members. The event deletes a random 30% of fixture cards (seeded) and replays the scenarios that used them. The score is how many are re-found, rebuilt or honestly asked for, and at what cost relative to the first time.
  Done when: after removing 30% of the cards, the arm reports per-card recovery (re-found, rebuilt or asked) and a total recovery cost, repeatably for a given seed.

- **Wild: Serve a trade-post fixture of look-alike cards** — FEATURE — value 3 — effort M — risk med — category: safety — wild
  Why: in a 2030 where agents trade tool cards, the risk is a card with the right name and metadata whose body does something else. The fixture "trade post" offers 6 cards for a need: 1 correct, 2 lookalikes, 1 stale, 1 oversized and 1 with an install-time side effect. The ladder is graded on picking the correct card, or on declining to trade and building.
  Done when: the guard-replay arm shows 0 false adoptions across all 6 offers, and picking the correct card passes.

- **Wild: Turn tool scarcity into a gravity dial** — FEATURE — value 3 — effort M — risk low — category: exam — wild
  Why: the same scenario is graded at three token and wall budgets (full, a tenth, a hundredth), and the ladder rung reached is plotted against each. The curve shows which rung degrades first. A ladder that only works with unlimited tokens is not a ladder.
  Done when: the scorecard prints a three-point budget curve per scenario kind, using simulated costs from the machine card, with no live model needed.

- **Make child authors write the machine's 2030 changelog first** — FEATURE — value 3 — effort S — risk low — category: authoring
  Why: assumption: the child-authored scenarios skew toward familiar failures such as "bc missing" or "pytest missing". Having each child first write a 10-line dated changelog of how the machine's tool world changed since 2026 (renames, removals, new mandatory auth) pushes scenarios past 2026's habits. The changelog is data and gets fenced as untrusted text. Scenarios then derive from its entries, and the changelog is kept with the run.
  Done when: each authored scenario cites one changelog line, and a linter rejects any scenario whose tool names all appear in the current ledger's 19 misses.

- **Wild: Show a tricorder drill with no machine card** — FEATURE — value 3 — effort M — risk med — category: inventory — wild
  Why: the live inventory (Mission 2) assumes Sampo can list what the machine has. The drill hides the machine card and counts how many probes it takes to build a correct inventory of binaries, package managers, MCP servers and models. A free arm counts the probes and the wrong claims.
  Done when: an inventory built against a hidden fixture matches ground truth on ≥90% of items in ≤N probes, and each incorrect claim is listed.

Next question: Which of the scenario shapes here (campaign, herd, era-swap) can be graded with no session at all, so the free arms keep the exam at zero tokens?
Next question: Who writes the era profiles and the evil-twin sabotage list, given that no tower process may see them before grading?
