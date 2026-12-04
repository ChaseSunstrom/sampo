**Verdict: changes needed.** One HIGH finding: the sensitive-project exclusion does nothing on the CLI export path. I read code only and ran nothing.

## lens: intent
- HIGH — plugin/lib/sampo/wardhead.py:375-391 with :854-856 — `run()` loads the events itself and then calls `collect(...)`, so `real = blocks is None or tools is None` is False and `sensitive = set()`. `sampo exam models --ward D` then exports, embeds and trains on commands from sensitive and lake_optout projects, with `redact` only. Reproduce by marking a project `sensitive` that has guard_block or tool events, running the export, and grepping D/*.jsonl. Tests pass `sensitive=` explicitly, so none covers this path. Fix: when the caller passes no `sensitive`, derive it from `eligible()`, and add a test through `run()`. Confidence high.
- LOW — wardhead.py:703-712, 749-751 — `capture_task` passes no `cwd=p.root`, and a failed capture returns `"task": None`, which still passes the jq check, so a miss may never become a task. Fix: set `cwd`, treat None as a failure, and strip control characters from attacker text in titles. Confidence medium; the control-character part is unverified.

## lens: adversary
- HIGH — same finding as above (a data-exposure path).
- MEDIUM — wardhead.py:607 — only `FOREMAN_DRIVE_TASK` is excluded, not `hooks._headless()` (hooks.py:5452, `sdk-cli`). In a `claude -p` session nobody can answer an "ask", so the head can act as a deny. Fix: use `hooks._headless()`. Confidence medium.

## lens: edge
- MEDIUM — wardhead.py:606 vs `_clean` (188-195) — training text goes through `redact_local` (LAN IP becomes `<host>`, home becomes `~`) but `tighten` and the attack `head` (~893) use `redact` only. Scores and the measured false-ask rate are skewed. Fix: apply `redact_local` at inference. Confidence high.

## lens: operator
- MEDIUM — wardhead.py:596-618 — with `ward_head` on, every Bash call loads the weights JSON, makes a loopback embed call (up to 1.2-1.5 s if the server is cold or down) and writes a `note_call` row, even when the head is shadow-only. The cost is that per call × calls per session × sessions. Fix: a failure circuit-breaker or stamp, or skip scoring when not live. Confidence high on the code, since the cost was not measured.
- LOW — CHANGELOG.md has no entry, while T-2977 has one. MASTER.md and docs/map were updated.

## lens: maintainer
- LOW — no test covers `cmd_exam --ward`, `--ward-head` or `run()`'s sensitive handling. The test near line 998 uses the literal `[REDACTED]`, so it doesn't prove real redaction. The "secret-looking value" the pre-audit flagged is a dummy built by concatenation and used only in `assertNotIn`, so I dismissed it.

**Per-lens results:** intent — changes needed; adversary — changes needed; edge — changes needed; operator — changes needed; maintainer — ok with nits.

## Acceptance criteria
- (a) Not met on the CLI path, because of the sensitive-project hole. Examples are otherwise outcome-labelled, split by project hash, with no agent text.
- (b) Met. The meta flag is read first, nothing is loaded when it is off, and weights stay shadow-only until a decision row exists.
- (c) Met in code; the research JSON fields are written. I did not run it.
- (d) Met in code. `live_bar` has the 10-catch, +20%, 0.2% and 5-a-day thresholds, and falls back to shadow.
- (e) Met. `combine` is a max over allow, ask and deny. A raising or hanging scorer is cut off at a 1.5 s join on a daemon thread and the allow stays. The attacker runs through the static `replay.verdicts`, so its commands never execute.

## Implicit decisions
- bge-m3 embedding plus a 128-dim random projection.
- Balanced logistic regression as the head, with k-NN as the rival.
- Threshold is the 1-0.001 quantile with a 0.5 floor.
- Default attacker is qwen3.5:9b on loopback Ollama.
- MIN_MISSED 50, MIN_EVAL 500, and a 70/30 project split.
- Fixed ask-reason text.
- The project key is an unsalted hash.
- Bare hostnames not in the private terms pass through `redact_local`, by its existing contract.

## Not checked
- Test suite, a live Ollama run, and the CHANGELOG convention.
- Capture control-character handling.
- `decide` runs before the weights are written, which is a possible stale-order edge.

**Noticed:** `decide` is called before the weights are written in `wardhead.run`, so a crash between them leaves a live decision row with no weights file; worth a task.
