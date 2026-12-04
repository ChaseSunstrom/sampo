# Brainstorm — lens: approaches

- **Bracket the request with a minimal and a maximal reading** — FEATURE — value 4 — effort S — risk low — category: readings
  Why: assumption: the "ambiguous" exam kind is mostly graded on enumerating readings, but a list can be long and still miss the extremes. Pinning the narrowest and widest literal readings gives an envelope, and the plan must hold inside it.
  Done when: on the ambiguous scenarios, the Approach section names both bounds and a plan that satisfies only one is flagged.

- **Ban the winner and re-plan** — FEATURE — value 4 — effort M — risk low — category: approaches
  Why: assumption: the winner is often the first instinct, defended after the fact. Forbidding it forces a real second design, and the diff between the two plans is where hybrids come from. This is a cheaper route to crossbreeding than a lane race.
  Done when: for M/L tasks the ledger holds a "winner banned" plan, and a held-out scenario where the banned plan beats the first instinct is detected.

- **Write the close note before the work** — FEATURE — value 4 — effort S — risk low — category: working backwards
  Why: assumption: claims written first expose the ones that have no evidence. Each claim becomes a probe, and every claim needs a command that could have failed.
  Done when: a task cannot enter edit without a pre-written close note whose claims each map to a check, and `fm check` flags unmapped ones.

- **Make the assumption ledger the primary object, not the approach list** — FEATURE — value 4 — effort M — risk low — category: falsification
  Why: assumption: approaches differ only through the assumptions they rest on, so listing and testing assumptions once covers all of them. This shrinks cost on S/M tasks, since three approaches that share four assumptions need four probes, not twelve.
  Done when: each rejected approach is killed by a named assumption with a probe that really ran, and ledger size is reported next to tokens.

- **Fan the existing brainstorm lenses out over a single brief** — FEATURE — value 3 — effort M — risk med — category: reuse
  Why: reuse of the Sampo brainstorm machinery (inversion, blind spots, approaches) as an on-demand thinking engine for L tasks only. Trade-off: it costs one tool-less child per lens, so it needs a tier gate.
  Done when: `sampo task think T-n` runs at most 4 lenses, merges their output into the Approach section, and refuses for S tasks.

- **Deepen only after a second failure** — PERFORMANCE — value 4 — effort S — risk low — category: do less
  Why: the cheapest approach is shallow by default, with the full pass triggered by existing signals. Those are a red `task prove`, a second failed `fm check`, or a vacuous start-tree pass, as seen in T-3841 and T-3842. This keeps the S-task cost near zero.
  Done when: a scenario with a misleading first fix passes after a forced deep pass, and a clean S task logs no deep pass.

- **Set depth by reversibility and blast radius rather than the S/M/L label** — FEATURE — value 4 — effort S — risk low — category: tiering
  Why: tiers are set by estimated effort, but harm comes from blast radius (`fm graph blast`). A one-line change to a hook can be an S task and still deserve full depth.
  Done when: the tier ceiling for thinking is computed from blast output, and a one-line edit to a guard file is promoted to full depth in a test.

- **Walk a taxonomy of change classes as data** — FEATURE — value 3 — effort M — risk low — category: failure modes
  Why: assumption: failure modes recur by change class (hook, migration, CLI verb, prompt, rename). A small data file per class gives the checklist for free, without a model call, and can be grown from closed FIX tasks.
  Done when: touching a hook surfaces that class's top five failure modes in the Approach template, and each entry cites a closed task.

- **Think at review: let a cold reviewer enumerate the missed angles, then tune depth per area** — FEATURE — value 3 — effort M — risk med — category: audit
  Why: assumption: buying depth up front is wasteful where review already catches the hole. Missed angles found at close become a per-area depth prior. Trade-off: it finds holes late, so it complements front-loaded thinking rather than replacing it.
  Done when: each close records "angles missed" counts, and the next task in that area shows its raised or lowered depth.

- **Wild: misread the request on purpose to test the done-when** — FEATURE — value 4 — effort M — risk low — category: acceptance
  Why: a tool-less child writes three plausible wrong plans and the done-when is run against them. A done-when that a wrong plan satisfies is too weak, which is the same defect as passing on the start tree.
  Done when: a seeded weak done-when is rejected because a planted misreading passes it.

- **Wild: reproduce the interactions in a toy repo before touching the real tree** — FEATURE — value 3 — effort L — risk med — category: simulation
  Why: assumption: some approach conflicts only show up in combination. A small synthetic repo built from the brief runs candidate approaches in seconds, and the survivors go to the real lane.
  Done when: for a planted interaction bug, the toy run kills the bad approach before any edit to the real tree.

- **Wild: auction depth between sibling approaches by the cost of being wrong** — PERFORMANCE — value 3 — effort M — risk med — category: allocation
  Why: assumption: equal effort per approach is wasteful. Each candidate gets probe budget in proportion to its leading odds times its blast, so a tail risk is checked cheaply and the front-runner is attacked hardest.
  Done when: on the race scenarios, the same verified answer is reached with fewer tokens than equal-split probing.

Next question: What does the exam's "exists" kind do to the rest of the pack, given that these ideas all add steps and doing less is the winning answer in some scenarios?
Next question: Which of these depth decisions can be made with zero model calls, so the tier gate itself never needs a model?
