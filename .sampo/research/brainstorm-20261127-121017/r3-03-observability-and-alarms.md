# Brainstorm — lens: observability and alarms

I'm working as a brainstormer on the observability and alarms lens, using only the pack. No tools, so I'm reasoning from what's in it.

**Assumptions:** the runner, pilot and land print findings to logs (run-foreman log, land.log, pilot.log), and the lead reads them by hand. Alarms are described in the pack's own ideas list but not wired.

- **Make the runner file its own findings as tasks** — FEATURE — value 5 — effort M — risk low — category: capture
  Why: The lead's measurement says every cause A–F was found hours or days late by reading logs. The pack's constraint says capture should be automatic, deduped, with evidence.
  Done when: Injecting a known stuck lane (e.g. dirty worktree) into a test run produces exactly one `sampo capture --source discovered` task with the log line as evidence, and a second identical run creates no duplicate.

- **Alarm when lanes pile up, with one page per signature** — FEATURE — value 5 — effort S — risk low — category: alarms
  Why: 53 lanes returned-not-landed and 100 at the pilot stage went unnoticed; the lead found them by hand. Pack idea "Cap alarm fatigue: one page per signature per 30 min, then a digest" covers the throttle.
  Done when: Simulating 20 lanes parked at the pilot stage fires one alert within 5 minutes; repeating the same signature within 30 min produces no second page and a digest entry.

- **Alarm on a landing flatline while lanes wait** — FEATURE — value 5 — effort S — risk low — category: alarms
  Why: Median builder-done → trunk is 39.97 h with p90 136 h, meaning landings stopped for long stretches with no signal. Assumption: the land event journal records landing timestamps.
  Done when: A fixture with lanes waiting and no landing for N hours (configurable) raises exactly one alarm and clears when a landing occurs.

- **Replace the three log files with one lane event journal** — FEATURE — value 4 — effort M — risk med — category: observability
  Why: Findings are split across run-foreman log, land.log and pilot.log, which is why the lead had to read all three. A single ordered journal gives every alarm and capture one source.
  Done when: A full runner, pilot and land cycle writes events to one journal, and `sampo journal --lane T-xxxx` shows the lane's full history in order.

- **Count lead turns per landed lane and alarm on a climb** — FEATURE — value 4 — effort S — risk low — category: alarms
  Why: The pack says fewer lead turns is the main cost lever and weekly usage is on pace to run out ~28 h early; a rising turns-per-lane ratio is a direct early warning.
  Done when: The metric prints per day, and a fixture where the ratio doubles week over week raises one alarm.

- **Group refusals by signature and surface the repeat** — CLEAN — value 4 — effort S — risk low — category: observability
  Why: Causes A–F repeat as the same refusal text across many lanes (27 "[lane pilot: not started]", 22 dirty worktrees), but the lead saw them one at a time.
  Done when: `sampo refusals` lists each signature with a count and first/last seen, and a test with 27 identical refusals shows one row with count 27.

- **Name the stuck lane and its cause on the Board** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: Orphaned lanes sat "building" for 5 h to 475 h with no cause shown; the board only says "stalled".
  Done when: Each stalled card on the Board shows one cause code (e.g. `dirty-worktree`, `recovery-cap`) and its age, verified on the fixture snapshot.

- **Show a latency waterfall for every landed task** — FEATURE — value 3 — effort M — risk low — category: observability
  Why: The 39.97 h median is one number; nobody can see which stage (builder, pilot, land) ate the time.
  Done when: For one landed task the page shows per-stage durations summing to its builder-done → trunk time within one second.

- **Write an incident capsule on every stall** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: Stalls recur (runner pool crash, project-lock timeout killing builders) and each one was diagnosed from scratch.
  Done when: A simulated stall writes one capsule file containing the last 200 journal events, lane states and the runner version.

- **Fire a dead-man alarm when the runner stops** — FEATURE — value 4 — effort S — risk low — category: alarms
  Why: The runner crashed on its own pass (T-7284) and nothing noticed until the lead looked; assumption: the runner writes a heartbeat.
  Done when: Killing the runner in a test causes an alarm within the configured heartbeat window (e.g. 3 min).

- **Dead-letter lanes that can't be classified** — FEATURE — value 3 — effort S — risk low — category: reliability
  Why: Some states match no resume rule (the 8 pilot reasons missed by string match). A dead-letter list with a count makes them visible instead of silently parked.
  Done when: A lane with an unknown pilot reason appears in `sampo dead-letter` with its raw reason text, and the Board shows the count.

- **Wild — Ask a local model "what just happened?" on each alarm** — FEATURE — value 3 — effort M — risk med — category: alarms
  Why: Assumption: alarm payloads are structured enough for a local model to summarise in one line. Keeps cost near zero (local model) and gives the lead a readable page.
  Done when: Each alarm carries a one-sentence summary generated locally, and when the model is unavailable the alarm still fires with its raw signature.

- **Wild — Make the factory audible** — FEATURE — value 2 — effort S — risk low — category: delight
  Why: The lead needs to know about pile-ups without reading a page; assumption: the user is at a desk with a speaker.
  Done when: A pile-up alarm plays one short tone once per signature, and silence is the default when no audio device is present.

- **Wild — Bisect a red trunk automatically to name the lane that broke it** — FEATURE — value 4 — effort L — risk med — category: alarms
  Why: Red trunk is currently diagnosed by hand; the journal of merges (once built) gives the candidate list.
  Done when: A seeded red merge in a fixture names the breaking lane in fewer than log2(N) test runs.

- **Wild — Let a standby runner on the LAN box take over on heartbeat loss** — FEATURE — value 3 — effort L — risk high — category: reliability
  Why: Dead-man alarm tells the user the runner is down; a standby removes the need to be awake to act. Assumption: a second machine is available.
  Done when: With the primary killed in a test, the standby resumes the lanes within two heartbeat windows without duplicate builders.

Next question: What is the true end-to-end latency distribution per stage (builder, pilot, land) — the pack gives only the total, so which stage is the real bottleneck?
