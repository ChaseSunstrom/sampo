# Brainstorm — lens: grid

**Grid used.** Surfaces: web UI, CLI and plugin hooks, headless `sampo run`, the LAN box (jarvis), and the ledger and exam. Actors: the user, the lead, builders (Claude-family and the local 27B), and the unattended night run. Failure modes: missing, wrong, slow, unsafe, unclear.

- **Degrade cleanly when jarvis is down** — FIX — value 5 — effort S — risk low — category: reliability
  Cell: unattended × LAN box × missing. Why: every local mechanism (shadow lanes, verifier, pre-review) depends on one box, and a 168–235 s cold call is hard to tell from a dead one. Add a health probe and a circuit breaker. While the breaker is open, each mechanism no-ops, and the ledger tags the lane `verifier:absent` so outcome stats aren't misattributed.
  Done when: with jarvis firewalled, a lane lands normally, and the ledger shows `verifier:absent` with no added wall time over 5 s.

- **Give every local verdict a deadline and drop late ones** — PERFORMANCE — value 4 — effort S — risk low — category: performance
  Cell: builder × LAN box × slow. Why: context grows from 3k to 40k tokens per lane, so turns slow down, and the constraint says no slow local call on the critical path. Each call gets an anytime budget. A verdict that misses it is logged as `late` and never applied, so it can't act on a stale diff.
  Done when: the ledger counts late verdicts per mechanism, and none of them changed a lane decision.

- **Sandbox every test the local model writes** — SECURITY — value 5 — effort M — risk med — category: security
  Cell: builder × CLI × unsafe. Why: distinguishing tests, property tests, the breaker and "whispered" tests are all generated code that runs inside lanes. Run them with no network, a read-only repo, an ephemeral tmp, and CPU and time caps.
  Done when: a planted test that tries `curl` or writes outside tmp fails inside the sandbox, and the lane records it as a verifier fault.

- **Scan the training corpus for injected instructions before any LoRA** — SECURITY — value 4 — effort M — risk med — category: security
  Cell: unattended × ledger × unsafe. Why: assumption: repo text, issue bodies and diffs carry injection (T-0791 already lists 18 injection ideas). A LoRA trained on them learns the injection as behaviour. "Redact and fence" covers secrets, not poisoning. Add a classifier pass plus canary prompts evaluated after training.
  Done when: a seeded poisoned trajectory is either rejected, or caught by a post-train canary that blocks promotion.

- **Check the exam set against the training set for contamination** — FIX — value 4 — effort S — risk low — category: reliability
  Cell: lead × ledger × wrong. Why: the pack warns about the "SWE-Bench Illusion", and exam scenarios plus ledger replays will feed LoRAs. Hash-dedup normalised diffs and briefs between the exam and the training sets.
  Done when: `fm exam` refuses to score a LoRA whose corpus shares a shape-hash with any held-out scenario.

- **Version the ledger schema with a migration test** — CLEAN — value 4 — effort S — risk low — category: reliability
  Cell: unattended × ledger × wrong. Why: dozens of mechanisms will add fields, and silent label loss corrupts every learned artifact. The 381 reports that read as `no_report` show labels already degrading.
  Done when: CI fails if a ledger writer emits a field the schema doesn't declare, or drops one it does.

- **One knob: `sampo intelligence off|lean|max`** — CLEAN — value 4 — effort S — risk low — category: simplicity
  Cell: user × CLI × unclear. Why: there are 150+ ideas in flight, and the user should not tune each mechanism separately. Three profiles map onto the mechanism toggles, and `fm doctor` prints which mechanisms are on and each one's payback.
  Done when: `fm doctor` shows the profile and a per-mechanism on/off with cost per landed task.

- **Generate a docs page per mechanism from the ROI board** — FEATURE — value 3 — effort S — risk low — category: docs
  Cell: user × web UI × unclear. Why: docs are thin, and mechanisms come and go through auto-retire. Each page states what the mechanism is, the stage it plugs into, its evidence, its kill experiment and its current payback. Pages are written from data, not prose that drifts.
  Done when: retiring a mechanism removes its page, or marks it retired, in the same commit.

- **Serve selection and verification as an MCP server on jarvis** — FEATURE — value 4 — effort M — risk med — category: developer experience
  Cell: other agents (Codex, Gemini, opencode) × surface × missing. Why: the standing rule says Sampo isn't Claude-specific, and T-0335/T-0336 are blocked on per-harness wiring. One MCP endpoint (`select`, `verify`, `localize`) reaches every harness without hooks.
  Done when: an opencode session calls `verify` on a diff and receives a verdict that is logged in the ledger.

- **Send an optional async nudge to the phone when the verifier abstains** — FEATURE — value 3 — effort M — risk low — category: devices
  Cell: user × phone × missing. Why: the abstain band routes unsure cases up, but full autonomy forbids blocking. Push a one-tap "ship / hold" through a self-hosted notifier. Default after a timeout: escalate the model. Off unless the user enables it.
  Done when: with it enabled, a tap is recorded as a gold label. With no tap, the lane proceeds after the timeout.

- **Show "intelligence on this lane" in the web UI's lane view** — FEATURE — value 3 — effort S — risk low — category: UI
  Cell: user × web UI × unclear. Why: the user can't see which mechanisms touched a lane. Show a compact strip of chips (localized, verified, selected 3→1, verifier late). Each chip greys out when the mechanism was absent, with a loading shimmer while a local call runs.
  Done when: screenshots show the strip on a lane in each of the states running, absent, late and done.

- **Wild: a nightly fire drill for the intelligence stack** — FEATURE — value 4 — effort M — risk low — category: reliability
  Cell: unattended × LAN box × all failure modes. Why: wild. The drill kills jarvis, serves a corrupted LoRA, injects 10× latency and flips a verifier's labels, then checks that the breaker, deadline, canary and payback meter each trip.
  Done when: the morning digest lists each drill and whether its guard caught it.

- **Wild: turn every idle LAN machine into a verifier node** — FEATURE — value 3 — effort L — risk med — category: performance
  Cell: unattended × LAN box × slow. Why: wild. A single box is the bottleneck. Laptops can join an authenticated local mesh while idle, take small verifier or test jobs, and leave on any user input. Nothing leaves the LAN.
  Done when: a second node halves the night-shift queue time in a measured run.

- **Wild: a steer predictor trained on the user's 90+ steers** — FEATURE — value 4 — effort M — risk med — category: unspoken needs
  Cell: user × lead × missing. Why: wild. The "what earlier brainstorms missed" list shows the user repeatedly catching gaps by hand (throughput alarm, dormant lanes, fix-round cap). A 27B prompt or LoRA over the steers proposes candidate standing rules before the user has to say them. Score it against future steers in a time split.
  Done when: in a time-split replay, at least 20% of later steers were predicted beforehand.

**Earlier question my lens can answer:** the time from lane death to the lead noticing is a lead × CLI × slow cell. Count it from the breaker or heartbeat timestamp, so the first idea also yields that metric.

**Empty cells:** car, watch and voice; nothing in the pack shows the user meets Sampo there. Hook-path slowness is already covered by the bench guard and latency SLOs. Web UI × unsafe has no evidence of remote exposure; that is an assumption to check.

Next question: Is the web UI reachable from beyond localhost, and which of its actions can trigger a ship or push?
Next question: When jarvis is busy or down today, what does each local mechanism actually do, and is it recorded anywhere?
