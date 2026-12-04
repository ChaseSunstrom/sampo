# Brainstorm — lens: deepen: verification

- **Trigger Proof Court (virtual clock + real ledger + sandbox in one verdict)** — FEATURE — value 5 — effort L — risk med — category: trigger verification
  Why: the category lists fake-clock, ledger backtest, and bare-systemd rehearsal separately; each proves a different slice (when it fires, whether it should have, whether the unit can run). Combined, one `fm prove trigger <spec>` yields one verdict before the install is queued.
  Done when: a planted trigger with a wrong OnCalendar, a bad env assumption, and a noisy ledger match yields three distinct named failures, and the correct trigger yields a single pass bundle attached to the install queue entry.

- **Proof-Obligation Lattice that Sets Autonomy Tier** — FEATURE — value 5 — effort L — risk med — category: unattended close
  Why: pack ties task types, claim-to-evidence maps and the "unproven" label. Make the lattice drive permission: a task whose obligations (UI, data, perf, docs, intent) are all provable may close unattended; any unprovable obligation caps it at "queued for one yes".
  Done when: three scenarios (all-provable, one-unprovable-docs, intent-only) land in auto-close, close-with-label, and queue respectively, in `exam.jsonl`.

- **Held-out Trigger Scenario Generator with Answer Keys** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the spec's exam needs trigger scenarios (schedule, file/event, CI/issue, install) with hidden keys; a third held out. Generate them from templates in 6 languages, with seeded false-alarm bait (a file touched that should not trigger).
  Done when: a seeded generator emits N scenarios, every one with a key, a deterministic split, and the held-out set is never readable by Mission code (checked by a path-access test).

- **Mutation-Test the Verifier Itself (Verifier Mutants)** — FEATURE — value 4 — effort M — risk low — category: meta-verification
  Why: `fm prove` has vacuous detection, but nothing shows the trigger checks would catch a broken router. Inject mutants (off-by-one in debounce, wrong route, dropped event) and require each to fail some proof.
  Done when: a mutant report shows ≥90% killed, and each survivor becomes a task.

- **Two-Method Claim Closure for Overnight Work** — FEATURE — value 4 — effort M — risk low — category: unattended close
  Why: combines "verify by two unrelated methods" and "second-reader audit". A night close needs a test-based proof and an independent observation (screenshot, diff, ledger count) or is marked single-sourced.
  Done when: closing a night task with only one evidence kind records `single-sourced` in the close, shown in the unproven rollup.

- **Differential Replay as Perf/Data Proof Kind** — FEATURE — value 4 — effort M — risk med — category: proof kinds
  Why: the gap map lists data/infra/perf proof kinds as missing. Replay the same recorded inputs on before/after, and diff outputs (data) and timings with a noise band (perf).
  Done when: a planted 30% slowdown and a planted row-dropping change each fail `fm prove --replay`, and a no-op passes.

- **First-Fire Receipt for Installs** — FEATURE — value 4 — effort S — risk low — category: install verification
  Why: "verify an install by its first real fire" plus the install queue. After the yes, a receipt records the first real firing (time, exit status, what it did); if it hasn't fired within 2x the expected interval, an alert is raised.
  Done when: an installed timer's first run writes a receipt, and a timer with a deliberately wrong path yields a "never fired" alert within the window.

- **Wild: Verdict Futures — bet on your own proofs** — FEATURE — value 3 — effort M — risk low — category: calibration — wild
  Why: assumption: trust in unattended work needs calibration. Before a verification, Foreman records a probability of pass; the Brier score by domain is surfaced, and domains where it is overconfident lose autonomy.
  Done when: `fm calibration` prints a per-domain Brier score from ≥20 recorded predictions, and a domain over a threshold drops a tier.

- **Wild: Chaos Month Compression (30 days of triggers in 10 minutes)** — FEATURE — value 4 — effort L — risk med — category: simulation — wild
  Why: the virtual clock can run the whole self-triggering system through a synthetic month: DST shifts, laptop sleeps, a reboot mid-job, issue storms, a flaky CI. It reports double-fires, missed fires and budget overruns.
  Done when: a seeded month run reports counts per failure class, and a planted double-fire bug is caught.

- **Wild: The Unprovable Museum** — FEATURE — value 3 — effort S — risk low — category: unproven rollup — wild
  Why: "close proof gaps by building the probe" and the unproven rollup. Every claim ever labelled unproven goes in a ranked list by frequency and cost-of-being-wrong; the top entry auto-spawns a task to build the probe that would retire it.
  Done when: the rollup lists unproven claims with counts, and the top one has a linked probe task.

- **Wild: Time-Travel Proof Bundles** — FEATURE — value 3 — effort M — risk med — category: reproducibility — wild
  Why: "hermetic and replayable years later". Bundles pin tool versions, a fixed clock and input hashes, and a `fm prove --reopen` re-runs a bundle from 2026 and says whether the conclusion still holds on today's code.
  Done when: a bundle recorded today replays offline bit-for-bit, and a deliberately drifted tool version is flagged.

- **False-Alarm Budget as a Verified Quantity** — FEATURE — value 4 — effort S — risk low — category: trust
  Why: the left-open question on false-alarm cost. Every unattended trigger tracks fires vs. acted-on vs. dismissed; the verifier fails a trigger whose dismiss rate exceeds a threshold, and auto-proposes tightening it.
  Done when: a trigger with 8 of 10 dismissed fires is flagged in the weekly scorecard with a proposed narrower match.

- **Domain-Tagged Unproven Rollup in Every Surface** — CLEAN — value 3 — effort S — risk low — category: unproven rollup
  Why: gap map item "labelled everywhere" (value 4); a single `unproven` record schema (domain, claim, reason, cost) is read by finish, night report, scorecard and the live page.
  Done when: one task closed with an unprovable claim shows the same label in all four surfaces from one record.

Next question: What is the smallest real trigger (e.g. one file-change order) whose first-fire receipt could be verified end to end this week, to calibrate every simulated proof against reality?
Next question: Which proof kinds can be gamed by the agent that writes the fix, and what independent check would catch each one?
