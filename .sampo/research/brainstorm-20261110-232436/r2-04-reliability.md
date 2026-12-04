# Brainstorm — lens: reliability

Lens: reliability. The pack’s hard limit says detectors that only print and lists that only exist are rejected — so every idea below makes a check load-bearing: it blocks the action it guards, or it is measured by a number that moves when the failure stops.

- **A done-claim is blocked until a live probe passes** (FIX) — value 5 — effort M — risk low — category: verification
  Why: T-4157 — 54 steers from “fixed” reported without looking; the user reported one screen broken 10 times in 29 h. The probe (run the test, hit the URL, `git diff` clean) is a gate in the reply path, not a printed line.
  Done when: a unit test forces a “done” claim with no probe result and the hook blocks it; the steer audit’s “reported-broken” count drops to zero on the next long session.

- **Every standing steer gets a decision-point tripwire, not a session-start banner** (FIX) — value 5 — effort M — risk med — category: steer enforcement
  Why: pack: “standing preferences not applied at the moment of a decision”; 97% of repeats had what they needed already. The tripwire fires only when the decision category matches (e.g., about to `sampo ship` → publish-grant rule), so it is cheap and never nagging.
  Done when: a scripted run makes a decision that violates a steer and the tripwire blocks it; steer repeats in the next session drop below 30% of the 210 baseline.

- **Classify every re-ask as miss vs status-poll and act differently** (FIX) — value 4 — effort S — risk low — category: re-ask handling
  Why: earlier brainstorms left this open; the answer decides the verdict. A re-ask after a “done” claim is a miss (require fresh evidence, one line); a re-ask mid-task is a poll (give progress, not a re-answer).
  Done when: `sampo stats` shows the miss/poll split and the “done-then-re-ask” class drops below 5% of re-asks on the next session.

- **Guard parse-failures are a separate counter, excluded from the risk budget** (FIX) — value 4 — effort S — risk low — category: risk budget
  Why: T-4162 — “106 of 6” risk budget inflated by the guard’s own can’t-parse refusals; 98 of 146 JARVIS blocks were parse gaps. Counting them as risk steps autonomy down for the wrong reason.
  Done when: the risk budget shows two numbers (real-danger / parse-gap) and autonomy no longer degrades when parse-gaps spike on the JARVIS replay.

- **Refusal memory: a refused command + its named rewrite is never re-submitted** (FIX) — value 4 — effort S — risk low — category: refusal loop
  Why: T-4164 — self-matching pgrep/pkill refusal hit 106 times in one session, 3 more in the next. The first refusal records the rewrite; a match on re-submission auto-uses it.
  Done when: replaying the offending session shows the refusal once, then the rewrite is applied silently; zero re-hits.

- **Stop hook stays quiet while its own evidence gate is running** (FIX) — value 3 — effort S — risk low — category: noise
  Why: T-4163 — 103 nags on the JARVIS box while the gate that produces the evidence was still mid-run. The hook checks gate state first; if running, it waits, not nags.
  Done when: the JARVIS replay shows zero Stop-hook nags during an active gate; nag count when idle is unchanged.

- **One state machine for pause/stop/hold; `--until` lifts itself** (FIX) — value 4 — effort S — risk low — category: pause control
  Why: T-4165 — “pause until 1 am” needed the user to lift it and the session sat idle 10.5 h. A single state machine with a clock check lifts any timed hold and files the reason.
  Done when: `sampo pause --until` with no other input auto-lifts at the time and logs it; idle-time after a pause drops below 5 min.

- **Cross-machine probe: before “done” or “shipped”, check sibling boxes for the same bug** (FEATURE) — value 4 — effort M — risk med — category: remote reliability
  Why: pack asks “do any automatic checks run on JARVIS as well?” and “child sessions overseen: the box fixed bugs the user reported here twice.” The probe is one `git log` + one test run on the sibling, run only when the claim matches its repo.
  Done when: a bug fixed on main is caught on JARVIS before the user reports it there; the “other machine” steer count drops to zero.

