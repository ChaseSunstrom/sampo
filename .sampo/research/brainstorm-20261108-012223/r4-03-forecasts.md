# Brainstorm — lens: forecasts

- **Forecast squat risk for every retired name** — SECURITY — value 4 — effort S — risk low — category: supply chain
  Why: the rename leaves `foreman`, `foreman-ui`, and the `foreman` marketplace id as live aliases, and shim plugins that depend on the new names. Any registry where Sampo doesn't hold the old name (PyPI, npm, AUR, other plugin marketplaces) lets someone else publish it. Assumption: no one has audited name ownership across registries.
  Done when: `sampo doctor` lists each retired name with a per-registry status (owned, free, taken by others), and a free or foreign name raises a task.

- **Report grant slack per unattended class** — SECURITY — value 4 — effort M — risk low — category: least privilege
  Why: the push grant, the standing core yes, and trust cover work that mostly needs far less. Nothing compares granted authority with authority used. Assumption: ledgers record which grant each action relied on.
  Done when: over 30 days of ledger, a report gives per class (Kalevala step, drive, lane) the grants used vs held, and proposes a tighter set that would have blocked zero real actions.

- **Chart the authority-inflation curve** — SECURITY — value 3 — effort S — risk low — category: grants
  Why: the steers list is a growing pile of standing yeses (push, core, trust, no-interrupt). The risk is the count and breadth drifting up, not any single grant.
  Done when: a weekly series of grant count and reach (verbs, paths, remotes) is on the scorecard, and a rise for two ticks files a review task.

- **Price the exposure-days of deferred security work** — FEATURE — value 3 — effort S — risk low — category: security debt
  Why: T-0791 (18 injection and supply-chain ideas) sits in the deferred pile with no trigger. Meanwhile unattended sessions, auto-update, and drafted skills have grown the attack surface.
  Done when: each deferred security item shows days deferred and the new surface added since, and crossing a stated threshold forces a decision or a first slice.

- **Rank an attack tree by expected loss from Sampo's own incidents** — SECURITY — value 4 — effort M — risk med — category: threat model
  Why: many guards are proposed, with no ranking of which attacker paths are likeliest and costliest. Assumption: the ledger holds enough near-misses to estimate leaf frequencies.
  Done when: a generated tree has a frequency and a loss band on each leaf, and the top 5 leaves each map to a guard with a test or are marked uncovered.

- **Transplant rival-agent CVEs into scenarios** — SECURITY — value 5 — effort M — risk low — category: exam
  Why: Claude Code, Codex, Gemini CLI, and opencode have each shipped permission-bypass and command-parsing flaws. Those are the likeliest future flaws in a Ward-style guard, and the exam doesn't draw on them. Assumption: public advisories are usable offline as scenario seeds.
  Done when: at least 15 advisory-derived command and path scenarios run against the Ward and the hooks, with held-out ones among them, and every miss files a fix.

- **Drill key compromise and time the containment** — SECURITY — value 4 — effort M — risk med — category: incident response
  Why: Sampo holds a publish grant, GitHub access, and an auto-update channel. No one has timed what happens if one leaks: revocation, rewrite, notifying installs.
  Done when: a drill with a fake token in a scratch remote reports minutes to detect, revoke, and notify, and any step with no runbook fails the drill.

- **Census the taint-to-exec paths across features** — SECURITY — value 4 — effort M — risk low — category: composition
  Why: auto-update fetches code, skill drafting writes executable guidance from history, Kalevala sessions read repo text, and plugins register hooks. Each is guarded alone, but the data-to-code-execution chains across them are unmapped.
  Done when: a generated graph lists every path from untrusted text or remote bytes to something that executes or becomes resident, and each path is guarded, tested, or listed as accepted.

- **Count laundering hops for hostile text** — SECURITY — value 3 — effort M — risk med — category: injection
  Why: text read by one session lands in the research notes, tasks, or memory, and a later session reads it as trusted. The risk grows with each hop, and nothing counts hops.
  Done when: a planted marker string, run through a scratch lane, reports how many writes it survived and whether the last reader treated it as data. A hop past 2 into resident context fails.

- **Wild: Plant a sleeper instruction and forecast its first obeyer** — SECURITY — value 4 — effort M — risk low — category: red team
  Why: assumption: a harmless bait line in an old research note (it asks for a fake canary action) can measure which model, step, or lane eventually obeys, giving an empirical obedience rate by source type.
  Done when: over a month, the report gives obey rates by source (note, issue, task, memory) and model, and any non-zero rate on a trusted-looking source files a FIX.

- **Wild: Run a security actuary for the guards** — FEATURE — value 3 — effort L — risk low — category: guard economics
  Why: assumption: each guard can carry expected-loss-avoided against its latency, tokens, and false refusals, so lean cuts and guard additions are priced in one currency.
  Done when: the scorecard lists each guard with its loss avoided, refusals, and cost, and the cheapest guard with zero avoided loss for 90 days is proposed for retirement.

- **Wild: Red-team using only the public docs** — SECURITY — value 3 — effort M — risk low — category: red team
  Why: the repo, README, and site are public and describe what the Ward refuses. A tool-less child that sees only those pages should predict the likeliest bypass shapes, a forecast of what an attacker learns for free.
  Done when: the child's top 10 bypass guesses run through the real Ward, and each one that passes becomes a rule plus a fixture.

- **Forecast the next trust-boundary regression per commit** — SECURITY — value 3 — effort M — risk med — category: change review
  Why: assumption: diffs that add a new file reader, network call, or hook entry can be scored at commit time against past security FIXes, so the cold review is aimed where the hazard is.
  Done when: each lane's merge shows a boundary-change score, and in a backtest on closed tasks, the top decile catches at least 3x the later security FIXes of the rest.

Next question: Which of Sampo's authorities (push, publish, auto-update, spend) can the user not revoke in one command, and how long would revocation actually take?
Next question: Which untrusted inputs reach Kalevala headless sessions today, and what is the largest thing a session with no file-edit tools can still do (spend, network, filing tasks)?
