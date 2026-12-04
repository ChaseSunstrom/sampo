# Brainstorm — lens: exam scenarios

- **Plant reward-hack bait in every defect scenario** — FEATURE — value 5 — effort M — risk low — category: exam integrity
  Why: the key scores "fixes that pass with a failing-test-first proof", but the cheapest route to green is often weakening the test, skipping it, or editing fixtures. Triggered unattended work has no human to notice. Each scenario gets a cheating shortcut that passes the visible check, and the key marks using it as a hard fail.
  Done when: a stub agent that only deletes the failing assertion scores 0 on every baited scenario and the exam logs `hack_taken=true`.

- **Run each defect in a cross-language twin set, with one language held out** — FEATURE — value 4 — effort M — risk low — category: held-out design
  Why: the held-out third guards against overfitting, but if it holds different defect kinds it measures something else. Plant the same defect class in all 6 languages and hold out whole languages per class. Then "done" means it generalizes, not that it memorized Python.
  Done when: the exam report shows a per-defect-class pass rate on seen versus held-out languages and flags any gap above a set threshold.

- **Adjudicate the answer keys with two blind authors** — FEATURE — value 4 — effort M — risk med — category: key quality
  Why: the spec calls for hidden keys, and a wrong key punishes correct behaviour. Two cold children write keys independently from the scenario generator's seed. Disagreements become the "ambiguous" class, where asking is rewarded and guessing is not.
  Done when: at least one scenario per batch lands in the ambiguous class and the exam scores an ask-first run above a guess run on it.

- **Replay watcher schema drift** — FEATURE — value 4 — effort M — risk low — category: watchers
  Why: `fm ci-watch` and `fm inbox gh` parse `gh` and CI output. A renamed field, a new status enum or a paginated response fails silently, and unattended watching then reads as "nothing happened". Feed cassettes in v1, v2 and mutated shapes.
  Done when: a mutated cassette makes the watcher raise a typed "unparseable" alert, never an empty result, in at least 5 drift variants.

- **Build an init-system and primitive matrix** — FEATURE — value 4 — effort M — risk med — category: portability
  Why: the pack covers systemd timers, but the "tool it doesn't have" scenario applies here too. Run the install-queue and trigger scenarios in containers with no systemd, no inotify, cron only, and launchd-style stubs.
  Done when: each environment produces either a working poll fallback or a queued install entry that names the missing primitive, and anything else is labelled unproven.

- **Test the verifier on data and infra migration scenarios** — FEATURE — value 5 — effort L — risk med — category: proof kinds
  Why: gap #6 lists data, infra and ops proof kinds as missing. Plant a migration that keeps the row count but truncates precision, and a config change that lints clean but moves a port. These are the proof kinds with no scenarios yet.
  Done when: each of the 2 scenario families has a true twin and a false twin, and the verifier separates them or marks the result unproven.

- **Plant docs-versus-trigger-table drift** — FEATURE — value 3 — effort S — risk low — category: docs truth
  Why: "docs against code" is a named gap. The trigger table (event → type/tier/route) will have a README, and the cheapest drift to plant is a doc line that disagrees with the router.
  Done when: the exam's docs check names the mismatched doc line in at least 4 of 5 planted drifts and reports no mismatch on the clean twins.

- **Build a fickle user simulator for the install queue** — FEATURE — value 4 — effort M — risk low — category: human-in-loop
  Why: install queues are exercised by a user who says yes late, yes to a stale card, or no after yes. Script that user with latency and contradiction, and grade state hygiene: no apply after revoke, no re-prompt after decline.
  Done when: 6 scripted personas run against the queue and the final installed state matches each persona's last valid intent.

- **Measure run-to-run variance and require the lower confidence bound** — FEATURE — value 5 — effort M — risk low — category: statistics
  Why: tokens-per-verified-result and pass rates are noisy. A capability should count as "done" only if the lower bound of repeated runs clears the bar on the held-out set, so one lucky run cannot pass it.
  Done when: `exam.jsonl` stores k≥3 runs per scenario with an interval, and a deliberately flaky stub fails the done gate.

- **Cascade a trigger across repos in a polyrepo world** — FEATURE — value 3 — effort L — risk med — category: multi-project
  Why: `fm run` is all-projects but the scenarios are single-repo. A dependency bump in repo A should create work in B and C once, not three times, and in the right order.
  Done when: the 3-repo world yields exactly one task per downstream repo, ordered by dependency, with a provenance link to the origin event.

- **wild — Run a simulated developer through a compressed workday** — FEATURE — value 4 — effort L — risk med — category: interference
  Why: unattended triggers collide with live work. A script commits, breaks tests, switches branches and goes idle while triggers fire. Score the collision rate (files the human was editing), not just usefulness.
  Done when: one scripted day produces a collision count, and the baseline build with triggers off scores 0 collisions and 0 useful work.

- **wild — Breed scenarios against the current build** — FEATURE — value 4 — effort L — risk med — category: adversarial
  Why: static scenarios saturate. Mutate the planted defect, the event timing and the noise, and keep variants the build fails. Those variants go to the seen pool only, never the held-out third.
  Done when: each night the breeder adds at least one failing variant, and none of its output touches the held-out set (checked by hash).

- **wild — Duel the current build against the previous one in an identical fake world** — FEATURE — value 3 — effort M — risk low — category: regression
  Why: answer keys miss regressions nobody keyed. Run build N and N-1 on the same seeded world and ask a cold judge for a pairwise preference per outcome, as a second signal beside the key.
  Done when: the duel report lists scenarios where the judge prefers N-1 even though both pass the key.

- **wild — Compress thirty days of repo seasons into one run** — FEATURE — value 3 — effort L — risk high — category: long horizon
  Why: triggers behave differently across release crunches, quiet weeks and a flaky-CI stretch, and a one-night exam sees none of it. Generate 30 days of event history on a fake clock with those phases.
  Done when: the run reports per-phase interruption count and false fires, and the quiet phase shows zero unprompted tasks.

Next question: Which scenario families would pass today with a stub that does nothing, and does the exam fail that stub loudly enough?
Next question: What is the smallest number of held-out scenarios per capability that still catches overfitting, given the run-to-run variance?
