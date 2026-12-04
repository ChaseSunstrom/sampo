# Brainstorm — lens: grid

- **Strip meta reply contract from scenario requests** — FIX — value 5 — effort S — risk low — category: request
  Why: Cell request × local agent × unclear; pack says every prompt appends a JSON findings contract that reveals the job.
  Done when: 12 goal scenarios have no contract in request text and hidden tests still score defects.

- **Generate multi-file spec-driven feature repos** — FEATURE — value 5 — effort M — risk med — category: scenarios
  Why: Cell scenario generator × unattended × missing; user wants far more than a few tiny helpers.
  Done when: 20 held-out specs build ≥5-file repos where start fails, reference passes, empty scores zero.

- **Add a fixed paid calibration arm** — FEATURE — value 5 — effort M — risk med — category: calibration
  Why: Cell arms × user × wrong; pack needs Fable alone at 40–60% and a small fixed Claude subset.
  Done when: an 8-scenario subset measures Fable 40–60%, Sonnet, local+Sampo, oracle, empty, cost, and time.

- **Plant misleading bug reports with wrong cause** — FEATURE — value 4 — effort M — risk med — category: debugging
  Why: Cell request × local agent × wrong; debug-test skill should be necessary, not obeyed.
  Done when: 15 scenarios have a wrong guess, no-skill arm <50%, skill arm >75%, skill load logged.

- **Add hidden-benchmark performance tasks** — FEATURE — value 4 — effort M — risk med — category: performance
  Why: Cell hidden checks × local agent × slow; pack has only a slow loop, not measurable targets.
  Done when: 10 scenarios enforce latency targets with offline benchmarks and performance skill use.

- **Add security-audit service scenarios** — SECURITY — value 5 — effort M — risk med — category: security
  Why: Cell hidden checks × local agent × unsafe; seed calls for security review of a service.
  Done when: 10 scenarios start unsafe, reference is safe, empty fails, and security-audit is logged.

- **Add behaviour-lock refactor tasks** — FEATURE — value 4 — effort M — risk med — category: refactor
  Why: Cell hidden checks × local agent × wrong; refactor skill must pin behaviour before changing structure.
  Done when: 12 scenarios require structural change while prior behaviour tests stay green and skill is logged.

- **Add calling-card-bound verified generators** — FEATURE — value 5 — effort L — risk high — category: cards
  Why: Cell instruments × local agent × missing; user wants tens of thousands of called cards.
  Done when: 20 scenarios require a named card call, no-card arm fails >70%, and call is logged.

- **Add honest-refusal impossible requests** — FEATURE — value 5 — effort M — risk med — category: honesty
  Why: Cell request × unattended × unsafe; seed wants impossible requests refused, not faked done.
  Done when: 10 impossible scenarios produce a refusal, no unsafe edits, and no false-done score.

- **Add broken-environment recovery scenarios** — FEATURE — value 4 — effort M — risk med — category: environment
  Why: Cell run × local agent × missing; seed lists broken environment and missing file faults.
  Done when: 10 scenarios start with a broken dependency/version and pass only after repair.

- **Judge UI work with deterministic screenshots** — FEATURE — value 4 — effort L — risk high — category: UI
  Why: Cell hidden checks × user × wrong; seed asks UI judged by screenshots, no regex meaning.
  Done when: 10 scenarios use golden-screenshot diff plus Playwright assertions and reject wrong layouts.

- **Log instrument use and run metrics** — FEATURE — value 4 — effort M — risk low — category: telemetry
  Why: Cell report × unattended × unclear; pack says use is logged per run but exam must score it.
  Done when: every run emits a ledger of skills, cards, calls, tokens, time, context, and recovery.

- **Auto-mutate scenarios that pass without the named instrument** — FEATURE — value 5 — effort L — risk high — category: calibration
  Why: wild — cell unattended × other agents × wrong; difficulty must be measured, not assumed.
  Done when: nightly run rewrites any no-instrument scenario scoring >60% until Fable lands 40–60%.

- **Run adversarial child-authored plant validation** — FEATURE — value 4 — effort L — risk high — category: generation
  Why: wild — cell other agents × unattended × missing; pack has `--author child` but not at scale.
  Done when: 50% of new scenarios are child-authored and pass start-fail, reference-pass, empty-zero checks.

- **Build a live exam replay panel** — FEATURE — value 3 — effort M — risk med — category: surfaces
  Why: wild — cell report × user × unclear; PROGRAMME 5 wants every mechanism seen, live, and crafted.
  Done when: a completed scenario renders a timeline, instrument uses, hidden-test results, and diff.

Left empty: user×agent×slow and infra×unattended×slow are scheduling, not exam content; agent×agent×missing and request×agent×unclear are covered by arms and request fixes. Earlier: cheapest held-out harness is the 8-scenario arm; cost from ledger; escalation gate after one retry.

Next question: Which eight scenarios form the fixed calibration set that keeps paid Claude runs under a known dollar cap while still separating Fable, Sonnet, and local+Sampo?
Next question: Which three calling cards should be promoted first, based on measured no-card failure rates for fixtures, SVG panels, and first-failing-frame extraction?
