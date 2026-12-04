---
id: T-5486
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T00:43:21Z
updated: 2026-11-26T01:51:24Z
base_note: Calibration: this plan states Choice 60% where PERFORMANCE S closes (71) held on the first finish 100% of the time: 40 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder: 2026-11-22T08:32:40Z
builder_model: sonnet
builder_proc: archbox-hardened|pid:[4026531836]|5376|721280
batched_in: T-6800
---
# Rust lanes share compiled crates: a shared compile cache (sccache, chained after a…
## Raw request
> PERF: Rust lanes share compiled crates: a shared compile cache (sccache, chained after a project's own RUSTC_WRAPPER) or one shared dependency build, so a lane does not build every registry crate cold; measured cold against warm on kith
> CONTEXT: the user, 2026-11-21: "it says the peak CPU usage on this session was 67 cores over 30 minutes, how is it that bad? why is it not fixed?"
> CONTEXT: measured 2026-11-21 18:36: load average 61.7 on 16 cores; kith's land --merged check had 24 Rust compiles queued (11 cores, each lane builds the workspace and its registry crates cold in its own target folder, no sccache installed); foreman's behind verify, a sentinel bisect and the session's own runs about 10 cores.
## Interpretation
Reading 1 (chosen): core.cargo_lane_env (core.py:2558) already adds the sccache wrapper when installed (cargo_wrapper core.py:2538-2555) and skips it when the project has its own wrapper. The missing piece is chaining after the project's own wrapper (the brief) and measuring cold against warm; sccache is not installed here, so the code must stay a no-op without it. Reading 2 (ruled out): installing sccache or one shared dependency build folder. Sampo installs nothing (core.py:2542), and T-4764 retired the shared folder because of cargo issue 12516 (core.py:2475-2477, 2509-2512).
## Assumptions (confidence)
## Acceptance criteria
- [ ] With a fake sccache on PATH and RUSTC_WRAPPER set by the project, cargo_lane_env returns a wrapper that runs sccache then the project's one; without sccache it returns what it did before — verify with `python3 plugin/tests/run.py test_cargo_lanes -k test_chain_after_project_wrapper`
- [ ] A project wrapper set in a cargo config (build.rustc-wrapper) chains the same way, and SAMPO_CARGO_SHARED=0 chains nothing — verify with `python3 plugin/tests/run.py test_cargo_lanes -k test_chain_config_wrapper_and_off_switch`
## Non-goals
## Approach (options → choice → why)
1) use what exists: keep cargo_wrapper as is and add a chain. When the project's wrapper is set and sccache is found, set CARGO_BUILD_RUSTC_WRAPPER to a small Sampo-owned shim script (state dir) that runs `sccache <project wrapper> rustc ...`. Likely outcome: kith's wrapper script is untouched and its builds share compiles. Fails if: the project's wrapper reads RUSTC_WRAPPER arguments in its own way, or cargo's `rustc -vV` probe is rejected by the shim.
2) do less: leave wrappers alone when a project's wrapper exists and only add the measured cold and warm note to `sampo lane` (lanes.py:4811). Fails if: kith keeps compiling cold, which is the stated pain.
3) Shared registry-crate folder through CARGO_HOME or a per-toolchain dependency build. Fails if: it is the T-4764 hazard again, lanes running each other's compiled code.
Choice 1 (60%): small and gated on sccache being installed; without it nothing changes, so the risk on this machine is nil, and the shim is Sampo's own file, not kith's.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first: test_cargo_lanes.test_chain_after_project_wrapper with a fake sccache script (copy the fake at test_cargo_lanes.py:205) and see it fail  <- CURRENT
2. [ ] In cargo_wrapper/cargo_lane_env, return the shim path when a project wrapper exists and sccache is found; write the shim atomically under state_dir
3. [ ] Update the brief text cargo_brief (lanes.py:3596) and the sccache hint (lanes.py:4811) to say it chains
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T00:43:21Z created
- 2026-11-22T01:17:01Z set tier=S
- 2026-11-22T01:17:09Z planned: it has criteria and steps
- 2026-11-22T01:17:10Z plan: files it changes: plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_cargo_lanes.py
- 2026-11-22T08:32:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5486.builder.md
- 2026-11-26T01:51:24Z batched into T-6800
## Follow-ups captured
