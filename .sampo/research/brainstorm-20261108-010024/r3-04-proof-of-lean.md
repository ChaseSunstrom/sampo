# Brainstorm — lens: proof of lean

- **Book hook-seconds per session, not only p95** — PERFORMANCE — value 4 — effort S — risk low — category: hook latency
  Why: a per-call p95 hides that PreToolUse fires on every tool call; the open question "what is the hook p95 budget" has no stated answer. Assumption: starting budgets of 25 ms p95 on PreToolUse, 150 ms on SessionStart, and ≤3 s of total hook time per 100 tool calls.
  Done when: `sampo scorecard` prints hook-seconds per 100 tool calls from real session ledgers, and a hook that adds 10 ms per call moves the figure past its bar in a fixture.

- **Prove the auto-update check never blocks a hook** — PERFORMANCE — value 4 — effort S — risk low — category: update path
  Why: T-3874 part 2 runs a daily `sampo update` check from SessionStart or the drive tick. A slow or blackholed network there would stall every session start.
  Done when: with `git fetch` pointed at a non-routable address, SessionStart p95 matches the no-update baseline within the noise floor, and the check is shown running detached.

- **Detect duplicate hook and skill registration under the rename shims** — FIX — value 4 — effort M — risk low — category: rename safety
  Why: the thin `foreman` and `foreman-ui` plugins depend on `sampo`. If both are enabled, hooks may fire twice and skill descriptions may be listed twice, doubling resident context.
  Done when: a fixture with old and new plugins both installed shows each hook event firing exactly once and each skill name listed once.

- **Put a resident skill-description budget in the ship gate** — CLEAN — value 4 — effort S — risk low — category: context size
  Why: the pack mentions 1,396 skills and a `cc-skill-descriptions` card. Descriptions are resident in every session and are re-read each turn, and I found no gate on their total.
  Done when: a test sums the descriptions of everything a fresh session lists, fails above a committed number, and prints the biggest offenders.

- **Mute skill offers whose use rate falls below a floor** — FEATURE — value 3 — effort M — risk med — category: skill routing
  Why: T-3858 offers one pointer at the moment a skill fits. An offer that is never followed is pure re-read cost, and nothing yet computes offer-to-use precision per skill.
  Done when: `sampo skills` lists offer count, use rate and tokens spent per skill, and a skill under the floor after N offers stops being offered. Guard-related skills are exempt.

- **Lint injected text for token-dense strings** — CLEAN — value 3 — effort S — risk low — category: context size
  Why: bytes understate tokens for hex hashes, long paths, task-id lists, rune glyphs and box-drawing characters, all of which Sampo emits. Assumption: these tokenize at roughly 2 characters per token.
  Done when: a lint flags such runs in hook output and rules text, and replacing them with short handles cuts the measured token count of the first-reply injection in a before/after test.

- **Cap Sampo-originated lines shown in the terminal** — FEATURE — value 3 — effort S — risk low — category: attention budget
  Why: hook notices and system messages cost the user's attention even when they cost the model nothing. The lean work so far counts model context only.
  Done when: a session transcript yields a count of visible Sampo lines, and a gate fails when the median per session exceeds the committed cap.

- **Express hook latency in interpreter-start units** — PERFORMANCE — value 3 — effort S — risk low — category: bench method
  Why: the hook bench gate has to hold on the author's box and on CI alike. A fixed millisecond bar flakes, and one measured against `python3 -c pass` timed in the same run travels between machines.
  Done when: `bench_hooks.py` reports each hook as a multiple of a same-run interpreter-start probe, and the gate bar is stated in those units.

- **Attribute cache-miss turns to Sampo-initiated wakeups** — PERFORMANCE — value 4 — effort M — risk low — category: cache cost
  Why: cache reads are about 70% of tokens. A Sampo drive tick, lane message or hook that revives a session after the cache has expired forces a full re-read at the first reply (median context 278k).
  Done when: a report tags turns whose cache read fell to near zero by their trigger, names the Sampo-caused share, and a spaced-tick fixture shows one avoided miss.

- **Log tokens per closed task with each lean commit marked on the series** — FEATURE — value 4 — effort M — risk low — category: evidence
  Why: the lean claims are bench-based, while the user cares about real spend. A weekly series with a changepoint test can show whether a lean change moved real usage.
  Done when: the scorecard plots the series with lean commits annotated, and a change with no detectable effect after N weeks is listed as a candidate for reversion.

- **wild — Run one Kalevala session per round in guard-only mode** — FEATURE — value 4 — effort M — risk med — category: live control
  Why: the K=4 sessions per round (T-3843) give a randomizable arm. Randomly assigning one to guard-only gives a paired difference in tokens, wall time and filings on real work, so lean is shown in production rather than in a synthetic benchmark.
  Done when: each round's report states the guard-only vs full difference with the arm assignment logged, and the guard fixtures pass in both arms.

- **wild — Quiz a cold child on the first-reply context** — FEATURE — value 3 — effort M — risk low — category: usefulness density
  Why: size alone doesn't show whether the injected bytes are useful. A tool-less child that reads only the context dump should be able to name the three rules that matter and the next action.
  Done when: a scored quiz runs per release, the score is divided by bytes, and a section whose removal leaves the score unchanged is queued for deletion.

- **wild — Add `sampo why-slow` for the last minute** — FEATURE — value 3 — effort M — risk low — category: user-facing blame
  Why: users report slowness as a feeling, and the cause could be a hook, a cold cache, a huge context or the machine. A verb that reads the last 60 seconds and names the biggest contributor makes lean visible to them.
  Done when: in a fixture with a deliberately slow hook, the verb's one-line answer names that hook and its milliseconds.

- **wild — Seal a lean exam of planted bloat for future models** — FEATURE — value 2 — effort M — risk low — category: durability
  Why: Claude Code changed its usage window (SESSION_K 2→4), so lean assumptions go stale. A sealed set of "add a plausible helpful injection" tasks, rerun on each new model id, checks that agents still don't bloat the context.
  Done when: the set runs on a model change and reports how many planted additions passed the lean gate.

Next question: What share of the 12 billion weekly cache-read tokens does Sampo cause, measured from transcripts instead of estimated from injected bytes?
Next question: Do any lean cuts the gates accepted have a recurrence fixture, so a regression the cut caused would reopen it?
