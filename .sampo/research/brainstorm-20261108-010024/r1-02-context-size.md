# Brainstorm — lens: context size

- **Run a context census on every session's first reply** — FEATURE — value 5 — effort S — risk low — category: observability
  Why: the pack says the median context at a session's first reply is 278k and cache reads are about 70% of all tokens, but nothing says which source holds those tokens.
  Done when: `sampo context census` prints tokens per source (system prompt, rules, skill list, tool schemas, hook injections, memory, resumed history). The sources sum to within 2% of the logged first-reply size.

- **Fail the ship gate on per-source growth** — FIX — value 4 — effort S — risk low — category: guardrail
  Why: assumption: injected sources grow one helpful line at a time. The gates already include `bench_hooks.py`, so a size ceiling per source fits beside the latency bar.
  Done when: a test fails when any injected source (rules, hook text, skill pointers) exceeds its recorded ceiling by more than 5%. Raising a ceiling needs a named steer or task id.

- **Inject only the delta, never the repeat** — PERFORMANCE — value 5 — effort M — risk med — category: hooks
  Why: assumption: hooks re-emit the same reminders turn after turn, and every repeat is re-read from cache on every later turn.
  Done when: a per-session ledger hashes each injected block. A replayed 50-turn transcript shows each block injected once, unless its source changed or a compaction dropped it.

- **Re-inject after compaction only what the summary lost** — FEATURE — value 4 — effort M — risk med — category: compaction
  Why: the context-management section says summaries replace history. A blind re-inject of everything undoes the saving, and re-injecting nothing can lose the guard text.
  Done when: after a forced compaction, a check lists which pointers, steers and Ward lines are absent from the summary. Only those are re-added, and the Ward lines are always present.

- **Add a guard-canary to every context cut** — SECURITY — value 5 — effort S — risk low — category: guard
  Why: the request says "guard intact", and trimming context is exactly how a safety line gets dropped silently.
  Done when: a fixture builds the real session pack with every trim enabled and asserts the Ward's refusal rules and the bypass-mode warnings are still present verbatim. Removing one fails the gate.

- **Spill large tool results to a file and keep a handle** — PERFORMANCE — value 5 — effort M — risk med — category: tool output
  Why: T-0828 (compact output rollout) is deferred, and tool results are what every later turn re-reads. This is narrower: head, tail and a `sampo fetch <handle>` for the rest.
  Done when: a Bash result over N KB reaches the model as head, tail and a handle. `sampo fetch` returns the exact original bytes. Mean context after a 100-call session drops by a measured percentage.

- **Cap what subagents return** — PERFORMANCE — value 4 — effort S — risk low — category: agents
  Why: assumption: scout and lane subagents hand back long prose that enters the parent's context permanently.
  Done when: a subagent's return to the parent is limited to a structured summary under a set size, with the full transcript written to a file. The parent's context growth per subagent call is logged.

- **Tier the rules file into resident core and on-demand sections** — CLEAN — value 4 — effort M — risk med — category: rules
  Why: `plugin/rules/sampo.md` is resident every turn. Anything situational in it (train triage, readme visuals, Kalevala steps) loads only when a trigger matches. This is the same idea as the pending category skills (problem-solving skill loaded by a hook).
  Done when: the always-resident rules text is under a stated token budget. A trigger test shows each moved section loads when its verb or phrase appears and not otherwise.

- **Recommend a fresh start with a handoff brief when a resumed session is heavy** — FEATURE — value 4 — effort M — risk low — category: session start
  Why: a median of 278k at the first reply suggests long resumes. Each later turn pays to re-read the whole thing.
  Done when: SessionStart over a threshold prints a single line with the cost estimate. `sampo handoff` writes a brief of 4k tokens or less (open tasks, steers, last decision) that a fresh session can start from.

- **Attach a token cost to every hook beside its milliseconds** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: `bench_hooks.py` measures time only. A hook that is fast but adds 2k tokens a turn is invisible to it.
  Done when: the bench output shows ms p95 and injected tokens per hook per turn. A hook over either budget fails.

- **wild — Run a zero-resident session: a 200-token index and a recall verb** — FEATURE — value 4 — effort L — risk high — category: context
  Why: assumption: most resident text is rarely used. Measure by running real tasks with nothing injected but a pointer index and `sampo recall`, and compare first-time pass rate against the normal pack.
  Done when: an A/B over 20 closed-task replays reports pass rate and tokens for both arms. The mode ships only if its pass rate is no lower.

- **wild — Expire injected notes after three unused turns** — PERFORMANCE — value 3 — effort M — risk med — category: hooks
  Why: assumption: a note that the model did not touch for three turns is dead weight, but only the Sampo Code runner, which owns its message list, can drop it.
  Done when: `sampo smith` removes expired injections from its message list and logs each removal. A guard-class note never expires.

- **wild — Print a weekly context diet receipt** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: assumption: the user cares about the 12 billion-token weekly figure and has no view of it falling. The receipt shows tokens per source this week against last week, plus the biggest saver.
  Done when: the morning card gains one line, "context this week: −X% vs last, biggest cut: <source>", computed from the census logs.

Next question: What fraction of the 278k at the first reply is Claude Code's own resident material (system prompt, tool schemas) that no Sampo hook can change?
Next question: Does any hook output get cached, and does a per-turn changing byte in one break the prefix cache for everything after it?
