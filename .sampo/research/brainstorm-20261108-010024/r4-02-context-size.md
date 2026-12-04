# Brainstorm — lens: context size

Lens: context size (lean context, hooks fast, guard intact). Every idea below is new relative to the list. Evidence comes from the pack: cache reads are about 70% of tokens, the median first-reply context is 278k, and Kalevala children and the ward (the guard) are in play.

- **Scan spilled tool results for injection off-context** — SECURITY — value 4 — effort M — risk low — category: lean+security
  Why: assumption: spill-to-file handles are planned, so the spill step is the one moment content is off-context and free to inspect. Scanning there lets the model see a clean excerpt and a "flagged" note instead of raw hostile bytes. Spill files should be 0600 with secrets scrubbed.
  Done when: a fixture file with a planted "ignore prior instructions" line, read through a spill, yields an excerpt with that line fenced and flagged. A fixture secret is absent from the spill file.

- **Teach the rule in the denial, not in residency** — SECURITY — value 4 — effort M — risk med — category: guard+lean
  Why: the ward enforces in code, so the resident prose copy is only there to steer the model. Putting the rule text in the deny reason (just-in-time) lets resident guard prose shrink. Measure it with the guard-intact refusal fixtures.
  Done when: with resident ward prose cut to one line, the refusal corpus still refuses 100% and first-reply bytes drop. Re-attempt rate after a deny is no worse than baseline.

- **Check compaction summaries for laundered instructions** — SECURITY — value 4 — effort M — risk low — category: summary integrity
  Why: a compaction summary is model-written and then trusted by later turns. Injected content could surface in it as an imperative that looks like the user's. Nothing in the list checks this.
  Done when: a post-compact hook flags any summary imperative not traceable to a user message or the brief. A planted case is caught in a fixture.

- **Rank routines by turns × context to choose which become macros** — FEATURE — value 5 — effort M — risk low — category: user value
  Why: cache reads dominate, so a routine's cost is turns multiplied by the context at each turn, not its own output size. The user's asks for calling cards and skills (T-3857, T-3867) need a ranking that says which hand routine to macro first.
  Done when: `sampo repeats` prints routines sorted by cache-read tokens, and the top one is named with its measured turn count.

- **Learn per-command trim rules from which output lines the model later cites** — PERFORMANCE — value 4 — effort M — risk med — category: tool output
  Why: compact output (T-0828) is deferred for lack of a rule source. A purely deterministic, per-command statistic of never-cited tails needs no model. A guard canary must pin failure lines.
  Done when: at least 3 command classes get a trim rule, never-cited lines drop 40% or more, and a failure-line survival fixture still passes.

- **Hand Kalevala children the standing intent by hash plus the one relevant clause** — CLEAN — value 3 — effort S — risk med — category: child prompts
  Why: every seed, spec and cold-read charter carries the full standing-intent text, and a four-session round pays for it four times. Assumption: the clause per role is derivable. The cold-read charter keeps the full fence, so the guard doesn't thin.
  Done when: child prompt bytes drop and a cold read still fails a planted standing-intent violation.

- **Capture oversized pastes to a file at intake** — FEATURE — value 4 — effort S — risk low — category: user value
  Why: pasted logs and diffs are a large, user-controlled context source. Intake already wants verbatim capture (T-0790). Assumption: a hook can't rewrite the prompt, so Sampo stores the paste and tells the model to read it by range.
  Done when: a 40 KB paste is stored under `.sampo/`, a pointer with a 20-line head and tail is offered, and the model's next reply cites a range rather than the whole file.

- **Run a history-value A/B: resume with full history vs. diff plus brief** — FEATURE — value 3 — effort M — risk low — category: measurement
  Why: "fresh session per task" is proposed but untested. Replay closed tasks both ways and compare first-time-pass and tokens, so the choice rests on data.
  Done when: a report shows pass rate and cache-read tokens for both arms on 20 or more closed tasks, with a recommended default.

- **Report per-project context outliers with their top contributor** — FEATURE — value 3 — effort S — risk low — category: attribution
  Why: a single median (278k) hides that repos like this one (9243 files, 2836 research files) probably sit far above it.
  Done when: `sampo doctor` names the three heaviest projects by first-reply size and the largest source in each.

- **wild — Keep-alive heartbeat priced against cache rebuild** — FEATURE — value 3 — effort M — risk med — category: cache
  Why: assumption: a 278k prefix rewrite costs far more than a cached read. When the user is likely to return (their usual cadence), one cheap ping before expiry may beat rebuilding.
  Done when: a priced simulation over real session gaps shows net token savings. The ping is off by default and logged.

- **wild — Rewrite the transcript at close to drop never-cited tool results** — PERFORMANCE — value 4 — effort L — risk high — category: resume
  Why: assumption: resume replays the host's session file. Pruning dead results at close makes resumed sessions smaller without a model-written summary, so there is no laundering. The rewrite must be reversible, keeping a backup.
  Done when: a resumed session's first-reply context shrinks and a replayed task still passes. Undo restores the original byte for byte.

- **wild — Session regret log: each retired heavy session names the context it wished it hadn't loaded** — FEATURE — value 3 — effort S — risk low — category: feedback loop
  Why: a retired session knows what it never used. Aggregated weekly, those entries become the evidence for which sources to cut, and cuts are checked against guard fixtures.
  Done when: a weekly digest lists the top five regretted sources with counts, and one cut ships through the guard-intact gate.

Next question: which turn-count and context-size drivers in the real session logs belong to the host (system prompt, tool schemas) rather than to Sampo, and can Sampo influence them at all?
Next question: what does the user pay, in trust, when a lean cut hides something the model needed, and how would they notice?
