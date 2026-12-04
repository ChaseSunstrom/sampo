---
id: T-6662
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/moonscale.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_session.py, plugin/tests/test_train.py, plugin/tests/test_moonshot.py, plugin/tests/test_served_context.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:12Z
updated: 2026-12-02T16:29:21Z
asked: derived
batch: [T-3557, T-4523, T-4763, T-4770, T-4803, T-4866, T-4873, T-5429]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_served_context.py plugin/tests/test_cargo_lanes.py -q, python3 -m pytest plugin/tests/test_lane_cargo_target.py -q, cargo build --manifest-path plugin/native/Cargo.toml]
rival_at: 2026-12-02T11:15:21Z
rival_split: true
---
# Batch: SessionStart loses its whole context wh…; FIX: T-4519 left one part of its criter…; Fix kith cargo build collisi…
## Raw request
> T-3557: FIX: SessionStart loses its whole context when the project lock stays busy past its retry (the heartbeat block raises LockTimeout out of session_start): skip only the heartbeat writes and still inject the session context (found in T-3535)
> T-4523: FIX: T-4519 left one part of its criterion out: a new project that starts at full autonomy from the machine profile should also start with drive on (kith had drive on only after the user's 'go full auto'); read drive the same way, with the project's own setting winning
> T-4763: fix kith cargo build collision
> 
> foresight (a model's prediction, unverified by the user): the user would otherwise say "Why are you still waiting for my approval when you have full autonomy to act?"
> T-4770: Disable fm-risk feature
> 
> foresight (a model's prediction, unverified by the user): the user would otherwise say "Turn off the fm-risk feature."
> T-4803: Turn off fm-risk feature
> 
> foresight (a model's prediction, unverified by the user): the user would otherwise say "How do we turn off the fm-risk feature?"
> T-4866: fix manual lane train to respect checks
> 
> foresight (a model's prediction, unverified by the user): the user would otherwise say "Don't wait for the reports; fix the hold so manual `sampo lane train` respects passing checks immediately."
> T-4873: Fix T-4747 round 7 and prove
> 
> foresight (a model's prediction, unverified by the user): the user would otherwise say "Fix the first two issues, add the tests, and land it so I can see the proof."
> T-5429: FIX: sampo genesis moonshot grow --keep 10000 (a multi-day run) exits 3 on one 'lock busy' of the project state (another verb held it 7 s, 2026-11-19 02:07), dropping the whole fill; a long-running verb should wait and retry a busy lock (bounded), not end the run
## Interpretation
Reading 1 (chosen): four members whose cause is concrete in the code today, planned and gated together: T-3557 (session_start takes the project lock with _lock_retry at plugin/lib/sampo/hooks.py:1172, inside session_start at :1110, with no catch around it, so a LockTimeout from the second wait ends SessionStart and the context is lost), T-4523 (a new project's meta sets drive True at plugin/lib/sampo/core.py:3851 with no read of the machine's standing autonomy; project_autonomy at core.py:7308 is the pattern to follow, reading profile.standing_autonomy at plugin/lib/sampo/profile.py:397, with the project's own setting winning), T-5429 (grow's store lock waits LOCK_WAIT, 5.0 s, at plugin/lib/sampo/moonscale.py:914 and raises Busy, so a holder that keeps the lock 7 s ends the run), and T-4866 (manual lane train must take passing checks at once; its entry point is not yet located by name in train.py or lanes.py, so its first step locates it). Reading 2 (ruled out): all eight members in one plan and one gate run. Ruled out for the other four: T-4763 ('fix kith cargo build collision') gives no symptom to reproduce; T-4770 and T-4803 are one request (turn off the fm-risk feature), a switch only the user can write, so an agent's call is refused; T-4873 cites review round 7 of T-4747, whose findings are not in this brief. Those stay open for their own plans.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3557: a busy project lock at SessionStart skips the heartbeat writes and still injects the session context — verify with `python3 plugin/tests/run.py test_session -k SessionStartKeepsContext`
- [ ] T-4523: a new project at full standing autonomy starts with drive on, and the project's own drive setting wins over the standing read — verify with `python3 plugin/tests/run.py test_session -k StandingDriveRead`
- [ ] T-4866: a manual sampo lane train respects passing checks at once and does not wait on reports — verify with `python3 plugin/tests/run.py test_train -k ManualTrainRespectsChecks`
- [ ] T-5429: a moons grow retries a busy project lock with a bound and does not end the run on one busy try — verify with `python3 plugin/tests/run.py test_moonshot -k GrowRetriesBusyLock`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: fix each member at its existing seam: the _lock_retry call in session_start (hooks.py:1172) for T-3557, the drive default in the new-project meta (core.py:3851) read through profile.standing_autonomy() as project_autonomy does, the grow store-lock wait (moonscale.py:914) for T-5429, and the manual lane train path for T-4866 once located; likely outcome: four criteria each red first, then green, one gate run for the batch. Option 2: do less: fix only T-3557 and T-5429, which have verified seams, leave T-4523 to its criterion test as evidence of the drive read, and defer T-4866 until its path is located in its own plan; likely outcome: two members change code, one closes on its test run, and one becomes a captured task. Option 3: one shared lock-retry helper in core.py used by every verb and hook: fails if: the helper changes the wait for every verb, so hot-path lock waits grow and the speed budget regresses; likely outcome: a wider change than four members need and a timing run to read. Choice 1 (60%): each of the first three members has a verified seam and its own test class, so each criterion fails until its own test passes and no shared timeout moves. T-4866 is the one member whose seam was not located, so its step locates it first and falls back to Option 2 for that member alone.
## Risks and rollback
Standing autonomy could flip drive for projects that exist now: only new projects read the default, and a project's own drive setting always wins. T-4523 may already pass on arrival, since core.py:3851 sets drive True for every new project; its red test must pin the case the code gets wrong (a project whose own setting is off, or standard autonomy), or the member closes as covered with that run as evidence. A bounded lock retry in moonscale.py must not hide a real stuck holder: the retry is bounded and then fails loudly with Busy. The SessionStart change keeps the single heartbeat retry and its _lock_busy note (hooks.py:624). Rollback: revert the edits; the red tests stay as the record.
## Execution prompt
## Steps
1. [ ] Red first: write SessionStartKeepsContext and StandingDriveRead in test_session (class Session, plugin/tests/test_session.py:36), ManualTrainRespectsChecks in test_train and GrowRetriesBusyLock in test_moonshot; run each with its -k and confirm each fails. A member whose test passes on arrival is closed with that run as evidence, not fixed.  <- CURRENT
2. [ ] T-3557: in plugin/lib/sampo/hooks.py session_start (:1110), wrap the _lock_retry call at :1172 so a LockTimeout skips only the heartbeat writes (logged through _lock_busy at :624) and the context still injects; run python3 plugin/tests/run.py test_session -k SessionStartKeepsContext until it passes.
3. [ ] T-4523: in plugin/lib/sampo/core.py's new-project meta (:3851), read profile.standing_autonomy() (plugin/lib/sampo/profile.py:397) for the drive default, the project's own setting winning; run python3 plugin/tests/run.py test_session -k StandingDriveRead until it passes.
4. [ ] T-5429: in plugin/lib/sampo/moonscale.py grow (:914), give the store lock a bounded second wait before Busy, as _lock_retry does for the hooks; run python3 plugin/tests/run.py test_moonshot -k GrowRetriesBusyLock until it passes.
5. [ ] T-4866: locate the manual sampo lane train path with a grep for the verb's handler in plugin/lib/sampo/lanes.py and train.py; if found, make its pass take the checks' verdict at once and run python3 plugin/tests/run.py test_train -k ManualTrainRespectsChecks; if not found in one search, capture it as a follow-up task and leave this member open.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:12Z created
- 2026-11-29T14:25:48Z planning pass: fill refused: verify `python -m pytest -q tests -k 'session_start_busy_lock'` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T14:58:23Z planning pass: fill refused: verify `python -m pytest -q -k session_start_lock_busy` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:29:30Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T15:29:37Z planning pass: scope plugin/lib/sampo/session.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/fastbuild.py, plugin/lib/sampo/lanes.py, plugin/native/crates/sampo-fast/build.rs, plugin/native/Cargo.toml
- 2026-12-01T05:44:25Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_served_context.py', 'plugin/tests/test_session.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_train.py', 'plugin/lib/sampo/moonscale.py', 'plugin/tests/test_moonshot.py']
- 2026-12-01T08:37:59Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/moonscale.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_session.py', 'plugin/tests/test_train.py', 'plugin/tests/test_moonshot.py', 'plugin/tests/test_served_context.py']
- 2026-12-02T16:29:21Z planning pass: wrote dissent from one model call
## Follow-ups captured
- [ ] CLEAN: rebuild plugin/native sampo-fast after hooks.py changed (it is in build.rs WATCHED; a stale binary sends Read/Agent PreToolUse to Python) and record NUMBERS for the hot path (f-1b635c03 discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- The request is a batch of seven separate tickets, not one task. The likeliest intent is to fix each in turn. T-4770 and T-4803 are duplicates (turn off fm-risk), and T-4763 is vague ("kith cargo build collision") and needs a cause found before it can be fixed.
- T-3557 and T-5429 are both lock-busy handling bugs. They may want one shared fix: a bounded wait-and-retry helper in the project-lock code in `plugin/lib/sampo/core.py`, used by `session_start` in `plugin/lib/sampo/hooks.py` and by the `genesis moonshot grow` verb in `plugin/lib/sampo/cli.py`. They…
- "Disable fm-risk" could mean a default-off config or feature flag. It could mean removing the hook or gate wiring in `plugin/lib/fmguard.py` or `plugin/lib/fmcli.py`. It could also mean a per-project switch the user flips. T-4803 phrases it as a question ("how do we turn off"), so a documented swit…
- T-4866 and T-4873 touch lane and train code (`plugin/lib/sampo/lanes.py`, `train.py`). The first is about the manual `sampo lane train` hold ignoring passing checks. The second is "T-4747 round 7", which refers to review findings in `.sampo/tasks/` that I haven't read. T-4523 is a defaults change: …
Approaches:
- Lock handling (T-3557, T-5429): add one `acquire_with_retry(timeout, backoff)` next to the lock code in `core.py` that raises `LockTimeout` only after the bound. In `hooks.py:session_start`, catch `LockTimeout` around only the heartbeat write block and fall through to context injection. In the `gro…
- fm-risk (T-4770, T-4803): grep for `fm-risk` and `fm_risk` to find where it is registered, then change its default to off in one place. Gate each call site behind that flag and leave the code in place, so it can be turned back on. Document the switch in `CHANGELOG.md` or the docs so the "how do we …
- Autonomy and drive (T-4523): find where T-4519 resolves autonomy from the machine profile, and resolve drive through the same function. Precedence is project setting, then profile full autonomy implying drive on, then the existing default. Test the three precedence cases.
- Lane train and the kith build (T-4866, T-4763): in `lanes.py` or `train.py`, evaluate the hold against current check state when `sampo lane train` runs manually, not only against reports. For T-4763, reproduce the collision first (probably two crates or targets with the same name, or a shared `targ…
Failure modes:
- The shared retry helper stalls SessionStart. A bound long enough for `grow` would blow the hook's latency budget, which `plugin/tests/bench_hooks.py --runs 20` measures. SessionStart needs a short bound, or no wait, while `grow` needs a long one.
- The `session_start` fix catches `LockTimeout` too broadly. If the try block wraps context injection as well, real errors are swallowed. If a heartbeat lock is held across the injection step, the injected context can still be lost.
- The drive default flips for existing projects. If an unset project setting is read as "not set" in one place and "off" in another, projects with explicit drive off are overridden, or full-autonomy machines get drive on where the user had it off. Precedence must distinguish absent from false.
- T-4747 round 7 and T-4763 are underspecified, and I could "fix" the wrong thing. The "first two issues" in the foresight line refer to a review I haven't seen. The lane-train fix could also bypass a hold that exists for a reason, so it should only skip waiting on reports when the checks are actuall…
## Dissent
- [x] rival reading: "Disable fm-risk" could mean a default-off config or feature flag. It could mean removing the hook or gate wiring in `plugin/lib/fmguard.py` or `plugin/lib/fmcli.py`. It could also mean a per-project switch the user flips. T-4803 phrases it as a question ("how do we turn off"), so a documented swit… — answered: rejected: T-4770 and T-4803 are excluded from this plan (Reading 2 rules them out); the switch the user means is theirs to choose. Rival: 'Disable fm-risk' could mean a default-off config or feature …
- [x] rival approach: fm-risk (T-4770, T-4803): grep for `fm-risk` and `fm_risk` to find where it is registered, then change its default to off in one place. Gate each call site behind that flag and leave the code in place, so it can be turned back on. Document the switch in `CHANGELOG.md` or the docs so the "how do we … — answered: rejected: same as #1. A default-off change in one place is a candidate for the user's own plan once the switch is chosen, and nothing in this batch changes an fm-risk default. Rival: fm-risk (T-4770,…
- [x] rival approach: Autonomy and drive (T-4523): find where T-4519 resolves autonomy from the machine profile, and resolve drive through the same function. Precedence is project setting, then profile full autonomy implying drive on, then the existing default. Test the three precedence cases. — answered: adopted: the drive default in the new-project meta (core.py:3851) resolves by precedence: the project's own setting, then profile full autonomy implying drive on, then the existing default. The Stand…
- [x] rival approach: Lane train and the kith build (T-4866, T-4763): in `lanes.py` or `train.py`, evaluate the hold against current check state when `sampo lane train` runs manually, not only against reports. For T-4763, reproduce the collision first (probably two crates or targets with the same name, or a shared `targ… — answered: adopted: for T-4866, the hold is evaluated against current check state when sampo lane train runs manually. rejected: T-4763 (kith cargo build collision) is excluded from this plan, because it gives …
