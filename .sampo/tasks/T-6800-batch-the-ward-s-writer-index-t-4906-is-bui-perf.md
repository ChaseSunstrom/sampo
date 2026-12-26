---
id: T-6800
type: PERFORMANCE
tier: L
status: blocked
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/live.py, plugin/lib/sampo/slots.py, plugin/tests/run.py, plugin/tests/test_budget.py, plugin/tests/test_cargo_lanes.py, plugin/tests/test_guard.py, plugin/tests/test_live.py, plugin/tests/test_pilotsig.py]
depends_on: []
source: user
created: 2026-11-26T01:51:24Z
updated: 2026-12-03T12:50:40Z
asked: derived
batch: [T-5432, T-5433, T-5485, T-5486, T-5679, T-5744]
rival_at: 2026-12-01T05:40:47Z
rival_split: true
base_note: Calibration: this plan states Choice 50% where all closes (only 5 PERFORMANCE L) held on the first finish 95% of the time: 45 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
---
# Batch: The Ward's writer index (T-4906) is bui…; PERF: the Ward's writer index (T-4906) …; One test budget for the mach…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5432, T-5433: the writer index is built at land, install and session start, and a guarded hook call on an unchanged tree reads it without building — verify with `python3 plugin/tests/run.py test_guard -k WriterIndexPrebuilt`
- [ ] T-5485: run_command holds a pool slot while it runs and releases it after; a second command waits when the pool is full — verify with `python3 plugin/tests/run.py test_budget -k test_run_command_holds_pool_slot`
- [ ] T-5485: a low-priority runner does not take a freed slot while an ordinary runner waits, and the default pool leaves the user headroom — verify with `python3 plugin/tests/run.py test_budget -k test_low_waits_and_headroom`
- [ ] T-5485: sampo cpu prints each holder's kind and cwd — verify with `python3 plugin/tests/run.py test_budget -k test_cpu_lists_holders`
- [ ] T-5486, T-5744: with a fake sccache on PATH and a project RUSTC_WRAPPER, cargo_lane_env chains the shim after the project wrapper; without sccache it returns what it returned before — verify with `python3 plugin/tests/run.py test_cargo_lanes -k test_chain_after_project_wrapper`
- [ ] T-5486, T-5744: a wrapper set in cargo config (build.rustc-wrapper) chains the same way, and SAMPO_CARGO_SHARED=0 chains nothing — verify with `python3 plugin/tests/run.py test_cargo_lanes -k test_chain_config_wrapper_and_off_switch`
- [ ] T-5679: /api/state with an empty stats cache answers within the budget while the slow stats fill on a later snapshot — verify with `python3 plugin/tests/run.py test_live -k cold_snapshot_budget`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
The writer index can go stale when a tree changes outside land, install and sampo update: the staleness test changes one plugin file and expects the hook to see it. The machine-wide budget can starve the user's sessions if the headroom is wrong: a test pins the headroom and a low runner waits behind an ordinary one. A project RUSTC_WRAPPER overwritten instead of chained drops that project's compile behaviour: the shim runs sccache and then the project's wrapper, and the test runs the project wrapper once. sccache not installed must fall back to the plain build: the test runs without sccache on PATH. A pilot check with no open-brief entry must still match its recorded claude pid. Rollback: revert per member; the red tests stay as the record.
## Execution prompt
## Steps
1. [ ] Red first: write WriterIndexPrebuilt in plugin/tests/test_guard.py, test_run_command_holds_pool_slot, test_low_waits_and_headroom and test_cpu_lists_holders in plugin/tests/test_budget.py, test_chain_after_project_wrapper and test_chain_config_wrapper_and_off_switch in plugin/tests/test_cargo_lanes.py (copy the fake sccache near test_cargo_lanes.py:199), cold_snapshot_budget in plugin/tests/test_live.py and AncestryCheap in plugin/tests/test_pilotsig.py; run each with its -k and confirm each fails. A member whose test passes on arrival is closed with that run as evidence.  <- CURRENT
2. [ ] T-5432, T-5433: in plugin/lib/fmguard.py (_writer_index, :4342), build the index at land, install and session start, keep the hook path to a stamp check, and key the stamp per module so one changed file re-reads one module; run python3 plugin/tests/run.py test_guard -k WriterIndexPrebuilt until it passes.
3. [ ] T-5485: move the slot take and release (plugin/tests/run.py cpu_slot :228, slot_holders :736, slot_count :205) into a new lib module plugin/lib/sampo/slots.py; wrap run_command's _run_bash (plugin/lib/sampo/core.py:3370) in the slot, except when SAMPO_SLOT is set or the command is run.py itself; add the headroom and the low-priority rule; show holders in cmd_cpu (plugin/lib/sampo/cpu.py:704); run each -k of test_budget until it passes.
4. [ ] T-5486, T-5744: in plugin/lib/sampo/core.py cargo_wrapper (:3099) and cargo_lane_env (:3119), return a shim that runs sccache and then the project's wrapper, written atomically under the state folder; update the brief text cargo_brief (plugin/lib/sampo/lanes.py:9604) and the sccache hint (:12018); run python3 plugin/tests/run.py test_cargo_lanes -k test_chain_after_project_wrapper and -k test_chain_config_wrapper_and_off_switch until they pass.
5. [ ] T-5679: in plugin/lib/sampo/live.py stats (:537), return the empty value at once on a cold cache and fill the slow stats on a later snapshot; run python3 plugin/tests/run.py test_live -k cold_snapshot_budget until it passes.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:24Z created
- 2026-11-29T15:28:08Z planning pass: fill refused: T-6800: the written plan still has a gap: option 4 in Approach has no likely outcome or failure mode
- 2026-11-29T22:29:49Z planning pass: fill refused: the reply has no entry for it
- 2026-12-01T05:43:27Z set scope=['plugin/lib/sampo/live.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_budget.py', 'plugin/tests/test_cargo_lanes.py', 'plugin/tests/test_live.py']
- 2026-12-01T05:43:37Z scope widened by the lead: batch members need hooks.py, cpu.py, core.py, lanes.py (cargo lane env) and their tests
- 2026-12-01T08:38:54Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/slots.py', 'plugin/tests/run.py', 'plugin/tests/test_budget.py', 'plugin/tests/test_cargo_lanes.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_live.py', 'plugin/tests/test_pilotsig.py']
- 2026-12-03T12:50:40Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- **Shared Rust compile cache (T-5486/T-5744), the likeliest reading.** The user's "67 cores" question traces to kith lanes each building the workspace and registry crates cold, with no sccache. The fix is to share compiled crates across lanes, measured cold against warm. Lane env setup is probably i…
- **Ward writer index built off the hook path (T-5432/T-5433).** The index is built inside the `PreToolUse` guard in `plugin/lib/sampo/hooks.py` on a cold cache, costing 4.3–6.8 s on the first Sampo command after each change. The fix is to prebuild it at land, install, or session start, or to use per…
- **One machine-wide test CPU budget (T-5485).** Every automatic runner (behind verify, land trunk check, sentinel bisect, task close, builders, other projects' gates) draws from one budget that leaves room for the user's sessions. This needs a shared gate, a priority order, and visibility in the sta…
- Set `RUSTC_WRAPPER=sccache` in the lane environment, chained after any existing project wrapper rather than overwriting it, and have the lane launcher check that `sccache` exists before setting it.
- Give lanes on the same workspace a shared `CARGO_TARGET_DIR`, accepting that cargo's build lock serializes them, and keep profiles and feature sets identical so artifacts are reused rather than rebuilt.
- Prewarm the dependency build once per `Cargo.lock` hash and point each lane's target dir at it, measuring cold and warm on kith to confirm the saving before wiring it into `land --merged`.
- For the Ward index, persist the index at the same moments the tree changes (land, install, `sampo update`) and keep `hooks.py` to a stamp check, so the hook never builds on the request path.
Failure modes:
- If `sccache` is not installed, `RUSTC_WRAPPER` makes every `rustc` call fail, so the lane launcher must test for the binary and fall back to a plain build rather than break every compile.
- A shared `CARGO_TARGET_DIR` serializes lanes on cargo's lock, so the peak drops but total wall time may rise. Mixed feature sets or profiles across lanes cause rebuilds, not reuse.
- Overwriting a project's existing `RUSTC_WRAPPER` instead of chaining it silently drops that project's compile behaviour, and the failure shows up only in that project's gates.
- The win may not appear: workspace crates built at different absolute paths get different hashes and miss the cache, so a cold-versus-warm measurement on kith has to be kept as a test, or the saving is unproven.
## Dissent
- [x] rival reading: Diagnose only the 2026-11-21 67-core incident: add one CPU budget and shared Rust compile cache (T-5485/T-5486/T-5744) for `kith land --merged`, behind verify, sentinel bisect, and builder runs; not rebuild the Ward index. — answered: rejected: incident diagnosis alone drops six members that have their own measured targets; all seven stay in the batch
- [x] rival approach: Put one CPU budget in front: `plugin/lib/sampo/cpu.py` issues tokens or idle-priority wait for behind verify, trunk check, sentinel bisect, task closes, and builder runs; `sampo top` or the status line names the holder; `plugin/lib/sampo/live.py` `/api/state` runs under that budget. — answered: adopted: cpu.py is the one machine-wide budget for T-5485, pinned by its test_budget criteria
- [x] rival reading: **Shared Rust compile cache (T-5486/T-5744), the likeliest reading.** The user's "67 cores" question traces to kith lanes each building the workspace and registry crates cold, with no sccache. The fix is to share compiled crates across lanes, measured cold against warm. Lane env setup is probably i… — answered: rejected: the Rust cache is one of seven members, not the only reading; it stays in the batch with its own criteria
- [x] rival reading: **One machine-wide test CPU budget (T-5485).** Every automatic runner (behind verify, land trunk check, sentinel bisect, task close, builders, other projects' gates) draws from one budget that leaves room for the user's sessions. This needs a shared gate, a priority order, and visibility in the sta… — answered: adopted: cpu.py is the one machine-wide budget for T-5485, pinned by its test_budget criteria
- [x] rival approach: Set `RUSTC_WRAPPER=sccache` in the lane environment, chained after any existing project wrapper rather than overwriting it, and have the lane launcher check that `sccache` exists before setting it. — answered: adopted: RUSTC_WRAPPER is chained after the project wrapper with a sccache presence check, pinned by the T-5486 criteria
- [x] rival approach: Give lanes on the same workspace a shared `CARGO_TARGET_DIR`, accepting that cargo's build lock serializes them, and keep profiles and feature sets identical so artifacts are reused rather than rebuilt. — answered: rejected: a shared CARGO_TARGET_DIR serializes lanes on cargo's build lock and removes the per-lane isolation
- [x] rival approach: Prewarm the dependency build once per `Cargo.lock` hash and point each lane's target dir at it, measuring cold and warm on kith to confirm the saving before wiring it into `land --merged`. — answered: rejected: prewarming needs the cold and warm numbers first (T-5486's own step); a follow-up if the numbers justify it
