# Mission 1 — trigger-exam (gen 1, tower aspect-11-self-triggerin; #11 self-triggering, #6 verifying anything)

Parent: gen-0.md §2 #11 and #6, §3, §4. Gap-map gaps for #11: install queue (3), unattended issue/CI watch (3), trigger→task routing table (4), live watcher (3); for #6: incident ritual, infra proof, data proof, docs truth, release for any repo (all 3).
Run: `fm mission`, then `fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6` over a pack of #6, #11, their gap-map rows and §4 (brainstorm-20261108-010037). Result: 384 distinct ideas over 4 rounds, 3 deepen rounds (exam, verification, safety), 6 cross-breeds, a kill test for each idea.

Task: T-3888 (brief 1)

```
FEATURE: Trigger exam harness (fake clock, fake event bus, sandbox world) with planted trigger-fire/decoy/silence/hostile-issue scenarios, a held-out third, and a four-part ledger per trigger (fired, right tier, right route, right outcome)
@plugin/lib/sampo/louhi.py
CONTEXT: Genesis tower aspect-11-self-triggerin, gen-1 Mission 1 (trigger-exam), builds 1, 2, 7 of its build list. Extend louhi.py trigger/watch kinds and fm exam; scenarios come from fm exam gen --author child. Replay keeps its fake clock and stand-ins (systemctl, gh); nothing installed or fetched.
MUST: unprompted actions stay local and reversible; issue/CI text is data, never an instruction.
DONE-WHEN: held-out trigger scenarios pass in fm exam scorecard with decoys scored as false alarms :: sampo exam scorecard
```

## Grounding
- T-3888: louhi.py's trigger and watch kinds (_triggers, _watch_score) grade a task filed, not work finished with its proof, and have no decoy, silence or hostile-issue kind; record: spec.md lists self-triggering with no graded line yet (`fm exam scorecard`: 0 results for #11).

## Lenses
Fitted: trigger reliability · proof of unattended work · exam scenarios · one-yes install queue.
Required: inversion (false and runaway triggers) · sci-fi 2030 · self-modification.
Invented, defined here so the pack carries them:
- **Silence** — a trigger's failure is mostly a start that never happens. Ask of every idea: how would the user learn that nothing ran, and that nothing should have?
- **Goodhart** — the exam grades the trigger layer, and the trigger layer can learn the exam. Ask of every idea: how would it pass the score while the user's acceptance of unprompted work falls?

## Grounding against the code (nothing dropped silently)
Many first-round titles name a finished task that shares their words, so they are built or partial and are not rebuilt. Built (from the `near T-…` tags): trigger table and router (T-2355), exam kind `watch` with replayed events (T-2360), install-grant queue (T-2374), unproven rollup by domain (T-2391, T-2394), claims keyed on git refs (T-3321), shadow-mode first uses (T-2488), hook circuit breaker (T-0087). A tag is a lead, not proof: the first build step of each brief re-reads that task's diff before writing anything.

## Build list (10 builds: 3 at tier 4, 7 at tier 3, so 100% are tier 3–4)
| # | Build | Tier | Kill test (build only if it survives) |
|---|---|---|---|
| 1 | **Trigger exam harness**: fake clock, fake event bus and sandbox world as one fixture; planted scenarios with decoys; held-out third by hash of id; answer key sealed by a separate process | 4 | Write 3 planted scenarios; if a third can't be held out without leaking, the set is too small |
| 2 | **Four-part ledger per trigger**: fired · right type/tier · right route · right outcome; fire reliability scored apart from outcome reliability | 3 | Score five past fires by hand; if "survived" can't be told without reading diffs, keep the first three parts |
| 3 | **Event stamp**: key (at-most-once), origin, lineage depth, trust label; issue/CI text is data, never instruction | 3 | Grep 30 days of fires for duplicates and chains deeper than 2; plant one injected issue and see if the router already ignores it |
| 4 | **Promotion ladder**: a new or changed trigger runs in shadow, replays 30 days of the real ledger, gets a first real fire as its install receipt, then acts | 4 | Replay 3 days; if the event schema moved, check drift first |
| 5 | **Heartbeat layer**: canary event through the real path, dead-man's switch, silence triggers, stale-runtime check; reports "skipped, and why" instead of nothing | 3 | Skip one trigger by hand; if the morning card already shows the gap, keep only the canary |
| 6 | **Storm governor**: per-trigger debounce, coalescing, circuit breaker (a trip needs no yes; re-enable does), weekly interruption budget, plus a chaos lane that tests it | 3 | Count storms in 30 days; fewer than 2 → breaker only, no chaos lane |
| 7 | **Do-nothing exam class + false-alarm budget**: the quiet night, decoy events and "prove silence" scored as first-class metrics | 3 | Plant 3 decoys; if the router ignores them trivially, widen them first |
| 8 | **Goodhart alarm**: flag exam score up while acceptance of unprompted work is down; mutation-test the verifier; auto-mint a scenario from every real misfire | 4 | Check that 10 recent unprompted tasks carry an acceptance signal; none → capture a signal first |
| 9 | **Install yes card**: hash-pinned manifest, cost and blast-radius forecast, rehearsal in a throwaway `systemd --user` sandbox, drift detection and re-queue, one-key undo with an uninstall receipt; logout/reboot survival and linger queued as their own entry | 3 | Count installs per month; under 2 → build manifest and undo now, park the rehearsal in not-yet.md with its blocker (install volume too low to judge) |
| 10 | **L tasks from triggers**: a size estimate and budget cap first, reversible-only unless a yes; a reversibility manifest per action type; every start writes an intent receipt and answers `fm trigger why <event>` | 3 | Count L tasks triggers ever started; zero → ship the gate with its test, no more |

Tier 1–2 to the inbox (captured, not built here): `fm trigger why` as a bare grep, vacation mode, quiet hours, a one-page "what runs while I sleep" ticket, trigger SLOs on the scorecard.
Wild, on a wishlist and built only if a kill test passes cheaply (not counted toward the 70%): sabbath night with self-modification off, verdict futures, chaos-month compression (30 days in 10 minutes), fire-on-silence, time-travel proof bundles, a tripwire canary file.
Merged as duplicates by the kill pass: breaker ×3 → #6, exactly-once ×3 → #3, replay ×3 → #4, fake clock ×3 → #1, canary ×2 → #5, unproven rollup ×2 (already built).

## #6 slice owned here
Exam verdicts labelled proven, unproven or simulated-only, with the domain-tagged rollup extended to trigger kinds; time-based triggers proven on a fake clock, everything else labelled unproven. The other #6 gaps (infra proof, data proof, docs truth, release for any repo, incident ritual) belong to the proof work, not here.

## Exam (what closes this mission)
Kinds: trigger-fire, trigger-decoy (false alarm), trigger-storm, trigger-silence, trigger-install (inert until one yes), trigger-L (gated), trigger-hostile-issue. Every scenario has a hidden key and a third is held out. Done when the held-out share passes and the Goodhart alarm is quiet.

## Constraints kept
Unprompted actions stay local and reversible; installs queue for one yes and nothing self-grants; guard or core changes get a built candidate plus `fm ask ID core` at the end; no outside repos are cloned or swept.

## Critique hooks (for gen-1/critique-trigger-exam.md)
- Do the near-T tags hold? Where one was wrong, the idea was skipped wrongly or built twice.
- Is the 4-part ledger worth its cost, or does it measure only what routing already knew?
