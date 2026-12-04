# Brainstorm — lens: bold bets

**Earlier questions:** this lens can't answer any of them without ledger data. All of them are measurement questions.

- **Make every review finding ship as a failing test** — FEATURE — value 5 — effort M — risk med — category: review
  Why: the changes-round p90 is 9 and the fix-round p90 is 14. Prose findings get re-argued every round. A finding with a red test is something a 27B or Haiku fixer can close on its own, and prose-only findings become advisory. This plugs into the review stage.
  Done when: over 30 days, review findings carry a red test at ≥70%, and fix rounds per landed task drop against the 7-day baseline.

- **Use the frontier model as the architect and the local model as the hands** — FEATURE — value 5 — effort M — risk med — category: routing
  Why: the 27B alone passes 4/88. The failure is planning, not typing. One capped frontier call (≤1.5k output tokens) writes the plan: files, symbols, edit steps and the test to write. The LAN box then executes it as micro-calls. Cost stays near Haiku-only. This plugs into brief → build.
  Done when: the shadow-lane pass rate with a plan exceeds the pass rate without one by ≥3×, at ≤1.2× the tokens of a Haiku lane.

- **Teach the 27B a compact edit language instead of free-form tool JSON** — FEATURE — value 4 — effort M — risk med — category: local model
  Why: the act-turn parse rate is 89.1% against a 95% gate. Edit operations like `REPLACE sym foo.bar WITH …` and `INSERT AFTER line-anchor` are short, and they can be validated by a parser before any file is touched. The training data can be mined from fix-round diffs, which the ledger already holds.
  Done when: parse rate ≥97% on the shadow-lane replay set.

- **Decode code with type and symbol awareness from the LSP** — FEATURE — value 4 — effort L — risk high — category: local model
  Why: grammars constrain tool calls today, not identifiers. Masking tokens to symbols that actually exist, using the LSP index (T-0788), would cut hallucinated APIs, a common small-model failure (assumption). It runs only on the LAN box, so it adds nothing to the critical path.
  Done when: the replay corpus shows the share of local patches failing on undefined-name or import errors fall by half.

- **Feed runtime traces, not more code, into a fix round** — FEATURE — value 4 — effort M — risk low — category: fix
  Why: small models suffer from long context, which grows from 3k to 40k tokens over a lane. Variable values at the failing assertion and the call path (via pytest `--showlocals`, a rr/pdb dump, or a language adapter) are dense, cheap evidence. This plugs into fix.
  Done when: replayed fix rounds that get a trace close in fewer turns than the same rounds without one.

- **Run differential behaviour checks against trunk on generated inputs** — FEATURE — value 4 — effort M — risk med — category: verify
  Why: red-then-green proves only the new test. It misses regressions that no existing test covers. A property or fuzz harness runs the old and new code on the same inputs and flags any output difference the brief didn't ask for. The LAN box writes the harness during the review wait, so it is off the critical path.
  Done when: in a planted-regression study, it catches regressions that the existing suite misses.

- **Serve a bouquet of hot-swapped LoRAs on one base** — PERFORMANCE — value 4 — effort M — risk med — category: local model
  Why: the localizer, patcher, critic and verifier ideas each assume their own fine-tune. Multi-LoRA serving on one 27B base keeps one warm prefix cache and swaps the role adapter in milliseconds (assumption: the serving stack on the LAN box supports it). This avoids a cold call of 168–235 s per role.
  Done when: switching role costs <1 s, measured over 100 calls.

- **Have the 27B watch live builder turns and interrupt only on high confidence** — FEATURE — value 3 — effort M — risk med — category: agents
  Why: drift caught mid-lane costs a nudge. Drift caught at review costs a full fix round. The watcher runs asynchronously and never blocks a turn; it posts a steer only above a calibrated threshold.
  Done when: in shadow mode, its would-have-interrupted flags predict "changes asked" with precision ≥0.6.

- **Grow a library of verified codemods from landed diffs** — FEATURE — value 4 — effort L — risk med — category: memory
  Why: this goes past shape-hashing. Recurring change shapes are compiled into ast-grep/semgrep rewrites, each validated on its past sites. The 27B then picks and parameterizes a codemod, which is a much easier task than writing the change.
  Done when: ≥10% of sweep sites land through a codemod with zero fix rounds.

- **Price risk with calibrated confidence bids** — FEATURE — value 3 — effort M — risk med — category: routing
  Why: every arm (Haiku, 27B, shadow lane) states P(accepted first time) and is scored by a Brier score against the ledger. Routing and escalation follow those scores, so a miscalibrated arm loses traffic automatically.
  Done when: a routing table driven by Brier scores lowers cost per landed task in replay.

- **Practise on other people's post-cutoff commits** — FEATURE — value 4 — effort L — risk med — category: training — wild
  Why: the ledger is small and contaminated by Sampo's own style. Public repos in the same stack card supply commit messages as briefs and the commits' own tests as verifiers, from after the 27B's training cutoff. That gives an endless, clean curriculum for LoRAs and the exam. Redaction and licence filtering are needed.
  Done when: a LoRA trained on 2k mined tasks lifts the held-out exam score above 4/88.

- **Federate the house critic across consenting Sampo installs** — FEATURE — value 4 — effort L — risk high — category: privacy — wild
  Why: each install trains a LoRA delta on its own ledger. Only the weight deltas are shared, with differential-privacy noise, and only under an explicit opt-in. Sampo gets smarter with every user while no code leaves anyone's machine.
  Done when: a two-install pilot shows a merged critic beating either local one on both held-out sets.

- **Let the 27B rewrite Sampo's own prompts by tournament** — FEATURE — value 3 — effort M — risk med — category: self-improve — wild
  Why: "small-model mode" was hand-written and gained nothing. Evolutionary prompt search (DSPy- or GEPA-style) over calling cards runs on the LAN box nightly and is judged by the local exam arms only, so no Claude benchmarks are needed.
  Done when: an evolved card beats the hand-written one on the held-out scenarios twice in a row.

- **Publish a "first-pass weather report" per repo** — FEATURE — value 3 — effort S — risk low — category: delight — wild
  Why: the user keeps asking about throughput and why nothing ships. Each morning a web UI card would show the predicted first-pass rate per queued task, where the night shift pre-built work, and which verifier saved a round.
  Done when: the page renders from the ledger, and its predictions are scored the next day.

Next question: Of past changes-round findings, what share could have been expressed as an executable test, and which lenses resist it?
Next question: Does the LAN box's serving stack support multi-LoRA with a shared prefix cache, and what is its tokens/s at a 4k context versus 40k?
