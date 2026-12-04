# Brainstorm — lens: grid

Grid used here: **actors** (user, lead agent, builder or reviewer agents, the local 27B, the unattended night run) × **surfaces** (web UI, the plugin, headless `sampo run`/`sampo code` on non-Claude harnesses, the LAN box) × **failure modes** (missing, wrong, slow, unsafe, unclear). Each idea names its cell.

- **Cluster brainstorm ideas into mechanism families before the checklist page** — CLEAN — value 4 — effort S — risk low — category: user × unclear × web UI
  Why: in this pack's own idea list, grammar-constrained tool calls appear about 5 times and the ledger verifier about 6. Pillar 3 shows every idea on a checklist, so the user would mark near-duplicates over and over. Cluster ideas on the LAN box using embeddings plus the generate→verify→select stage. Show one card per family with its variants folded inside.
  Done when: the checklist for this mission shows ≤ 60 family cards, and each one expands to its original ideas, with none lost.

- **Compile steers into hard constraints over every learned policy** — FEATURE — value 5 — effort M — risk med — category: user × wrong × all surfaces
  Why: the ideas so far add bandits, learned routing, verifier cascades and auto-retire. Nothing stops a learned policy from breaking a steer, for example routing to a tier or dropping a review the user required. There are 90+ steers, and `fm decide --check` already stores checks. Every policy output passes through the steer checks, and a conflict blocks it and gets logged.
  Done when: a synthetic bandit arm that violates a recorded steer is refused, and the refusal cites that steer's ID.

- **Requalify everything when the LAN model changes** — FIX — value 4 — effort S — risk low — category: local 27B × wrong × LAN box
  Why: fingerprints are pinned, but no flow reacts when they change. A move from qwen 3.8 to a newer model would silently invalidate the parse rate (89.1% vs the 95% gate), the LoRAs and the verifier calibration. On a hash change, local verdicts stop counting until three things rerun: the parse gate, a 20-scenario exam slice and a calibration replay. LoRAs built on the old base are marked incompatible.
  Done when: swapping the model tag makes `sampo verify` report "requalifying" and ignore local verdicts until the gate passes.

- **Invalidate night-shift candidates when the brief, steers or trunk base move** — FIX — value 4 — effort S — risk low — category: unattended × wrong
  Why: several ideas grow candidates overnight or during the 65 h review wait. By morning the brief may have been edited or trunk may have moved 20 commits. Key each candidate by (brief hash, steer-set hash, base commit). On a mismatch, either rebase and re-verify it or drop it, and never select a stale one.
  Done when: editing a brief after a night run marks its candidates stale in `sampo select`.

- **Report intelligence reach per harness** — FEATURE — value 4 — effort M — risk low — category: builder × missing × headless/Codex/Gemini/opencode
  Why: there is a standing rule that Sampo is not Claude-only, and tasks T-0335/0336/0337 are blocked on other harnesses. Most mechanisms assume Claude Code hooks. Add a matrix of mechanism × harness showing reachable, degraded or absent, generated from the real session paths. This fits the steer that every capability must be called by a real session path.
  Done when: `fm doctor` prints the matrix, and a mechanism with no non-Claude path is flagged.

- **Stop A/B tests early with always-valid statistics** — PERFORMANCE — value 4 — effort S — risk low — category: user × slow
  Why: survival-window labels plus champion/challenger testing mean weeks before the ROI board decides anything. Sequential tests (mSPRT, or confidence sequences) let a mechanism be retired or promoted as soon as the evidence is decisive, without inflating false positives.
  Done when: the ROI board shows each mechanism's anytime-valid interval, and a replayed mechanism that clearly loses is retired in fewer lanes than a fixed-horizon test needs.

- **Show sample size and intervals on every intelligence number in the web UI** — FIX — value 3 — effort S — risk low — category: user × wrong × web UI
  Why: scoreboards and weather reports will show small-n rates, such as 4/88 or 9/129 vs 8/129. That last pair was a non-result that could be read as a gain. Grey out anything under n=30 and show the interval.
  Done when: no rate renders without its n, and the 9/129 vs 8/129 pair displays as "no detectable difference".

- **Route at intake by slack: local only if it finishes before anyone would look** — FEATURE — value 4 — effort M — risk med — category: lead × slow × LAN box
  Why: local models are off the critical path because they are slow, yet review waits run for days. Predict the task's queue slack from the ledger and the local model's completion time from its cold start plus context growth. Send a task to the 27B pipeline only when local completion < slack, with Haiku as the fallback at the deadline.
  Done when: over a week, no local-routed task delays its own review start, which the ledger records per phase.

- **Attribute failures to drift by replaying at the original base** — FEATURE — value 3 — effort M — risk low — category: unattended × unclear
  Why: lessons and verifier labels assume a failure is the model's fault. Some failures come from trunk moving under the lane: 95 train reds, and lanes open for days. Overnight, rerun a failed lane's final diff on its original base. If it passes there, label the failure "drift", not "model".
  Done when: each red-lane ledger record carries a drift / model / harness label.

- **Show which model tier made each decision, inline** — FEATURE — value 3 — effort S — risk low — category: user × unclear × web UI
  Why: with Haiku, Sonnet, Opus, the 27B and LoRAs all voting, the user can't tell which verdict came from local and which from frontier. A small badge on every verdict and finding (family/size per the public naming rule) lets the user build trust or spot a bad tier.
  Done when: every finding in the lane view shows its producer badge.

- **Wild: a confused-user persona that walks the web UI every night** — FEATURE — value 3 — effort M — risk low — category: unattended × unclear × web UI
  Why (wild): pillar 4 wants every empty, loading and error state right. A vision-capable local model plays a first-time user with a goal, like "why did T-8884 stall?". It logs every point where it gets lost, and each one becomes a task.
  Done when: the nightly run files ≥ 1 grounded UI-clarity task with a screenshot, or reports "dry".

- **Wild: steer fuzzing** — SECURITY — value 3 — effort M — risk low — category: user × unsafe
  Why (wild): this extends the steer constraints above. Overnight, the 27B writes adversarial scenarios against each steer, such as a push without the gate or pace dropping work. It checks whether any learned policy or prompt rewrite would break the steer, and each break found becomes a regression test.
  Done when: each steer has ≥ 1 fuzz case in `fm genesis sweep`.

- **Wild: let Sampo grade its own brainstorms against what the user actually asked next** — FEATURE — value 4 — effort S — risk low — category: user × missing
  Why (wild): the pack lists asks that no idea predicted (T-8882..T-8885). Score each lens's ideas by how many later user asks they foresaw, then weight the lenses in the next round by that score.
  Done when: the brainstorm summary prints a per-lens "predicted later asks" rate.

**Empty cells and why:**
- Phone, car and voice: the request names only the web UI.
- Hook paths × slow: already covered by the bench guard and critical-path lint.
- Builder × unsafe: covered by the sandbox, canary and no-network ideas.
- The earlier data questions (salvage counts, review-start wait, repeat reads): a grid lens can't answer them without the ledger itself.

Next question: When the user overrides a learned decision in the web UI, does that override reach the policy that made it, or only the lane?
Next question: Which mechanisms survive on a repo with no tests at all, where every execution verifier is blind?
