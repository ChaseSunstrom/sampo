# Brainstorm — lens: sci-fi: 2030 lean harness

- **Add a cost-knee restart** — FEATURE — value 5 — effort M — risk med — category: context
  Why: cache reads are about 70% of all tokens and the median context is 278k at a session's first reply, so every extra turn re-reads a huge prefix. Assumption: a handoff of the task brief plus state costs far less than the remaining turns of a bloated session.
  Done when: a replay of 20 closed long tasks shows `sampo` picking a restart turn from a cost model, and the restarted run's total cache-read tokens fall at least 25% with the same close result.

- **Freeze the prefix and fail on cache-busting hooks** — PERFORMANCE — value 5 — effort S — risk low — category: cache
  Why: assumption: any hook that puts a timestamp, counter or reordered list early in the context busts the host's prompt cache on every turn, and nothing tests for it today.
  Done when: a test runs each hook twice on identical state and fails if its early-context bytes differ, and `sampo doctor` names any offender.

- **Stub unchanged re-reads** — PERFORMANCE — value 4 — effort M — risk med — category: context
  Why: the 278k median suggests duplicate file reads. Assumption: a PreToolUse check on Read can compare a content hash with an earlier read still in context.
  Done when: a second Read of an unchanged file returns a one-line pointer to the earlier turn, a changed file reads normally, and a test pins both.

- **Add lean measures to `sampo scorecard`** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: the user asked for a model-free scorecard with an hourly tick that turns a measure past its bar for two ticks into a task, and the request names "hooks fast, context small, guard intact". Assumption: these three are not yet scorecard rows.
  Done when: the scorecard prints first-reply tokens, hook p95 ms and the guard canary pass rate, and a seeded breach for two ticks files exactly one task.

- **Run a guard canary after compaction and resume** — SECURITY — value 5 — effort S — risk low — category: guard
  Why: the guard-intact requirement is only checked at start. Assumption: a compaction summary can drop the grants, rules or Ward state that a session depends on.
  Done when: a forced compaction fixture ends with a planted refused command still refused, and the canary is silent when the guard holds.

- **Diff-inject the session digest** — PERFORMANCE — value 4 — effort M — risk med — category: context
  Why: the profile digest and status are re-sent in full though most of it is unchanged. Assumption: a hash of the last injected digest lets hooks send only the changes.
  Done when: a three-turn fixture injects the full digest once and later turns inject under 20% of its bytes, with the full text recoverable from the ledger.

- **Check Ward behaviour on host payload drift** — SECURITY — value 4 — effort M — risk low — category: guard
  Why: Sampo targets Claude Code, Codex, Gemini CLI and opencode, whose hook payloads change between releases. Assumption: an unknown or missing field can currently fall through to allow.
  Done when: a corpus of recorded payload shapes per host version, plus mutated ones, passes the same refuse and allow table, and an unknown field in a guard-critical position refuses.

- **Tree-shake the resident rules** — CLEAN — value 4 — effort M — risk med — category: context
  Why: `plugin/rules/sampo.md` and MASTER.md are always loaded. Assumption: many lines never change an action. A replay of closed sessions with each line ablated would show which.
  Done when: a report lists rule lines whose removal changed no recorded decision, and removing the top batch cuts resident bytes without moving any exam score.

- **Add `sampo hooks explain`** — FEATURE — value 3 — effort S — risk low — category: developer experience
  Why: assumption: nobody can see what a hook would inject for a given event without running a session.
  Done when: the command prints, per hook, the exact bytes, milliseconds and trigger for a sample event, and a test compares its output with the real hook's.

- **Wild — Run the session in a microVM airlock** — SECURITY — value 4 — effort L — risk med — category: sandbox
  Why: wild. In 2030 the boundary is the VM and the Ward becomes a fast explainer. A bypass-mode session in a throwaway VM with the repo mounted copy-on-write could skip most per-call hook cost.
  Done when: one task runs end to end in the VM, a planted `rm -rf` of the host home does nothing, and per-call hook ms fall against the bench baseline.

- **Wild — Verdict a command while it is still being generated** — PERFORMANCE — value 3 — effort L — risk high — category: speed
  Why: wild. Ward evaluates the likely tool call as it streams, so the verdict is ready when the call lands. Assumption: the host exposes partial tool-call text, which it may not.
  Done when: on a recorded stream, the verdict is cached before the call completes, hook latency on that call is under 5 ms, and a mismatch discards the cache and re-evaluates.

- **Wild — Show a mass gauge in the statusline** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: wild. One live number, "Sampo adds 3.1k tokens, 41 ms", with a colour change when either passes its bar, makes leanness something the user can see and show others.
  Done when: the statusline shows both numbers from the session ledger, turns amber past the scorecard bar, and a snapshot test covers all three states.

- **Burn bytes out of the main thread** — FEATURE — value 4 — effort M — risk low — category: context
  Why: the demo shows scout subagents, but nothing measures how much exploration stays in the main context. Assumption: Grep and Read bursts above a size could be steered to a throwaway agent.
  Done when: `sampo scorecard` reports main-thread tool-result bytes per task, and a replay shows the nudge moving at least 30% of exploration bytes out.

Next question: Which hooks run on every turn versus only on tool calls, and what is each one's measured share of the p95 and of the first-reply 278k?
Next question: When the host adds its own native context trimming or guard, which of Sampo's lean and guard layers become duplicates, and what retires them?
