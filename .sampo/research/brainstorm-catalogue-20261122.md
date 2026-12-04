# Brainstorm catalogue 2026-11-22 (T-6003)

Source: brainstorm-20261122-113651, 536 distinct ideas (rounds 1-4, deepened, cross-bred), clustered into 42 capabilities. Every idea sits in exactly one cluster below (coverage checked: 536 of 536, no duplicates, none dropped).

Counts: 42 clusters; grounding built 14, partial 27, new 1; marks build 12, skip 30 (recounted from the ranked table and the cluster sections, which agree).

Checks: the build rows' task ids are taken from the ranked table and each must exist in the task store (sampo task show; a row whose target is done or blocked names its follow-up instead); the rows whose target is done or blocked (T-5707, T-5514, T-5731, T-5881) name an open follow-up instead (T-7438, T-7439, T-7440, T-7436); the 536 idea numbers in the cluster bullets must be unique and match the per-cluster Ideas counts. Adversary trace: the idea titles are model output, so they are untrusted text. They reach agent prompts in three places: `sampo recall` indexes the first 20,000 characters of this note (recall.py MAX_READ) and hands its excerpts to briefs and Related sections, labelled as data and not instructions; the cluster bullets below copy idea titles verbatim; and earlier brainstorms' ideas.md files feed new brainstorm prompts (ideas.py --seen, loop.seen). Nothing here is executed, and no title is used as a path, command or grant. The briefs filed from this slate (T-6008, T-6009, T-6010, T-7436, T-7438 to T-7440) carry the cluster letter, grounding notes and a MUST or DONE-WHEN, not idea titles; this was checked by reading their Raw requests.

Method: each cluster's near-task ids were read with sampo task show (or the archive slug for archived ones), then MASTER.md and docs/map, then plugin/lib searched with three phrasings. A 'new' mark needs a canary (a built neighbour the same search does find) and a second-way spot-check; two gaps were checked a second way (R1 by the timer unit and the recover callers, S1 by the cgroup files of the session scope) and one first-pass 'new' (OTel export, cluster X1) flipped to built on the second way.

Scoring: value 1-5 (5 = large compounding gain in cost, speed or fewer steers), effort S/M/L, risk low/med/high. Build marks come before skip marks, and the build marks are in value order; the skip rows follow the scoring pass. A "-" effort or risk means not scored: the cluster is built with nothing left to build (value 1). A built cluster with a residual gap (H1, C1) is still scored.

Finding: most of the brainstorm is already in the code or the queue. The build slate is therefore five folds into planned or active tasks (L1 into T-5770, P1 into T-5934, Q1 into T-5890, C3 into T-5768, A1 into T-5704), seven briefs (R1, S1 and G2 from 2026-11-22 as T-6008, T-6009 and T-6010; C2, V1, Q4 and U3 filed 2026-11-27 as T-7440, T-7438, T-7439 and T-7436, because their folded targets are done or blocked), and no brief for the 30 skip marks.


## Ranked summary

| Rank | Id | Capability | Lens | Grounding | Value | Effort | Risk | Mark | Action |
|---|---|---|---|---|---|---|---|---|---|
| 1 | L1 | Local-model offload and cheapest-model routing | cost | partial | 5 | M | med | build | folded into T-5770 (logged) |
| 2 | P1 | Pipeline overlap, pre-warm and speculative starts | speed | partial | 5 | L | med | build | folded into T-5934 (logged) |
| 3 | C2 | Cost telemetry: rework causes, per-lane tokens, turn waste | cost | partial | 4 | S | low | build | filed T-7440 (followup; target T-5731 is blocked) |
| 4 | Q1 | Plan gate: preflight, prefill, one-call planning | steers | partial | 4 | S | low | build | folded into T-5890 (logged) |
| 5 | C3 | Cost enforcement: token contracts, rework allowance, spawn caps | cost | partial | 4 | M | low | build | folded into T-5768 (logged) |
| 6 | A1 | Accept without lead prose: typed verdict, exception sheet, close fields | steers | partial | 4 | M | low | build | folded into T-5704 (logged) |
| 7 | R1 | Reboot and crash recovery without a session | speed | partial | 4 | M | med | build | filed T-6008 (FEATURE) |
| 8 | V1 | Review rounds: delta, fix ledger, pre-checks, fewer rounds | cost | partial | 3 | S | low | build | filed T-7438 (followup; target T-5707 is done) |
| 9 | U3 | Hook latency: indexed state, bounded advisory hooks | speed | partial | 3 | S | low | build | filed T-7436 (followup; target T-5881 is blocked) |
| 10 | Q4 | First-try metrics: per-lane score, rework budget, oracle | steers | partial | 3 | M | low | build | filed T-7439 (followup; target T-5514 is done) |
| 11 | S1 | User-session protection: memory ceiling and OOM priority | safety | partial | 3 | M | med | build | filed T-6009 (FEATURE; the test-worker cap is T-6926) |
| 12 | G2 | Zero-config detection and nested/monorepo scoping | generality | partial | 3 | M | low | build | filed T-6010 (FEATURE) |
| 13 | Q3 | User words become the action: zero-command asks | steers | partial | 4 | L | med | skip | none |
| 14 | D2 | Exception-only lead: digest, interpreter, strip lead tools | steers | partial | 4 | L | high | skip | none |
| 15 | B1 | 10x proof rig and shadow benchmarks | cost | partial | 3 | M | low | skip | none |
| 16 | M2 | Shadow land and virtual trunk | speed | partial | 3 | L | high | skip | none |
| 17 | G1 | Gate scope and evidence cache | speed | partial | 2 | M | med | skip | none |
| 18 | H1 | Hot-file conflicts: leases, owners, plan-time risk | speed | built | 2 | M | med | skip | none |
| 19 | V2 | Review context and finding economics | cost | partial | 2 | M | med | skip | none |
| 20 | C1 | Token diet and prompt-cache hygiene | cost | built | 2 | M | med | skip | none |
| 21 | U2 | Guard parsing and verdict cache | speed | partial | 2 | M | med | skip | none |
| 22 | B2 | Builder output discipline: patch-only, codemod, self-review | cost | partial | 2 | M | med | skip | none |
| 23 | M1 | Merge oracle: dry-merge, conflict-debris refusal, atomic apply | speed | built | 1 | - | - | skip | none |
| 24 | F1 | Flake and red classification, blame rules | speed | built | 1 | - | - | skip | none |
| 25 | R2 | Lane resume and parked-lane lifecycle | speed | built | 1 | - | - | skip | none |
| 26 | Q2 | Builder brief and lane contract compile | steers | built | 1 | - | - | skip | none |
| 27 | D1 | Lead chores become commands and cards | steers | built | 1 | - | - | skip | none |
| 28 | S3 | Hermetic lanes, build cache isolation, disk | speed | built | 1 | - | - | skip | none |
| 29 | S5 | Every rejection becomes a standing pre-check | steers | built | 1 | - | - | skip | none |
| 30 | S2 | Tool sandboxing and resource ceilings | safety | partial | 2 | M | med | skip | none |
| 31 | T1 | Trust boundaries and provenance | safety | partial | 2 | M | med | skip | none |
| 32 | U1 | Guard denials return the fix | safety | partial | 2 | M | high | skip | none |
| 33 | T2 | Natural-language grants and policy manifests | safety | partial | 1 | M | high | skip | none |
| 34 | S4 | Silent-failure canaries, chaos, SLOs | safety | built | 1 | - | - | skip | none |
| 35 | G5 | Generality exam and conformance | generality | partial | 2 | M | low | skip | none |
| 36 | G4 | VCS, OS and remote portability | generality | partial | 2 | L | med | skip | none |
| 37 | G3 | Harness neutrality | generality | built | 1 | - | - | skip | none |
| 38 | X1 | Platform surface: API, telemetry, console, voice | other | partial | 2 | L | med | skip | none |
| 39 | W1 | Wild moonshots: markets, organisms, flight recorders | other | new | 1 | L | high | skip | none |
| 40 | X2 | Event ledger as spine, typed events | other | built | 1 | - | - | skip | none |
| 41 | E1 | Self-improvement with eval gates | other | built | 1 | - | - | skip | none |
| 42 | Z1 | Docs and shipped-surface conformance | other | built | 1 | - | - | skip | none |

## Clusters

### 1. L1 - Local-model offload and cheapest-model routing

