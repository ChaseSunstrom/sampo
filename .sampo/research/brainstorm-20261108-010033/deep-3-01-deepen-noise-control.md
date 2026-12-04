# Brainstorm — lens: deepen: noise control

- **Unify the noise ideas into one Finding Ledger** — FEATURE — value 5 — effort M — risk low — category: noise control
  Why: the eight listed ideas (governor, precision ledger, dismissal fingerprints, baseline, budget) all need the same record: one row per finding with fingerprint, finder, class, repo, surfaced/acted/dismissed/proved/fixed, timestamps. Building them separately yields eight stores. assumption: scout findings already carry a stable id or can be hashed from finder + path + normalized message.
  Done when: `sampo scout --ledger` prints per-finder and per-class surfaced/acted/dismissed counts from one file, and a dismissal made via any verb shows up there.

- **Rank by proof, not by guess: failing-test-first gates surfacing** — FEATURE — value 5 — effort M — risk med — category: noise control
  Why: the initiative says "prove each (repro or failing test)". The strongest noise filter is that unproven findings never interrupt; they sit in a quiet "unproven" shelf. The `task prove` bug in lanes (0 test files, passes on start tree) means a false proof is also noise. Fix it first.
  Done when: a planted false-positive finding with no repro is not surfaced in `sampo scout` default output, and one with a red-then-green test is.

- **Fingerprint dismissals so they survive refactors** — FEATURE — value 4 — effort M — risk low — category: dismissal memory
  Why: a naive path:line fingerprint resurfaces the same finding after any edit. Use tree-sitter-normalized snippet hashes plus rule id, with a fuzzy match fallback and an "ask once more after N months" expiry. assumption: tree-sitter is available per the standing #1 rule.
  Done when: dismissing a finding, then reformatting and moving its function, leaves it dismissed; a real change to its logic resurfaces it.

- **Auto-retune thresholds with a hold-out, not on feedback alone** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: precision ledgers tuned only on the user's clicks drift into confirmation bias (the user dismisses what is boring, not what is wrong). Re-score a sampled slice against planted-defect repos (the exam) so muting a detector requires both low acceptance and low exam precision. Matches the steer "signals Foreman didn't author".
  Done when: a detector with low user acceptance but high exam recall is demoted to "digest", not muted, and the report says why.

- **Surface by cost-of-interruption tiers, not a single cap** — FEATURE — value 4 — effort S — risk low — category: alarm budget
  Why: the open question "what is the cost of a false alarm to this user" has no answer in the pack. Tiers: interrupt (proven, high value, security), next-session digest, weekly rollup, never. The budget is per tier and shrinks after each ignored interrupt, and grows after each acted one.
  Done when: after 3 consecutive ignored interrupts the interrupt tier's weekly budget halves, visible in `sampo scorecard`.

- **Group findings into root causes before counting them** — FEATURE — value 4 — effort M — risk med — category: dedupe
  Why: 30 lint hits from one missing helper is one finding, and counting each inflates both the noise and the acceptance denominator. Cluster by shared file, call chain (`fm graph blast`) and fix diff, and surface one parent with children folded.
  Done when: a planted repo with one root cause producing 12 hits yields one surfaced item listing 12 children.

- **Add a "why am I seeing this" and one-key mute on every finding** — FEATURE — value 3 — effort S — risk low — category: transparency
  Why: noise control only works if muting is cheaper than ignoring. Each finding prints finder, precision to date, and the exact `sampo scout mute <fp|class|finder>` command.
  Done when: each surfaced item includes finder precision and a copyable mute line, and running it removes the item on the next scan.

- **Measure false-alarm cost with a weekly "was this worth it" probe** — FEATURE — value 3 — effort S — risk low — category: feedback
  Why: answers the left-open question empirically. Once a week, with the digest, ask one question about the lowest-confidence surfaced item; treat silence as weak negative, never as acceptance.
  Done when: the ledger stores explicit vs implicit signals separately, and the scorecard reports false-alarm rate from explicit ones only.

- **Run a noise exam: seeded junk repos scored for silence** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the exam covers planted defects and false alarms, but silence on a clean repo is its own bar. Generate clean repos (healthy, well-tested, idiosyncratic style) and require zero surfaced items above digest tier; also a repo that is mostly noise-bait (generated code, vendored dirs, fixtures).
  Done when: `sampo exam scout --clean` fails if any clean repo yields an interrupt-tier finding.

- **Wild: Noise twin, a simulated user that pre-dismisses** — FEATURE — value 3 — effort L — risk med — category: simulation — wild
  Why: assumption: closed tasks, drops and dismissals form a labelled history. A small local model (or retrieval over past dismissals) predicts "would this user drop it" before surfacing, trained only on this user's drops (the "dropped" list shows the pattern, e.g. refuted premises). Taste misses stay out of scope.
  Done when: on held-out past findings, the twin's predicted-dismiss precision beats the per-finder precision ledger alone.

- **Wild: Finding insurance, auto-revert quarantine for unprompted fixes** — SECURITY — value 3 — effort M — risk low — category: runaway control — wild
  Why: the inversion lens: initiative's worst failure is a confident wrong fix on a lane. A fix made without a request lands only with a proof, and if the same finding resurfaces or the user reverts it, the finder's autonomy drops one rung (propose → draft lane → land).
  Done when: reverting an unprompted fix lowers that finder's autonomy level and the ledger records the revert.

- **Wild: Quiet-hours learning, silence as a first-class signal** — FEATURE — value 2 — effort M — risk low — category: attention — wild
  Why: the user works in bursts (night runs, Kalevala). Learn when findings were read versus buried, and hold non-urgent ones for the next session start or first idle tick instead of mid-task.
  Done when: a non-urgent finding created during an active session appears at the next session start, not in the middle of the run.

- **Share noise knowledge across repos by fingerprint class, not content** — PRIVACY/FEATURE — value 3 — effort M — risk med — category: cross-repo priors
  Why: a brand-new repo has no history, so the first scan is all noise. Seed per-language, per-finder priors from the user's other repos (local only, never sent). The baseline-first-scan idea then starts calibrated.
  Done when: the first scan of a fresh repo in a language already seen mutes classes whose precision was under the floor elsewhere, and the report names the source.

Next question: What does a run of the finders on a clean, well-kept repo (the Sampo repo itself) produce today, and how many of those would the user actually act on?
Next question: Which findings has the user dismissed or dropped so far that came from Foreman itself (not planted), and do they cluster by finder or by repo?
