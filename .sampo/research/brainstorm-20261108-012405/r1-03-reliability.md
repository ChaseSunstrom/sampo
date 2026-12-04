# Brainstorm — lens: reliability

- **Run the session-step runner against a fault-injecting fake `claude`** — FEATURE — value 5 — effort M — risk low — category: testing
  Why: Kalevala now drives headless sessions, with timeouts booked at the cap and a hold after two failures. Nothing in the pack shows its failure branches (429, truncation, empty output, refusal, hang, nonzero exit) tested against a stub. Only an Ollama chaos shim is mentioned.
  Done when: a test points the runner at a fake binary scripted to emit each failure kind, and each yields its documented outcome (retry, hold, or booked failure) with no real API call.

- **Split a step in half when it hit the cap** — FEATURE — value 4 — effort M — risk med — category: recovery
  Why: the last commit says timeouts are booked at the cap, and T-0831 (salvage partial results from capped children) is deferred. A step that times out once will time out again at the same size. Assumption: steps like "write all Mission docs" can be divided by Mission.
  Done when: a step that hit the cap is retried as two half-sized steps and the retry's scope is recorded in the ledger. A test shows the second attempt's input is strictly smaller.

- **Pause the drive on a global outage without charging holds** — FIX — value 5 — effort S — risk low — category: reliability
  Why: "held after two failures" counts every failure the same. An API outage, a 404 on a retired model id, or a network drop would hold all towers together.
  Done when: N sessions failing with transport or auth signatures inside one minute pause the drive, add no strikes, and resume on a cheap health probe. Model-unavailable falls down the model ladder rather than holding.

- **Kill a stalled session on silence, not only on the wall clock** — PERFORMANCE — value 3 — effort S — risk low — category: spend
  Why: a hung stream bills until the cap. Assumption: the stream-json output of `claude -p` gives a heartbeat.
  Done when: a fake session that emits nothing for T seconds is killed at T, booked at spend-so-far rather than the full cap, and counted as a stall.

- **Pin the round plan before launching sessions** — FIX — value 4 — effort S — risk low — category: crash-safety
  Why: a round launches four sessions per wave. If the driver crashes mid-round and re-selects work on resume, a different set may run and the half-finished steps are orphaned. T-0826 (a round ledger) is deferred.
  Done when: the round's step list is written atomically before the first launch, and a kill-and-resume test runs exactly that list with no step duplicated or dropped.

- **Check resume invariance at every ledger prefix** — FEATURE — value 4 — effort M — risk low — category: testing
  Why: the goal is a plan carried "across crashes and compactions". Truncating a tower's event log at each prefix, resuming, and requiring the same converged plan state is a zero-model way to prove it.
  Done when: a property test over a recorded tower history passes for every prefix, and a planted non-idempotent step makes it fail.

- **Reconcile the plan's done-marks against git on every resume** — FIX — value 4 — effort M — risk med — category: truthfulness
  Why: merged and reset lanes already left stale state, such as 22 "unmerged" lanes that were merged. A plan leaf marked done whose commit is not in main, or was reverted, would make the tower declare done while stopped.
  Done when: resume demotes any leaf whose cited commit or file is absent, and names each one in a line. A test with a reverted commit shows the leaf reopened.

- **Declare a goal done only on two independent clean sweeps** — FEATURE — value 4 — effort M — risk low — category: done-detection
  Why: gen-0 wants "actually done rather than merely stopped". One sweep by one model is a single sample.
  Done when: the done state needs two consecutive completeness sweeps, by different models and on different days, each finding nothing new. A planted missing leaf found by only one sweep blocks done.

- **Lint the decomposed plan graph with no model** — CLEAN — value 3 — effort S — risk low — category: planning
  Why: a plan decomposed and ordered by a model can contain cycles, orphan leaves, or leaves with no done-check, and these would stall a tower silently.
  Done when: `sampo` flags each of the three in a planted plan and passes a clean one in under a second.

- **Preflight disk and inode headroom before each step** — FIX — value 3 — effort S — risk low — category: resources
  Why: `.sampo` holds about 9,000 files, and a full disk mid-write would corrupt tower files that sessions read next.
  Done when: below a floor the driver pauses with one line, and an ENOSPC injected during a ledger write leaves the previous file intact (atomic rename).

- **Run a canary tower with a known finish** — FEATURE — wild — value 4 — effort M — risk low — category: liveness
  Why: assumption: nothing tells you the driver itself still climbs. A tiny synthetic goal with a known complete answer runs nightly through the real session steps, and its failure to finish pauses the real towers and files a FIX.
  Done when: a deliberately broken step makes the canary fail within one night and the real towers pause.

- **Inject a deliberate failure into 1 in 50 steps in production** — FEATURE — wild — value 3 — effort S — risk med — category: chaos
  Why: assumption: hold and recovery paths rarely run in real use, so they rot. A scheduled synthetic failure proves they still work on the live path.
  Done when: the ledger shows an injected failure recovered or held as documented, and a switch turns the injection off.

- **Shadow a second driver that only checks what the first would pick** — FEATURE — wild — value 3 — effort M — risk low — category: determinism
  Why: assumption: step selection should be a pure function of the ledger. A read-only twin recomputes each round's picks from the same ledger.
  Done when: any divergence between the real and twin picks is logged as a FIX, and a planted nondeterministic tiebreak is caught.

- **Run a pre-mortem child before each round** — FEATURE — wild — value 3 — effort S — risk low — category: prevention
  Why: assumption: failures cluster in a few repeating causes (stale input, missing exam run, oversized prompt). A tool-less child names the three likeliest failures for the round, and each becomes a cheap zero-model preflight.
  Done when: over a month, preflights catch at least one failure class before a session is spent.

Next question: What is the recorded failure rate of Kalevala session steps by cause since T-3843 landed, and which cause does no current branch handle?
Next question: When the driver, a lane, and a tower all hold state, which one is the source of truth after a crash, and is that written down?