- **Promises are a ledger: “Next: X” is a contract that the next turn must either start or explain** (FIX) — value 4 — effort S — risk low — category: promise tracking
  Why: user’s own words — “promises dropped between steps.” The ledger is one line per promise; a turn that neither starts nor explains the open one gets a one-line reminder injected.
  Done when: a session replay shows zero dropped “Next:” promises; the count is in `sampo stats`.

- **Reliability scorecard: every mechanism reports which steer it stopped this week** (FEATURE) — value 4 — effort M — risk low — category: measurement
  Why: the hard limit says every idea must name how its effect is measured. This is the single dashboard: each mechanism (probe, tripwire, refusal memory, etc.) shows steers-prevented, false-positives, and cost. If a mechanism’s number is flat for two weeks, it is a candidate for removal (lean substance rule).
  Done when: `sampo reliability` prints the per-mechanism table and the weekly steer count is the primary number; a mechanism with zero steers-prevented in 14 days is flagged.

- **Wild — “Lie detector” replays every done-claim against live repo state on a schedule** (FEATURE) — value 5 — effort L — risk med — category: verification
  Why: wild, ambitious: a nightly local-model pass takes each “done” from the last 24 h and replays the check (test run, `git diff`, URL hit). A mismatch files a regression task before the user notices. This is the “fixed without checking” failure made structurally impossible.
  Done when: the nightly run catches a planted broken claim in under 10 min and files a task; the user’s “still broken” reports drop by half on the next long session.

- **Wild — Steer-forecast oracle: a local model trained on the user’s 573 messages predicts the next steer; Sampo pre-stages the fix** (FEATURE) — value 4 — effort L — risk high — category: foresight
  Why: wild, from the pack’s own data (210 steers, 70% repeats, 97% the agent had the info). The model is small (fine-tuned on the steer corpus, runs locally), and only fires when confidence > threshold. It does not send a message; it pre-stages the fix in the next reply so the user sees it handled before asking.
  Done when: on a held-out 50-message slice, the oracle predicts at least 30% of actual steers; the “repeat” steer count drops 20% in the next session.

- **Wild — “User-ghost” replay: before any reply, a local model simulates the user’s next message from the reply’s own claims; if it finds a gap, the reply is revised** (FEATURE) — value 5 — effort M — risk med — category: foresight
  Why: wild, cheapest path to “think through before acting.” One short local-model call per reply (not a new frontier turn). The ghost is prompted with the user’s standing intent + the reply’s claims; it outputs a one-line critique or “ok.” If critique, the reply is revised once. This is the “pre-action foresee checkpoint” made concrete and cheap.
  Done when: A/B on the last 50 replies: the ghost-flagged replies have 2× fewer follow-up steers; cost per reply increases by <5 tokens.

- **Local-model best-of-N with a hard verifier: S/M tasks run N times locally, keep the best, frontier only on verifier fail** (FEATURE) — value 5 — effort L — risk med — category: local model
  Why: pack: “local models reach frontier results on real work (decomposition, verification, search over attempts).” The verifier is the existing test gate, not a new model. N starts at 3; the frontier fallback is only when all N fail. This is the “order of magnitude” cost cut made structural.
  Done when: on the 9 held-out scenarios, the local best-of-3 passes ≥80% with <20% the cost of a single frontier run; the cost-per-task number on the Board reflects the split.

- **Reliability chaos-on-idle: when no user work is queued, Sampo replays yesterday’s session and counts steers prevented by its own mechanisms** (FEATURE) — value 4 — effort M — risk low — category: self-test
  Why: wild-adjacent, uses the idle-capacity idea already in the pack. The replay is cheap (local model, no frontier). It is the “measured” loop: every idle hour produces a reliability number, not a new list. If a mechanism’s prevented-steer count is zero on replay, it is suspect.
  Done when: after 48 h of idle-replay, the reliability scorecard shows per-mechanism numbers from replay data; at least one mechanism’s number moves.

Next question: Does the live probe for “done” need to run in the same session (in-line, adds latency) or can it be async with the reply blocked until it returns — and what is the user’s tolerance for that latency?
Next question: For the cross-machine probe, is JARVIS the only sibling, or should the mechanism be generic (any box with a Sampo ledger), and what is the trust boundary (does the sibling get to file tasks here, or only report)?