- Lens: cost. Ideas: 24. Grounding: PARTIAL. Value 5, effort M, risk med. Mark: BUILD (Cost is the user's first lever and the lens found 0 of ~120 lanes ran local; the gap is the certification matrix beyond the pilot's low-risk lens.). Action: folded into T-5770 (logged).
- Grounding evidence: Built: model router that probes down a tier (T-2353), escalation by recorded outcome (T-2739), local builder for S tasks only (lanes.py builder_brief, T-5884), local card authoring (T-4838), local foresight (T-4662, sampo ahead), sampo localruns scoring (T-5017). Missing: sampo audit run has no local path (auditrun.py: model defaults to the depth map's haiku/sonnet, no 'local'); no per-stack gate certification matrix. Queued: T-5770 (local-first review chores, 85% agreement bar), T-5859 (local-model conflict resolution), T-2886 (local model bench). Local models run on the separate model host only (standing hold on running them on this machine).
- Ideas:
  - #16 Let a free local model draft the whole lane; Claude reviews only the diff
  - #20 Always retry one tier cheaper (near T-3855)
  - #47 Duel local-model reviewers and let Claude arbitrate only disagreement
  - #90 Ship a model-tier router with a per-gate acceptance table
  - #110 Reuse the free JARVIS local models as a “cache layer” for all deterministic checks, so Claude is only called for judgment
  - #123 Run every stage on the local model and Claude, file the gaps (near T-2994)
  - #174 Run a "reviewer duel" where two local models compete to find the most critical flaw
  - #223 Reuse the free JARVIS local models as the whole deterministic-check cache layer
  - #256 Route the 92 cards through the local model by default (near T-4838)
  - #271 Adjudicate only reviewer disagreements
  - #276 Distill Claude findings into local reviewer rules (near T-2994)
  - #278 Gate Claude review on calibrated local confidence (near T-2344)
  - #283 Generate a local-model question set before model review (near T-4185)
  - #351 Use local models as syntax and schema compilers, not as reviewers (near T-4837)
  - #369 wild — Let a local model shadow every Claude chore with a typed failure receipt
  - #464 Escalate by calibration, not fixed model tier (near T-2739)
  - #473 Make local-model roles earn capability tokens (near T-4210)
  - #485 Let a local proof-search planner run before any Claude call
  - #490 Anchor every model claim to a local witness chain (near T-4837)
  - #498 Route each gate to the cheapest model that passes its bar (near T-2353)
  - #510 Make one-shot the default with typed confidence (near T-4837)
  - #511 Certify which gates local models can pass per stack
  - #516 Preflight predicted cost with a local model (near T-2912)
  - #535 Draft lanes locally and review only the diff (near T-4662)

### 2. P1 - Pipeline overlap, pre-warm and speculative starts

- Lens: speed. Ideas: 11. Grounding: PARTIAL. Value 5, effort L, risk med. Mark: BUILD (Speed lever with the largest remaining wall-clock; overlap itself is T-5934, pre-warm is the unclaimed half.). Action: folded into T-5934 (logged).
- Grounding evidence: Built: idle drafting of the top queued S task (draft.py, T-1062; T-2407 draft ahead), budgeted night work (night.py, T-0236), express lanes lead a train (train.py T-5023/T-5932), pipeline fixes train first (T-5735), live mode lands with no front gate (T-5444, docs/map/files-lib-6.md:37), warm cargo crates kept in lane cleanup (lanes.py:8286). Missing: pre-warming the next train's dependency build and test cache while the current gate runs; a warm builder slot pool. Queued: T-5934 (stacked live trains overlap their gates), T-5084 (livegate), T-5495 and T-5840 (event-driven lane).
- Ideas:
  - #11 Pre-warm the next train before the current one ends
  - #149 Speculative warm-pool: keep 4 builder slots always hot, never cold-start
  - #150 Pipeline overlap: start the next train's gate while the current train merges
  - #155 wild — Speculative whole-lane: launch the builder before the plan gate confirms
  - #158 Pre-warm the next train's test dependencies while the current gate runs
  - #215 Idle-time work orchestrator (near T-0730)
  - #246 Overlap gate and next-train pre-warm
  - #250 Idle-time lane filling: schedule parked/resumable lanes into gate and review waits
  - #251 wild — Speculative whole-lane with two-phase shadow-merge
  - #370 Make ask-to-builder a 60-second first byte (near T-5368)
  - #380 Start speculative builders on draft plans with two-phase apply

### 3. C2 - Cost telemetry: rework causes, per-lane tokens, turn waste

- Lens: cost. Ideas: 17. Grounding: PARTIAL. Value 4, effort S, risk low. Mark: BUILD (Almost everything exists; the cause tag is the missing join and T-5731 already owns the ledger it belongs in.). Action: filed T-7440 (followup), because its target T-5731 is blocked and the cause tag has no open work.
- Grounding evidence: Built: cost.py (spend by feature, retry tax T-1824, forecast T-0973, context share by source T-4704, call origin T-5613), sampo cost --per-lane split lead/builder/reviewer/fixer (T-5950), measure review-cost (T-5843), lane stage times (T-5839), scorecard tokens per closed task (T-3845), targets (T-5973). Missing: lane-level rework tokens tagged by cause (flake park, conflict park, plan-gate retry, guard false refusal, land restart). Queued: T-5731 (turn-cost ledger by cause), T-5716 (gate ledger), T-5736 (cpu per lane).
- Ideas:
  - #24 Track rework-tokens, not just total tokens (near T-3699)
  - #25 Time-travel a finished run to show the dollars over-spent
  - #42 Publish a per-lane token receipt for builder, review, and land (near T-5839)
  - #144 Show the metabolism: tokens in, code out, waste (near T-4704)
  - #167 wild — Charge every lead turn a live price on the Board
  - #210 Per-stage cost ledger with live burn dashboard
  - #218 wild — Ambient "cost lamp" in the statusline
  - #234 Make the lead’s most expensive chore *measured* before any optimization targets it
  - #254 Instrument the token ledger before you optimize (near T-1323)
  - #257 Track rework-tokens as a first-class cost, not total
  - #294 Meter rework-tokens, not just total-tokens, per lane
  - #333 Instrument every turn as a queryable cost/token trace (near T-4816)
  - #486 Keep a value ledger from user ask to landed outcome (near T-0616)
  - #508 Replace prose reports with a typed cost event bus
  - #513 Charge rework tokens to causes
  - #519 Token fossil replay for expensive runs (near T-2753)
  - #536 Time-travel rework spend with cheaper retries

### 4. Q1 - Plan gate: preflight, prefill, one-call planning

- Lens: steers. Ideas: 13. Grounding: PARTIAL. Value 4, effort S, risk low. Mark: BUILD (3-4 refused plan-gate rounds per M plan is the lead's costliest re-read loop; T-5890 is already in flight.). Action: folded into T-5890 (logged).
- Grounding evidence: Built: core.plan_gaps/plan_skeleton/plan_autofill (core.py:6904/7017/6507), all gaps named at once with the skeleton (cli.py:5069-5400, T-5728), refusals logged (T-5887), sampo kickoff dry-run (T-3291), smith repairs and answers Undo lines (T-3016, T-4507, T-4282). Active: T-5890 (planning an M task in one call: fill mechanical gaps, cold rival read inside lane brief). Planned or captured: T-5798 (option miscount), T-5714 (plan gate reads process tier), T-4444.
- Ideas:
  - #6 Make plan-gate one-shot with schema validation
  - #14 Pre-flight the plan-gate so the first submission passes
  - #26 Patch plan-gate refusals before they reach the lead (near T-4507)
  - #50 Validate plan-gate fields with a schema before any model gate
  - #51 Return a machine-applied fix patch with every refusal (near T-4758)
  - #175 Title: Pre-validate Plan Gates with a Local LLM Linter
  - #183 Title: Plan-Gate Schema Validation (near T-4282)
  - #220 Pre-flight the plan-gate locally before any model gate (near T-4388)
  - #263 Prefill plan-gate evidence before the model gate (near T-4507)
  - #292 Hand the plan author a filled template from the last accepted plan
  - #298 Hide the submit action until the pre-check is green
  - #383 Turn plan-gate retries into a pre-filled evidence contract (near T-0680)
  - #495 Score plans against the gate's refusal classes before any model sees them

### 5. C3 - Cost enforcement: token contracts, rework allowance, spawn caps

- Lens: cost. Ideas: 10. Grounding: PARTIAL. Value 4, effort M, risk low. Mark: BUILD (Existing caps are per command and per day; a per-lane rework allowance makes 'rework tokens' a hard number.). Action: folded into T-5768 (logged).
- Grounding evidence: Built: budget caps that halve past 80% weekly usage (budget.py, T-0227), contract.py run bounds (T-1158), per-task cost_cap (core.py:6456, T-1083/T-1127), spawn chokepoint fills model by agent type (T-5837, done). Missing: a per-brief contract of allowed models plus a rework allowance that the launcher defers or refuses on; no burn-rate anomaly guardian (budget.py has two 'burn rate' mentions, no detector). Queued: T-5768 (one spawn chokepoint), T-5838 (headless builders read the spawn table), T-5947 (cut token spend by role), T-5707 (pilot fix round at most 2).
- Ideas:
  - #97 Add a per-call cost meter with a hard budget and load-shedder
  - #154 Type every spawn at the chokepoint with a model + maxTurns + token cap (near T-5837)
  - #161 Make "10x" a hard number with a worst-case bound, metered per task
  - #211 Token-budget-aware scheduler with per-lane caps
  - #243 Cost as a Spendable Budget with Card Dividend
  - #261 wild — The "boring" worst-case bound: a per-run cost ceiling that halts, not stalls
  - #335 Add an adaptive cost guardian that detects burn-rate anomalies
  - #393 Start each lead run with a hands-off budget that revokes tools when spent
  - #412 Budget round trips, not just tokens (near T-4210)
  - #507 Bind every brief to a token contract before launch (near T-0708)

### 6. A1 - Accept without lead prose: typed verdict, exception sheet, close fields

- Lens: steers. Ideas: 14. Grounding: PARTIAL. Value 4, effort M, risk low. Mark: BUILD (Every accept the lead still writes by hand is a lead turn; risk-scaled depth removes the routine ones.). Action: folded into T-5704 (logged).
- Grounding evidence: Built: lane pilot reviews headless and accepts with no lead turn (lanepilot.py, T-5706/T-5708, pilotsig.py), sampo lane accept records audits and names close-field gaps in one call (T-3922), depth-map lens selection (auditrun.py:112, T-5842), close from the green post-merge suite (T-5368), close-fields trailer (T-5818). Missing: audit-free clean accepts by standing exception checks (the pilot still runs one reviewer per lens); a lead-driven path still takes prose --audit arguments. Queued: T-5704 (process cost scales with risk), T-5767 (risk-scaled review depth), T-5840 (live lane flow), T-5954 (task audit --from-review).
- Ideas:
  - #7 Generate accept audits from typed events
  - #17 Route the five accept audits to local and collapse them to one verdict
  - #23 Validate close fields deterministically before submission
  - #27 Let the lead sign accept, not write audit prose
  - #52 Generate close fields from lane evidence, not prose (near T-3922)
  - #153 Batch all ready accepts into one headless pass, not per-lane (near T-3294)
  - #162 Compile the five accept audits into one deterministic verdict script
  - #219 Replace the 5 prose accept-audits with one typed verdict + machine patch
  - #247 One deterministic accept verdict, not five audit texts
  - #264 Reduce accept to an exception sheet
  - #295 Generate close fields from typed lane events so a typo is impossible
  - #384 Make clean accepts audit-free with standing exception checks
  - #468 Make done a machine certificate (wild)
  - #534 Collapse accept audits into one local typed verdict

### 7. R1 - Reboot and crash recovery without a session

- Lens: speed. Ideas: 12. Grounding: PARTIAL. Value 4, effort M, risk med. Mark: BUILD (Two reboots killed a land and 19 builders in one day; an unattended safe-subset recover removes hours of lead-dependent downtime.). Action: filed T-6008 (FEATURE).
- Grounding evidence: Built: closer drains merged-and-open leftovers on a land restart (T-5873), express/ordinary train fill (T-5932), running-jobs journal and sampo recover restart jobs, abort half merges, drop old-boot leases (recover.py, T-3928), sampo safe (T-3926), resume brief (T-5684), cause named before relaunch (T-5903). Gap: T-3928's own non-goal says recover is run by the session, unasked; the hourly systemd tick unit (foreman-tick) runs fm night --tick, which never calls recover, so after a reboot with no session open the land and lanes stay down until someone starts a session (checked: unit ExecStart, night.py has no recover reference, the only caller of recover() is cmd_recover at recover.py:860, and hooks.py:1251 calls recover.note, a report only). Related: T-0798 deferred (blackstart cluster, waited on an incident), T-2354 (session-driven recovery by cause, needs a running session).
- Ideas:
  - #8 Make land restart-safe with a durable close queue (near T-5932)
  - #33 Recover rebooted lanes from durable launch receipts (near T-3922)
  - #69 Journal land closes and worktree leases for reboot replay
  - #195 Wild — A "blackstart" protocol that recovers the entire pipeline from zero, with no human intervention
  - #244 Crash-Resumable Blackstart: Durable Ledger as the Spine
  - #248 Reboot-safe close: journal closes + worktree leases, replay on start
  - #363 Journal close before land can restart or apply (near T-5873)
  - #376 Decouple close and worktree reclamation from the land transaction (near T-5873)
  - #379 Make reboot a no-op with a persistent supervisor
  - #387 Run a process supervisor that owns builder relaunch after reboot
  - #501 Make reboot restore lanes and the land with no lead relaunch (near T-5932)
  - #520 Blackstart every process from the durable ledger (near T-0051)

### 8. V1 - Review rounds: delta, fix ledger, pre-checks, fewer rounds

- Lens: cost. Ideas: 27. Grounding: PARTIAL. Value 3, effort S, risk low. Mark: BUILD (Delta wording exists for the lead; feeding the same range and prior findings to the headless re-review is the small missing step.). Action: filed T-7438 (followup), because its target T-5707 is done and the delta-only second round is still open.
- Grounding evidence: Built: audit prep --base/--note/--split/--rehearse (cli.py audit parser; T-5972 one round, builders self-review), lane say delta prints the reviewer request with the commit range since the last round (T-5953), briefs by reference under 8k (T-5964), pre-audit script (T-0068), audit ahead (T-3276), review-cost metering (T-5843), reply tripwire (T-3949). Missing: sampo audit run has no delta input (no prior findings or since-tip in auditrun.py); minimal patch proposals from reviewers. Queued: T-5707 (pilot fix round, re-review only the lenses with findings, at most 2), T-5514 (fewer review fix rounds).
- Ideas:
  - #38 Require a machine-checkable readiness receipt before any review
  - #40 Turn the second review into a delta review over a fix ledger (near T-5605)
  - #41 Run deterministic pre-review reds before any model review (near T-0068)
  - #43 Let reviewers emit minimal patch proposals, not only findings
  - #44 Race review rounds against a frozen trunk snapshot
  - #57 Run a reviewer-shadow self-audit before sending to review (near T-3276)
  - #107 Replace “reviewer rounds” with a single adversarial verifier model that emits a typed verdict and a patch
  - #169 Run a "shadow reviewer" that pre-writes the fix patch from a frozen trunk snapshot
  - #170 Gate review on a "delta diff" against the last accepted state, not the full lane
  - #172 Make the reviewer’s verdict a typed event, not prose, with a mandatory "confidence" field
  - #173 Run a "reviewer shadow" on a frozen trunk snapshot to pre-compute the merge conflict
  - #177 Title: Speculative Review Patch
  - #182 Title: Wild — The "Zero-Turn" Reviewer
  - #279 Run security review as a parallel verdict lane
  - #280 Run post-land review rounds as paid-down debt
  - #284 Predict builder fix diffs and cache the next review (near T-0683)
  - #297 Skip the second review when the fix re-verifies green (near T-0705)
  - #374 Stream review findings to builders before they return (near T-3949)
  - #389 Gate review rounds on a typed fix ledger, not lead hand relaunch
  - #395 Make each review round a discount contract (near T-3265)
  - #398 Issue per-lane review discount certificates
  - #401 Checkpoint timed-out review rounds (near T-3265)
  - #403 Collapse multi-round reviews into one receipt (near T-1547)
  - #405 Forbid reviewer follow-up questions (near T-5842)
  - #406 Convert every second model round into a precheck (near T-1546)
  - #409 Require security evidence before review, not after (near T-4686)
  - #497 Make the second stage a local model that returns a patch, not a complaint list (near T-4206)

### 9. U3 - Hook latency: indexed state, bounded advisory hooks

- Lens: speed. Ideas: 8. Grounding: PARTIAL. Value 3, effort S, risk low. Mark: BUILD (Every tool call pays it; T-5881 owns the stat-walk cut, the priority order for skipped notes is the addition.). Action: filed T-7436 (followup), because its target T-5881 is blocked; the skip-order observable (refusal and plan gate still print under a short budget) is the brief.
- Grounding evidence: Built: guard state from an index (T-5875), fast active scan (T-2031), one deadline per PreToolUse hook (T-5076), latency SLO in doctor and bench_hooks (T-1140), lean ratchet (T-2281). Queued: T-5881 (each call still stats ~3,500 brief files; 318 slow hooks today), T-5730 (hooks time out under load), T-5949 (hook notes capped). Missing only: skipping optional advisory notes first when the budget is short (73 timeouts skipped the card note).
- Ideas:
  - #4 Serve guard state from a brief index (near T-5875)
  - #67 Bound advisory hook latency and allow safe skipping
  - #157 Cut the state-folder stat walk from 3,500 files to an indexed manifest
  - #245 Index the state folder; kill the 3,500-file stat walk
  - #249 Bound advisory hooks; let safe ones skip under load
  - #258 Diet the hook state walk: index 3,500 brief files, not stat them
  - #480 Batch all hook state notes into one local inference pass
  - #526 Cut hook state scans to incremental indexes

### 10. Q4 - First-try metrics: per-lane score, rework budget, oracle

- Lens: steers. Ideas: 10. Grounding: PARTIAL. Value 3, effort M, risk low. Mark: BUILD (Measures steers and rework in one number the scheduler can act on.). Action: filed T-7439 (followup), because its target T-5514 is done and the per-lane first-try score is still open.
- Grounding evidence: Built: first-finish and held rates per type and tier (outcomes.py, T-0616/T-0641), retry tax (T-1824), scorecard measures (scorecard.py, T-3845), predict_minutes/predict_attempts task fields (cli.py:1190), rework_rounds counted per audit prep tip (T-5972), stage times (T-5839). Missing: one first-try number per lane at accept; a scheduler-enforced rework budget; a predicted fix-round before the builder returns. Queued: T-5514 (measure fix-round rate and finding classes, brief checklist, weekly scorecard row), T-5707 (two-round cap).
- Ideas:
  - #46 Build a one-shot landing oracle before builder submit
  - #60 Gate releases on first-try replay with no history (near T-0697)
  - #180 Title: Wild — The "First Try" Oracle (near T-0697)
  - #212 First-try rate as a first-class metric (near T-3484)
  - #259 wild — The "first-try" oracle: predict the fix-round before the builder submits
  - #291 Fix the headless first-edit: golden-path conformance for the apply path
  - #414 Warm first-try prechecks during idle, not after submit
  - #416 Wild: add a first-try-only mode that parks, not retries
  - #496 Give every lane a hard rework budget the scheduler enforces
  - #503 Ship one number: the per-lane one-shot score (near T-3500)

### 11. S1 - User-session protection: memory ceiling and OOM priority

- Lens: safety. Ideas: 12. Grounding: PARTIAL. Value 3, effort M, risk med. Mark: BUILD (A runaway test or 100 agents can starve the desktop through memory, which the CPU idle work does not cover; kernel OOM then picks the user's programs.). Action: filed T-6009 (FEATURE).
- Grounding evidence: Built: cgroup CPU measurement and idle priority for the session scope (cpu.py, T-3592/T-4988/T-4989), lane launch holds under 512 MB MemAvailable or load (core.py:1388, host_strain at 1578), kill-safety (killsafe.py, T-5900), orphan sweeps (T-1044, T-3540), landlock and bwrap tiers (sandbox.py, landlock.py). Built since the first grounding: the per-class test-worker memory cap and oom_score_adj 500 for test workers (T-6926, run.py:2779, test_run_memcap.py). Missing: nothing sets memory.high or oom_score_adj on the session scope or on the other Sampo processes (grep finds oom_score_adj only in the T-6926 worker path); second way: the session scope's cgroup.controllers lists cpu memory pids and the scope has memory.high and memory.max files, so it is writable. T-5447 recorded 63 queued check workers holding 2.6 GB. I/O weight is not delegated (no io controller), so ionice only.
- Ideas:
  - #74 Put unattended Sampo work in its own resource domain
  - #75 Treat user-session health as a live tripwire
  - #194 Wild — Give every user-session health metric a live tripwire that pauses heavy work before it breaks the session
  - #303 Protect the user session as an OS-level cgroup target
  - #304 Run a user-session canary as a first-class protected target
  - #312 Shield the session while the user is working (near T-5562)
  - #419 Protect the user session with an activity-aware QoS slice
  - #422 Reap Sampo orphans before they hold user resources
  - #425 Issue session-immunity certificates for unattended tools
  - #426 Reserve GPU and interactive I/O for the user
  - #428 Treat the user session as a paid tenant with a visible SLA
  - #429 Add a time-machine panic key for safe resource state

### 12. G2 - Zero-config detection and nested/monorepo scoping

- Lens: generality. Ideas: 16. Grounding: PARTIAL. Value 3, effort M, risk low. Mark: BUILD (A nested package.json or Cargo.toml gets no verify command, so a new monorepo starts with no gate.). Action: filed T-6010 (FEATURE).
- Grounding evidence: Built: test and lint command detection from root manifests (map.py:35-70: pytest, npm run, cargo test, go test, make), repo shape (shape.py), stack cards from installed toolchains (T-2371), adopt an existing repo (T-0444), per-repo verification scope (T-4377), demo and birth protocol (T-0870, sampo demo). Missing: map.py checks exact tracked paths ('package.json' in names, 'Cargo.toml' in names, 'go.mod' in names, Makefile at the root), so a nested web/package.json or crates/x/Cargo.toml yields no verify command; docs.py:164 (cli_names) states 'Root manifests only (a monorepo's nested packages are not read)'. T-2600 only teaches the dependency reader about path crates. No task mentions monorepo or nested package detection (title search over open, done and archived).
- Ideas:
  - #79 Detect repo verification and scope from zero config
  - #80 Handle monorepo and nested-repo scoping automatically
  - #84 Generate stack-specific checker cards from installed toolchains (near T-2371)
  - #86 Build a portable repo-map cache keyed by commit and toolchain
  - #147 Run a 10-minute birth protocol for every new repo (near T-0870)
  - #196 Ship a zero-config "bootstrap probe" that auto-discovers stack, verify, and guard policy for any repo
  - #201 Auto-detect and respect monorepo/nested-repo boundaries
  - #203 wild — "Repo DNA" fingerprint: auto-generate a project identity for guard and cache keys
  - #216 Per-repo verification scope detection (near T-4377)
  - #253 wild — "Birth protocol": warm a new repo/first lane in ~10 min, no cold-start tax
  - #317 Model the verify graph as a DAG, not a single command string
  - #319 Define the zero-config degradation path for repos Sampo cannot detect
  - #325 Combine sensitivity, artifact, verify, and structure into one cold-start compatibility matrix
  - #430 Probe any repo into a signed contract with a visible capability manifest
  - #432 Gate only the affected scope in monorepos and polyglots
  - #437 Wrap ecosystem-native tools as data, not code

### 13. Q3 - User words become the action: zero-command asks

- Lens: steers. Ideas: 17. Grounding: PARTIAL. Value 4, effort L, risk med. Mark: SKIP (Owned end to end by the queued L task T-5568; a second L would break the one-L rule and duplicate it.). Action: none.
- Grounding evidence: Built: plain words to a guarded verb (userwords.py, T-5897), steer meter (steermeter.py, T-4181), repeat-steer meta-task (steerrecur.py, T-4191), predicted next steers checked by probes (ahead.py, T-4662), re-ask flagged (T-0438), intake classification. Queued: T-5568 (L: catch asks before the user makes them), T-5942 (lane lead-only verbs), T-5998 (steers outcome target).
- Ideas:
  - #59 Compile user one-liners into complete lane specs
  - #117 User-words as command (near T-4577)
  - #124 Intercept and grade the user's imperatives at UserPromptSubmit
  - #137 Delete the command layer: the user's words are the task (near T-4577)
  - #160 wild — "One-key" launch: one command starts the entire pipeline with zero lead turns
  - #233 Wire the user’s own words to a *self-filing* trigger, not just a budget setter
  - #262 Make user imperatives no-command by default (near T-1276)
  - #299 Return the user's ask with its own proof inline (near T-1609)
  - #302 Detect the "and again" re-ask and return the existing receipt
  - #328 Give the pipeline a typed natural-language action grammar
  - #347 Treat the user’s next sentence as the mission compiler
  - #381 Run a zero-command day from one keystroke (near T-0704)
  - #411 Execute user asks with safe defaults, not commands (near T-4118)
  - #417 Wild: make asking a bug in ask-free autopilot
  - #457 Run command-shaped asks directly (near T-1700)
  - #499 Land any new ask as a replay before spending a model token (near T-4210)
  - #504 Execute any user ask with safe defaults instead of asking for a command

### 14. D2 - Exception-only lead: digest, interpreter, strip lead tools

- Lens: steers. Ideas: 6. Grounding: PARTIAL. Value 4, effort L, risk high. Mark: SKIP (Owned by the queued L tasks T-5960 and T-5495; a lead-tool strip is not worth its risk before they land.). Action: none.
- Grounding evidence: Built: pilot returns one report line per lane (pilotsig.py, T-5708), stage times. Queued: T-5960 (lanes run end to end without the lead, one digest), T-5495 and T-5840 (event-driven lane), T-5771 (no-lead drill), T-5963 (reports at most 6 lines).
- Ideas:
  - #159 wild — "Zero-poll" exception bus: the lead never polls, it is interrupted
  - #166 wild — The lead only ever sees three exception classes, otherwise silence
  - #240 Kill the Lead: Sampo as a Deterministic State Machine (near T-2869)
  - #382 Strip normal-ops tooling from the Opus lead profile
  - #388 Add a local lead interpreter that returns typed decisions before Opus sees raw state
  - #391 Run the lead in court mode: it can only approve, veto, or escalate

### 15. B1 - 10x proof rig and shadow benchmarks

- Lens: cost. Ideas: 12. Grounding: PARTIAL. Value 3, effort M, risk low. Mark: SKIP (Blocked by the standing hold on Claude benchmark runs; cost is measured offline.). Action: none.
- Grounding evidence: Built: bare-Claude bench arm (T-0963, verb claude-bench), frontier gap scoreboard (T-3930), no-lead shadow (T-2488), stranger bench (T-0298), scorecard (T-3845). Standing hold: no Claude-model exam or bench runs until the user lifts it.
- Ideas:
  - #19 Build the 10x proof rig: dual-run CC and Sampo on one task
  - #100 Add a “no-lead” conformance + replay harness as a first-class test target
  - #115 wild — Use a “cost duelist” that runs two versions of the pipeline (current vs. proposed) on the same task and measures the difference
  - #146 Run the shadow: Sampo vs plain Claude Code on the same task (near T-3930)
  - #168 wild — A “lead-kill” drill: forbid the Opus lead’s tool calls and land a task
  - #209 Prove 10x with a shadow benchmark (near T-2894)
  - #217 wild — Cost duelist: run two pipeline versions on the same task
  - #260 wild — The cost duelist runs on the user’s own last run (near T-1079)
  - #275 Mine the last 100 lead turns into a conformance suite
  - #327 Make the foreign-repo conformance report the gate for the "10× cheaper" claim
  - #354 Use a “no-lead” shadow run as the release gate (near T-2488)
  - #528 Add a no-lead conformance harness

### 16. M2 - Shadow land and virtual trunk

- Lens: speed. Ideas: 7. Grounding: PARTIAL. Value 3, effort L, risk high. Mark: SKIP (High risk, and stacked trains (T-5934) deliver the same wall-clock gain.). Action: none.
- Grounding evidence: The train is the shadow: scratch worktree, gate, then land (train.py:41/846); live mode lands with no front gate (T-5444). Missing: a continuously rebased virtual trunk serving merge status (lane_preview.py merges only pairs, BRANCHES_MAX 12). Queued: T-5934 (stacked trains), T-5084 (livegate).
- Ideas:
  - #112 Unconventional: make the “land” step a two-phase commit where the first phase is a shadow run on a clone, and the second phase is the real merge, with a 24h veto window
  - #135 Merge all pending lanes in a virtual tree before starting any (near T-3844)
  - #156 wild — "Gate on green shadow": run the gate on a shadow clone, land in <1 min if green
  - #225 Two-phase land: shadow clone run, then real merge, with 24h veto
  - #252 wild — "Gate on green shadow": skip the full gate when the shadow clone is green
  - #372 Serve merge status from a continuously rebased virtual trunk
  - #375 Land on green shadow when proof and virtual trunk agree

### 17. G1 - Gate scope and evidence cache

- Lens: speed. Ideas: 12. Grounding: PARTIAL. Value 2, effort M, risk med. Mark: SKIP (Remaining ideas are single-machine irrelevant (cross-machine) or covered by queued tasks.). Action: none.
- Grounding evidence: Built: function-level test cache via runcover and smap.ran_tests (docs/map/ops-1.md, T-3502/T-3593/T-3603/T-4554), joined runs (T-4267), known-red first (T-4269), closes from the post-merge suite (T-5368), shape canaries (T-5511), selected classes only (T-5588). Not built: cross-machine cache, structural-equivalence key. Queued: T-5686 (auto-evidence recognises more command shapes), T-5732.
- Ideas:
  - #2 Gate affected dry-tree tests first (near T-3533)
  - #66 Run module-scoped shape canaries before every train (near T-5511)
  - #92 Provide a deterministic, replayable test runner contract (near T-1409)
  - #134 Compile the test suite into millisecond invariants for the gate
  - #139 Key the evidence cache by structural equivalence, not tree hash
  - #148 Run gates on a structural hash, not a full test suite (near T-3544)
  - #187 Title: Wild — The "Parallel Verify" (near T-3310)
  - #242 Tree-Hash Evidence Cache as the Single Source of Truth
  - #255 Cache the plan pack by tree-hash; build once, reuse across lanes (near T-4764)
  - #349 Use content-addressed receipts to skip rework across lanes
  - #373 Ship proof-carrying lanes that let land re-run only invalidated evidence
  - #515 Share one train-context fingerprint across lanes (near T-3593)

### 18. H1 - Hot-file conflicts: leases, owners, plan-time risk

- Lens: speed. Ideas: 12. Grounding: BUILT. Value 2, effort M, risk med. Mark: SKIP (Built; the unbuilt owner-lane idea is made redundant by function-level leases.). Action: none.
- Grounding evidence: Built: function-level edit leases (bus.py, verb lease, T-0708), claims on git refs (T-3321), overlap lines (lane_overlap.py, T-3285), plan dry-run naming colliding tasks (kickoff.py, T-3291), splitting a task along code seams (split.py T-0709, seams.py T-3290), hotfn ranking (T-3271). Queued: T-5513 (prevent merge conflicts), T-5859 (local-model conflict resolution), T-5703.
- Ideas:
  - #10 Lease hot files and generate conflict-safe shims
  - #58 Split hot-file tasks by co-change ownership at plan time
  - #93 Add a cross-lane file-leasing / ownership protocol
  - #108 Do less: stop trying to make every lane parallel and instead serialize “hot” lanes on shared modules, parallelize only disjoint ones
  - #133 Split any module over 2000 lines as a standing background lane
  - #226 Serialize hot lanes on shared modules, parallelize only disjoint ones
  - #320 Auto-detect file ownership and conflict potential from arbitrary repo structure
  - #332 Maintain a cross-lane impact/dependency graph as a service
  - #352 Run one “owner lane” for each hot module with serialized patch application
  - #371 Compute plan-time conflict risk before any builder starts (near T-0675)
  - #407 Lock edit intent at AST nodes before builders start
  - #525 Gate all applies through content-hash leases (near T-4344)

### 19. V2 - Review context and finding economics

- Lens: cost. Ideas: 11. Grounding: PARTIAL. Value 2, effort M, risk med. Mark: SKIP (Small remaining saving after T-5964 and T-5842.). Action: none.
- Grounding evidence: Built: depth map by risk (T-5842), per-day review token metering (T-5843), review briefs by reference (T-5964), reply tripwire reader (T-3949), lens retirement by calibration not found built. Missing: AST-diff summaries, finding dedupe by signature across lanes (one grep hit in lanes.py).
- Ideas:
  - #39 Scope reviewer context to the changed dependency closure (near T-0672)
  - #171 Pre-warm the next reviewer with a "cold-start pack" mined from the last 5 accepted lanes
  - #281 Shrink reviewer context with module trust decay
  - #282 Feed reviewers AST-diff summaries instead of raw files
  - #286 Retire low-yield review lenses automatically (near T-0689)
  - #287 Cap each review finding with a token envelope (near T-2501)
  - #394 Batch review by finding class across lanes (near T-5806)
  - #397 Review criterion contracts instead of whole diffs
  - #399 Weight reviewer lenses by measured calibration (near T-5843)
  - #400 Deduplicate review findings by signature (near T-4663)
  - #482 Review as isolated jurors, not transcript readers

### 20. C1 - Token diet and prompt-cache hygiene

- Lens: cost. Ideas: 10. Grounding: BUILT. Value 2, effort M, risk med. Mark: SKIP (What Sampo controls is built; the rest belongs to Claude Code.). Action: none.
- Grounding evidence: Built: compact output for tool results with a fetch path (T-0818/T-0824), sampo code keeps what the model read (T-4490), lean context measurement (T-3856, T-2667 burden by source), cache-read per reply by source (T-4704), lean ratchet (T-2281), context keeper compacts an idle lead (T-5769). Not feasible from here: reordering Claude Code's own prefix; a cross-machine prefix cache daemon. Queued: T-5962 (less context per turn), T-5949.
- Ideas:
  - #15 Order the lead's context for a cache-hit prefix (near T-5613)
  - #18 Diet every tool result before it reaches a model (near T-4490)
  - #21 Enforce a per-turn cache-hit SLO (near T-0676)
  - #109 Unconventional: use a “state token” as the only context, and make every agent (lead, builder, reviewer) read/write only that token plus a diff
  - #145 Digest the repo overnight into a 20k-token semantic model
  - #224 Unconventional: the "state token" as the only shared context (near T-3659)
  - #334 Run a persistent, cross-machine prompt-prefix cache with a warm daemon
  - #481 Route every paid model call through a local data-minimization vault
  - #509 Cap model-bound results at addressable hunks
  - #517 Self-compress canonical context with proof

### 21. U2 - Guard parsing and verdict cache

- Lens: speed. Ideas: 10. Grounding: PARTIAL. Value 2, effort M, risk med. Mark: SKIP (The hook cost is the state stage, not parsing.). Action: none.
- Grounding evidence: Built: real command parser with quote-blind fallback (fmguard.py:226, T-3684), lru caches (fmguard.py:908/1597/1838), bwrap differential test (T-0160), replay on real commands (T-0189). A persistent cross-process verdict cache is not built, but T-5881 attacks the real cost (state stage).
- Ideas:
  - #61 Cache guard verdicts by command AST and tree hash
  - #70 Parse command intent as an AST before guard decisions
  - #176 Title: Guard AST Pre-compiler
  - #186 Title: Guard Policy Hot-Reload
  - #221 AST-parsed guard verdict, not regex over raw command
  - #308 Test guard command grammar against shell edge cases
  - #309 Fail guard state to the last verified snapshot (near T-2988)
  - #326 Make the guard parse the harness's shell semantics before deciding
  - #378 Precompute guard verdicts for known command ASTs (near T-0189)
  - #514 Make guard verdicts a hot cache (near T-3195)

### 22. B2 - Builder output discipline: patch-only, codemod, self-review

- Lens: cost. Ideas: 7. Grounding: PARTIAL. Value 2, effort M, risk med. Mark: SKIP (Edits already go through guarded structured tools; a patch-only mode adds no measured saving.). Action: none.
- Grounding evidence: Built: behaviour lock for CLEAN tasks (lanes.py brief), red-first proof (sampo prove), builder self-review (T-1147, T-5972), codemod verb (smithmod.py, cli.py:9884), fm edit hunks (T-1191). Not built: a patch-only builder contract.
- Ideas:
  - #49 Require builders to ship a counterexample test for risky changes (near T-2682)
  - #277 Give builders a self-review contract reviewers must dispute (near T-1147)
  - #285 Require builders to emit minimal patch output
  - #293 Ship the diff plus a machine-checkable witness per criterion
  - #341 Adopt a patch-only builder contract for all model edits
  - #460 Make structural edits codemod-first
  - #462 Run a falsification-first gate for changed lines (near T-5935)

### 23. M1 - Merge oracle: dry-merge, conflict-debris refusal, atomic apply

- Lens: speed. Ideas: 10. Grounding: BUILT. Value 1, effort -, risk -. Mark: SKIP (Every named idea in the cluster has a shipped form; the T-5077 hold is real, the other near tasks are word overlap.). Action: none.
- Grounding evidence: Built: a train merges lanes into a scratch worktree and aborts a conflicting lane (train.py:846), conflict-marker refusal (train.py:481/556, cli.py:4149), union of both-sides insertions (T-5824/T-5937, train.py:587), lane conflict named before any gate by git merge-tree (train.py:1152, T-3474), merge-tree trial merges across open lanes (lane_preview.py, T-3268), post-merge compileall smoke (train.py:1309), trunk held while a train runs (T-5077).
- Ideas:
  - #1 Dry-merge every train before commit (near T-5077)
  - #13 Apply each train as one atomic verified patch
  - #31 Refuse conflict-marker commits and merge hot files by AST rule
  - #54 Rehearse the merge train on a shadow clone before applying
  - #62 Refuse merges containing conflict markers or syntax-breaking debris
  - #98 Ship an idempotent two-phase apply with a content-hash precondition
  - #191 Refuse all merges and commits that contain conflict markers, unresolved TODOs, or known-bad syntax
  - #232 Give every applying action a pre-apply dry-run that is *cheap and always on*, not a “two-phase commit” the user opts into
  - #346 Use `git merge-tree` and temporary candidate refs as the pre-land oracle
  - #533 Dry-merge, gate, and atomically land every train (near T-3119)

### 24. F1 - Flake and red classification, blame rules

- Lens: speed. Ideas: 18. Grounding: BUILT. Value 1, effort -, risk -. Mark: SKIP (The 16-lanes-parked-by-one-flake class is closed by T-4442 and T-4289.). Action: none.
- Grounding evidence: Built: reruns on base+lane then bare base (train.py:1156, T-4442), isolated red-then-green replay for flakes (train.py:442-450, T-4289), prefix bisect and batch bisect (train.py:1410, T-5806), one red record (T-5557), flake forecast (flake_forecast.py, T-3286), verbs flakes, whyred, bisect.
- Ideas:
  - #3 Classify flake classes before blaming lanes (near T-4442)
  - #30 Generate flake verdicts by isolated replay
  - #63 Classify class-wide reds as environment before blaming lanes (near T-4442)
  - #95 Add a first-class flake quarantine + retry-with-evidence policy
  - #131 Define "red" once and forbid re-deriving it
  - #184 Title: Cache-First Flakiness Detection
  - #235 Define “red” and “done” in one file, and lint every re-derivation as a build error
  - #267 Sign flake verdicts to suppress lane blame
  - #290 Verify the trunk is a green starting line before any lane launches
  - #306 Cap red blast radius before it parks the fleet
  - #362 Give tests a global-state tripwire for flags and caches
  - #377 Auto-isolate class-wide reds as environment faults
  - #408 Give class-wide reds zero blame until proven
  - #439 Treat "green" as relative to the project's own baseline
  - #502 Blame a lane only for reds in a single generated red ledger
  - #521 Define one Red record for every gate and close (near T-5557)
  - #523 Quarantine flakes with evidence before blaming lanes
  - #530 Bisect trunk reds by changed-file graph

### 25. R2 - Lane resume and parked-lane lifecycle

- Lens: speed. Ideas: 13. Grounding: BUILT. Value 1, effort -, risk -. Mark: SKIP (Built end to end.). Action: none.
- Grounding evidence: Built: resume brief (T-5684), parked stamp fix (T-3994), recover a parked returned lane (T-5765, T-5850), park noted at park time (T-5852), pilot resolver starts at park (T-5876), shape-red bisect (T-5806), parked lanes off the caps (T-5471).
- Ideas:
  - #9 Resume killed builders from compact checkpoints (near T-4083)
  - #29 Auto-resume parked lanes when their blocker clears
  - #76 Resume relaunched builders from a compact receipt (near T-0148)
  - #111 Do less: stop re-queuing parked lanes and instead “age out” lanes that have been parked >2h, then re-baseline them fresh
  - #178 Title: Idempotent Lane Resumption (near T-5684)
  - #222 Do less: age-out and re-baseline parked lanes instead of re-queuing
  - #266 Batch parked lanes by causal class (near T-5806)
  - #270 Blackstart builders from checkpoint deltas
  - #300 Auto-resume parked lanes from a compact checkpoint, no re-read (near T-3994)
  - #305 Journal every lane edit as a durable patch before it can die
  - #311 Tombstone every dead lane with a recoverable diff and next step
  - #386 Give parked lanes machine-evaluable wake conditions
  - #524 Age out parked lanes into re-baselined patches

### 26. Q2 - Builder brief and lane contract compile

- Lens: steers. Ideas: 18. Grounding: BUILT. Value 1, effort -, risk -. Mark: SKIP (The brief is already one function of repo state; remaining slice is active as T-5965.). Action: none.
- Grounding evidence: Built: lanes.builder_brief (lanes.py:4970) with defects reviewers confirmed on the scope files (T-5723, :208), outline and callers of scope files (T-5682, :220), standing rules, behaviour lock for CLEAN, calling cards (T-5605), the user profile, verify lint (cli._lint_verify), typed verify validation (T-2340, T-4377). Active: T-5965 (symbol line ranges in briefs).
- Ideas:
  - #22 Pre-slice the builder's working set into the brief (near T-5020)
  - #45 Inject top known fix-round failures into every builder brief (near T-4741)
  - #55 Preflight the full lane contract before the first model edit
  - #56 Give builders a no-ask pack mined from recent steers (near T-2912)
  - #81 Validate verify commands portably before task creation (near T-2340)
  - #136 Treat the brief as source code and the pipeline as a compiler
  - #151 Pre-compile the plan pack in one batched headless job before the builder starts
  - #163 Route builder launches through one card that writes the brief (near T-5765)
  - #179 Title: One-Shot Acceptance Criteria Generator
  - #185 Title: Wild — The "Self-Healing" Brief
  - #188 Title: One-Shot Context Injection (near T-2667)
  - #202 Make "verify" commands portable and sandboxed by default
  - #396 Put a finding-cost map in builder briefs
  - #415 Wild: make builders defend against the user’s past corrections (near T-4181)
  - #434 Make verify commands typed data, validated at creation (near T-2786)
  - #483 Compile acceptance from the repo’s past accepted lanes (near T-4947)
  - #493 Make every lane start from a machine-checked contract (near T-5876)
  - #505 Generate the builder brief as one function of the whole state (near T-3711)

### 27. D1 - Lead chores become commands and cards

- Lens: steers. Ideas: 20. Grounding: BUILT. Value 1, effort -, risk -. Mark: SKIP (Built and in active growth.). Action: none.
- Grounding evidence: Built: chore automation measured from a session's turns (T-5516), builder briefs name calling cards (T-5605, T-5608, T-5612), sampo do macros (T-3922), repeats mining incl. sequences (repeats.py, T-3921), context keeper (T-5769). Active: T-5887 (card requests from repeated chores). Captured: T-5638.
- Ideas:
  - #34 Tag every lead chore turn with the missing command (near T-5605)
  - #35 Compile three repeated lead chores into tested commands
  - #36 Make the lead a judge-only terminal for chores
  - #37 Leave a handwork tombstone for every manual lead turn
  - #105 Run Sampo as a “compiled chore compiler” that emits a tiny DSL, then executes it deterministically
  - #164 Turn the five recurring lead chores into tested commands
  - #165 Make the lead a judge-only terminal; pipelines write the prose
  - #189 Title: Wild — The "Chore Compiler"
  - #241 Compile Every Chore into a Card Chain (near T-4837)
  - #265 Autopromote repeated lead hand turns (near T-5612)
  - #272 Give every hand turn a replayable autopsy
  - #273 Run a Lead Hand Court nightly (near T-4209)
  - #274 Charge a visible handwork tax
  - #366 Mine repeated user-shell work, not only Sampo transcripts (near T-3921)
  - #390 Charge a visible hand-turn tax and auto-file an antibody for every manual chore
  - #392 Prosecute manual labor after every run
  - #467 Reduce repeated closed tasks to replay commands (wild)
  - #506 Turn the lead's five recurring chores into cards it calls with one token (near T-5608)
  - #512 Auto-factory cards from repeated high-cost chores
  - #518 Zero-lead chore loop (near T-5769)

### 28. S3 - Hermetic lanes, build cache isolation, disk

- Lens: speed. Ideas: 19. Grounding: BUILT. Value 1, effort -, risk -. Mark: SKIP (Built.). Action: none.
- Grounding evidence: Built: per-lane cargo target (T-4764), selected test classes (T-5588), disk pressure doctor and tidy (T-4543, lanes.py:7304-7343), lane capacity by free disk (lanes.py:7978), cargo cache floor (:8009), train refuses at under 5 GB (train.py:385, T-4652). Queued: T-5948 (shrink disk footprint).
- Ideas:
  - #5 Give lanes hermetic build targets (near T-4764)
  - #32 Run disk care as a policy daemon with receipts
  - #53 Give every lane an isolated test sandbox by default (near T-0465)
  - #64 Isolate every lane’s build and test cache (near T-5588)
  - #68 Tie cache reaping to live free disk
  - #91 Add a hermetic-execution substrate for lanes
  - #152 Hermetic per-lane build cache with mtime-free invalidation
  - #192 Tie cache reaping and disk care to live free disk, not a fixed cap
  - #214 Per-lane resource domain isolation (near T-0465)
  - #268 Reserve disk before lane launch
  - #307 Detect shared build caches and auto-inject lane isolation
  - #310 Auto-shed disk pressure without dropping close state
  - #316 Model build-artifact isolation as an auto-detected per-repo map
  - #345 Use tool-native cache lockfiles instead of Sampo-owned disk caps
  - #364 Predict lane disk pressure before launch
  - #423 Keep a cache ownership ledger (near T-5588)
  - #458 Use a path-remapped scratch workspace for every lane
  - #463 Use build-system-native caches and locks (near T-4906)
  - #522 Make lanes hermetic by default (near T-3730)

### 29. S5 - Every rejection becomes a standing pre-check

- Lens: steers. Ideas: 5. Grounding: BUILT. Value 1, effort -, risk -. Mark: SKIP (Built.). Action: none.
- Grounding evidence: Built: repeat-failure firewall (T-2992), check add gates, friction digest and guard recheck (T-0125, T-0187), defects reviewers confirmed injected into briefs (T-5723), sampo gatemap.
- Ideas:
  - #48 Compile recurring review findings into executable builder constraints
  - #140 Build the immune system: every failure class gets a permanent antibody
  - #288 Immune every gate: turn each rejection into a standing pre-check
  - #289 Make every gate a linter the actor loops on before submit
  - #301 Pay out a rework dividend: immortalized rejections fund local runs

### 30. S2 - Tool sandboxing and resource ceilings

- Lens: safety. Ideas: 9. Grounding: PARTIAL. Value 2, effort M, risk med. Mark: SKIP (Security queue owns it.). Action: none.
- Grounding evidence: Built: bwrap job tier with user, mount, pid, ipc, uts namespaces (sandbox.py, T-3222), landlock confinement (landlock.py, T-1607), headless sandbox (T-0975, T-1086). Queued: T-5860, T-5894 (headless confinement), T-3231 (job sandbox for sampo code tools).
- Ideas:
  - #65 Cap every test and tool process with resource ceilings
  - #73 Run first-run and high-risk tools in a sacrificial canary clone
  - #190 Isolate every model tool run in a disposable clone with a hard resource and time ceiling
  - #314 Jail every test, tool, and card in the OS-native sandbox
  - #355 Contain every Sampo process in a disposable cgroup before mutation
  - #418 Isolate every tool in a PID namespace (near T-4826)
  - #420 Require a blast-radius manifest for every test and tool
  - #427 Run high-risk tools in a sacrificial session ghost
  - #459 Replace command-string guards with capability sandboxes (near T-0589)

### 31. T1 - Trust boundaries and provenance

- Lens: safety. Ideas: 22. Grounding: PARTIAL. Value 2, effort M, risk med. Mark: SKIP (Security queue owns it.). Action: none.
- Grounding evidence: Built: fenced untrusted text (T-1394, T-1053, T-0972), secrets handling (secrets.py), creator tagging (T-1438), kill-site ownership (killsafe.py, T-5900). Active security queue: T-5379, T-5987, T-5974.
- Ideas:
  - #71 Quarantine all test and tool output as untrusted data (near T-1394)
  - #118 Blast radius / trust keys (near T-2336)
  - #119 Provenance / scratch
  - #120 Guard every blast site against sentinel values
  - #121 Register every trust key and prove it's Sampo-set (near T-5613)
  - #126 Tag every task by creator, quarantine probes (near T-1438)
  - #127 Guard the authoritative surfaces against probe-writes
  - #128 Wild: draw the trust-boundary map as a live artifact
  - #129 Wild: sentinel-injection chaos at every boundary
  - #230 Audit the trust-boundary map as a live artifact, regenerated on every harness or model change
  - #231 Make the state folder and ledgers growth-bounded *and* secret-scanned *and* taint-tracked, with a single doctor line
  - #357 Prove durable artifacts carry origin receipts
  - #358 Classify every prompt at intake as user, probe, or model (near T-2894)
  - #359 Preflight every mutating verb with sentinel targets
  - #424 Diff and revert env/config changes outside the job
  - #452 Add secret and PII lifecycle controls (near T-0680)
  - #470 Enforce a per-run actor graph
  - #471 Bind task IDs to origin-actor-grant hashes
  - #472 Maintain a trust inventory of action-generating inputs
  - #477 Issue a trust passport for every run
  - #478 Run ghost-actor audits nightly (near T-5376)
  - #529 Guard every kill site with ownership checks (near T-3342)

### 32. U1 - Guard denials return the fix

- Lens: safety. Ideas: 11. Grounding: PARTIAL. Value 2, effort M, risk high. Mark: SKIP (Grants stay user-granted by design; false-denial vaccines exist as labelled cases.). Action: none.
- Grounding evidence: Built: denial names one safe rewrite (fmguard.py:329, T-0185, T-4921), labelled guard cases and drift replay (sampo ward wrong, T-1162, T-0189), guard mine (T-1187). Scoped exception tokens for lead workarounds contradict the user-only grant model.
- Ideas:
  - #28 Emit an executable safe rewrite for every guard denial (near T-0185)
  - #181 Title: Wild — Guard "Sandbox Preview"
  - #193 Parse command intent as an AST before guard decisions, and return a machine-applied fix patch with every refusal
  - #207 Make the "guard" a first-class, inspectable, and overridable policy
  - #269 Promote guard workarounds into scoped exceptions
  - #296 Guard returns the exact corrected command on every denial (near T-4921)
  - #348 Run a local “policy compiler” that rewrites risky commands into safe equivalents
  - #353 Turn every guard denial into a self-healing fix task
  - #385 Issue scoped guard exception tokens instead of lead workaround scripts
  - #410 Turn guard false-denials into grammar vaccines
  - #500 Have the guard hand back the corrected command and pre-rewrite future ones

### 33. T2 - Natural-language grants and policy manifests

- Lens: safety. Ideas: 6. Grounding: PARTIAL. Value 1, effort M, risk high. Mark: SKIP (Grants are user-only by design.). Action: none.
- Grounding evidence: Built: userwords.py (T-5897), standing grants, /fm-trust typed by the user. Policy compile-to-all-harnesses not built and not asked.
- Ideas:
  - #125 Make the user's words the brake, not just the throttle
  - #356 Make natural-language grants signed, scoped, and revocable
  - #360 Make the project profile an executable allowlist for all harnesses
  - #368 wild — Mint temporary policy coins from the user's words
  - #446 Compile one policy manifest into hooks, budgets, models, and sandboxes
  - #476 Store a policy question for every new user ask (near T-3036)

### 34. S4 - Silent-failure canaries, chaos, SLOs

- Lens: safety. Ideas: 15. Grounding: BUILT. Value 1, effort -, risk -. Mark: SKIP (Built.). Action: none.
- Grounding evidence: Built: doctor SLOs (T-1140), chaos and drills (T-0453), recovery drill (T-2362), canary release (T-0492, verbs canary, sentinel), self-check of work that stopped (T-3540), scorecard drift tasks (scorecard.py). Queued: T-5229 (waited job wakes past 1.5 times typical), T-5771.
- Ideas:
  - #12 Meter wall-clock SLOs by stage and shed at risk
  - #72 Track recovery time per breakage class
  - #96 Provide a `sampo doctor` health surface with SLOs per subsystem (near T-2489)
  - #213 Recovery SLO and drill (near T-2362)
  - #227 Prove every “safety” invariant with a standing negative test the user can run in one command (near T-2387)
  - #228 Treat “no one had to file it” as the acceptance bar for a fix, not “it works”
  - #229 Build a silent-failure canary: a probe lane that is *supposed* to be refused, parked, and red — and fails CI if it succeeds
  - #237 wild — A “silent-bomb” detector: instrument every kill, apply, and write to log its *intended* blast radius, and alarm on drift
  - #238 wild — A “no-silent-failure” SLO: the system must emit a `why` for every wait, refusal, and red *before* the user can ask for it
  - #313 Run a standing chaos fuse that breaks Sampo, not the session
  - #367 wild — File a synthetic canary ask every session
  - #421 Seal every failure into a one-command recovery packet
  - #479 Hold a blind-spot canary day (near T-2241)
  - #531 Run a weekly Chaos Day with auto-recovery SLOs
  - #532 Adopt numeric reliability SLOs with auto-shed

### 35. G5 - Generality exam and conformance

- Lens: generality. Ideas: 15. Grounding: PARTIAL. Value 2, effort M, risk low. Mark: SKIP (Built enough; monthly drills add cost without a failing case.). Action: none.
- Grounding evidence: Built: stranger test (T-0244, T-0298), seeded six-language exam repos (sampo exam, louhi), sampo demo, stack-card coverage (T-2371).
- Ideas:
  - #87 Run a zero-config portability canary farm
  - #89 Mine public repos for repo-agnostic failure patterns
  - #122 Run the full lifecycle under every harness, require identical verdicts
  - #130 Wild: the stranger's-harness exam (near T-4344)
  - #205 wild — "Portable test contract": a minimal test runner protocol that any language can implement
  - #236 wild — A “stranger’s harness” exam: run the full lifecycle on a harness and model Sampo has never touched
  - #322 Wild: let the repo generate its own conformance test suite
  - #323 Wild: run one task in multiple harnesses simultaneously and merge the best result
  - #324 Wild: ship `sampo foreign --repo URL --harness NAME` as a first-class command
  - #436 Run a standing generality exam as a release gate (near T-4388)
  - #441 Graduate cards across repos with a hard genericity lint
  - #442 wild — Run a monthly stranger-machine drill
  - #443 wild — Self-enrolling conformance: the repo's own history writes its exam
  - #456 Ship a self-generated demo repo and golden task suite
  - #475 Run cold-start blind-spot probes on every new repo

### 36. G4 - VCS, OS and remote portability

- Lens: generality. Ideas: 12. Grounding: PARTIAL. Value 2, effort L, risk med. Mark: SKIP (No ask for non-git VCS or remote lanes.). Action: none.
- Grounding evidence: Built: non-git and read-only projects (T-3890), macOS fixes (T-1284). Missing: VCS-agnostic lanes, remote-only ephemeral container lanes, a cross-machine cache; bwrap is Linux only.
- Ideas:
  - #77 Make lane isolation pluggable and keep it outside harness-sensitive paths (near T-4139)
  - #83 Publish environment capability probes for every machine
  - #85 Make non-git and read-only projects first-class (near T-3890)
  - #99 Provide a reproducible, pinned toolchain per repo (lockfile + image)
  - #101 Provide a machine-profile / hardware capability registry
  - #198 Abstract the "lane" from git worktrees to a generic "isolated context" substrate (near T-4139)
  - #206 Handle non-git, read-only, and remote-only projects (near T-4663)
  - #330 Ship a cross-machine content-addressed build/test cache
  - #344 Run lanes in harness-neutral roots outside the repo
  - #431 Make lanes VCS-agnostic; git worktrees are just one backend (near T-4707)
  - #435 Ship the OS matrix: dialect-neutral commands and a sandbox abstraction
  - #438 Support remote-only and read-only repos via ephemeral container lanes

### 37. G3 - Harness neutrality

- Lens: generality. Ideas: 17. Grounding: BUILT. Value 1, effort -, risk -. Mark: SKIP (Built.). Action: none.
- Grounding evidence: Built: guard parity on codex, gemini, opencode (T-0442), sampo code harness loop and external CLI worker (T-1212, T-1214), harness-neutral copy and install (T-2176), keeper deciding once for three harnesses (keeper.py).
- Ideas:
  - #78 Adopt a harness-neutral task and apply contract
  - #82 Abstract guard policy over a normalized event schema
  - #88 Generate a harness shim for any agent CLI
  - #106 Reuse the user’s existing “sampo code” headless runner as the entire orchestration backend, and treat Claude Code as an optional front-end
  - #116 Cross-harness/model surface (near T-4344)
  - #132 Ship a model-agnostic brief dialect (near T-4344)
  - #197 Make the guard policy a pluggable "confined runner" contract, not a hard-coded Claude Code hook
  - #199 Compile the "brief" into a portable, harness-agnostic task contract
  - #204 wild — "Harness shim" generator: auto-create the minimal glue for any agent CLI
  - #315 Auto-detect a per-harness sensitivity and capability map at cold-start
  - #318 Make cross-harness state compatibility a hard tested requirement
  - #321 Normalise the harness event model through per-harness adapters (near T-3747)
  - #342 Move enforcement from per-tool hooks to project-native pre-commit and gate runners
  - #365 Conform every harness to a capability manifest before exposing tools
  - #433 Treat every harness as a capability table, not special cases
  - #440 Make Sampo protocol-first: contract, receipt, verify, ledger are the core; the plugin is optional scaffolding
  - #465 Treat any agent CLI as a backend (near T-3347)

### 38. X1 - Platform surface: API, telemetry, console, voice

- Lens: other. Ideas: 15. Grounding: PARTIAL. Value 2, effort L, risk med. Mark: SKIP (Nothing here is a steer or cost lever.). Action: none.
- Grounding evidence: Built: OpenTelemetry export (sampo timeline --otlp, integrations.py:3, plugin/observability/README.md), MCP server (T-0245, T-0946), phone push (T-0778), remote serve (T-0014), settings page (T-1659), fleet claims (T-3321). First pass said OTel was new; the second-way grep over README and integrations flipped it to built.
- Ideas:
  - #138 Replace the CLI with a notification
  - #200 Expose Sampo as a "task engine" API, not just a CLI (near T-3347)
  - #208 wild — "Sampo as a CI service": a headless daemon that runs Sampo lanes as CI jobs
  - #336 Federate the whole fleet: machine registry, shared cards+evidence, one global budget pool
  - #340 wild — Make the phone/voice the primary control surface
  - #444 Add provider-agnostic repository integrations
  - #445 Publish OpenTelemetry spans for every run
  - #447 Add cross-repo campaign planning with merge-order receipts
  - #448 Add signed approvals, SLA timers, and delegation
  - #449 Generate docs and runbooks from cards, steers, profiles, and receipts
  - #450 Add a `sampo dev` debug harness
  - #451 Ship release-quality gates for coverage, dependencies, licenses, and performance
  - #454 Build a live mission console with panes, search, and forkable replays
  - #455 Add voice, phone, and watch command surfaces
  - #488 Plan across the whole estate as one mission graph (near T-2336)

### 39. W1 - Wild moonshots: markets, organisms, flight recorders

- Lens: other. Ideas: 13. Grounding: NEW. Value 1, effort L, risk high. Mark: SKIP (Pricing and auction mechanics are excluded by the user's moonshot direction; the rest duplicates existing journals.). Action: none.
- Grounding evidence: No shipped form of a self-pricing card market or chore auction (grep of plugin/lib/sampo for auction, bid, chore market: unrelated hits only in hotfn.py, moons.py, recall.py, rune.py). Canary: moon and ledger machinery near it is found (moons.py, sampo replay, sampo timeline). Second way: the flight-recorder idea partly exists as run journals (T-2995) and sampo timeline. Standing direction against pricing and auction mechanics.
- Ideas:
  - #102 wild — A self-pricing card market where cards bid for chores
  - #103 wild — A black-box “flight recorder” that replays any run byte-for-byte
  - #113 wild — Use a “chore market” where agents bid for chores using a token budget, and the cheapest bidder wins
  - #114 wild — Make the pipeline itself a “self-hosting” system where the lead is replaced by a tiny state machine that reads the event bus and calls cards
  - #142 Simulate the next 24 hours before any lane starts (near T-5876)
  - #338 wild — Turn every chore into a live self-pricing auction
  - #339 wild — Make Sampo a self-hosting organism that engineers its own defaults
  - #402 Run a review auction for the next round (near T-3688)
  - #404 Run a shadow review lottery (near T-0233)
  - #466 Simulate the next run as a no-op market (wild)
  - #484 Distill every landed lane into a parametric capability, not just a card
  - #487 Pay local adversaries to break every acceptance claim
  - #491 Run the next 24h as a local shadow estate before paid calls

### 40. X2 - Event ledger as spine, typed events

- Lens: other. Ideas: 9. Grounding: BUILT. Value 1, effort -, risk -. Mark: SKIP (Built.). Action: none.
- Grounding evidence: Built: append-only ledger files (state/<project>/ledger), sampo log any event (T-2244), close-fields trailer in git (T-5818), one red record (T-5557), stage times derived from ledger events (T-5839).
- Ideas:
  - #94 Ship an event-sourced, durable ledger (append-only log) as the spine (near T-2244)
  - #141 Make the pipeline a DAG: back-edges are bugs, not features
  - #329 Make the pipeline a durable, replayable workflow engine
  - #343 Make git trailers, refs, and notes the durable close ledger
  - #350 Make every stage a bounded job with a typed failure word
  - #361 Compute every Board and land count from the ledger
  - #453 Add a dead-letter queue and event replay API
  - #494 Run review, fix, accept and close off one typed event log
  - #527 Route every failed chore into a replayable dead letter

### 41. E1 - Self-improvement with eval gates

- Lens: other. Ideas: 6. Grounding: BUILT. Value 1, effort -, risk -. Mark: SKIP (Built.). Action: none.
- Grounding evidence: Built: bench-gated evolve (T-0224), friction loop (T-0125), self-change gate (T-2352), lean ratchet (T-2281), trial and evals verbs.
- Ideas:
  - #104 wild — A “dogfood dogfood” loop: Sampo runs its own improvement backlog overnight
  - #143 Score every module by fitness and let Sampo evolve the codebase
  - #239 wild — A “dogfood-dogfood” loop: Sampo runs its own *negative* backlog overnight — the tasks it would have filed for its own bugs
  - #331 Build a standing per-task-kind eval that gates every pipeline change (near T-3219)
  - #337 Give cards and rubrics canary rollout, A/B, and auto-rollback
  - #492 Give Sampo a scoped self-improvement mandate under invariants

### 42. Z1 - Docs and shipped-surface conformance

- Lens: other. Ideas: 5. Grounding: BUILT. Value 1, effort -, risk -. Mark: SKIP (Built.). Action: none.
- Grounding evidence: Built: docs impact at finish (T-2254), docs tests, sampo wired lists shipped capabilities with no caller (T-5016), dead feature scan (deadfeatures.py), README claims proved (T-5032).
- Ideas:
  - #413 Publish self-documenting first-try runbooks
  - #461 Run documentation as executable policy
  - #469 Record activation receipts for every shipped surface
  - #474 Gate new surfaces on missed-ask class coverage (near T-3488)
  - #489 Make docs a live conformance suite (near T-5791)

