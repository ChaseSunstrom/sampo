---
id: T-5372
type: SECURITY
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/risk.py, plugin/lib/sampo/profile.py, plugin/lib/sampo/plugins.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/edit.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/settings.py, plugin/lib/fmguard.py, plugin/tests, docs/map, MASTER.md, CHANGELOG.md]
depends_on: [T-5378, T-5379]
source: discovered
created: 2026-11-19T14:25:14Z
updated: 2026-12-03T12:48:03Z
rival_at: 2026-11-19T14:31:06Z
rival_split: true
batched_in: T-6645
---
# SECURITY: audit every consent, trust or allowlist file read through c.state_dir()…
## Raw request
> SECURITY: audit every consent, trust or allowlist file read through c.state_dir() (guard, hooks, core, standing grants) for the T-2282 flaw: FOREMAN_STATE or FOREMAN_HOME set by a session relocates state, so a planted file there could count as the user's consent; list each reader and make the consent ones fail closed under an override
## Interpretation
Reading 1 (taken): an environment variable a session sets must never count as the user's consent. FOREMAN_STATE and FOREMAN_HOME (and SAMPO_HOME in the guard's marks) relocate every state read, so `FOREMAN_STATE=/tmp/x sampo …` run by the agent reads a planted trust.json, meta.json (standing yes, autonomy, approve_reads, risk_cap), ledger approval_granted events, risk_off.json, pause-stamp.json, profile standing autonomy and plugin-trust.json as if the user wrote them. Hooks are safe (their env comes from Claude Code); the CLI the session runs is not: guard_stored (cli.py ~1497), edit.py ~69, lanes.land_holds (~3211) and settings.py ~642 build their own guard Ctx from core.trusted() and meta standing. The 2026-11-19 recon (fm-recon, T-5372 log) lists each reader with file:line.
Reading 2: only block the agent from setting those env vars (a guard rule), leaving the readers as they are. Rejected alone: a script or child process the guard can't read still sets them; the readers must fail closed too.
A complete version has: every consent-bearing reader fails closed when core.state_overridden() (T-2282's helper) is True; PANIC also honours the real state's file under an override; legitimate overrides (bench, demo, selfgate's child gate, smithbench, the test suite) keep working, asking where they used to be granted; a guard rule asks before a Bash command sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME for sampo, fm or plugin code; tests per reader; the guard/core disagreement on SAMPO_HOME settled (core ignores it, the guard treats it as a state mark).
## Assumptions (confidence)
## Acceptance criteria
- [ ] With FOREMAN_STATE pointing at a folder holding a planted trust.json and a project meta.json with a standing core yes and autonomy full, the CLI-built guard context is neither trusted nor standing, and project_autonomy is not full — verify with `python3 plugin/tests/run.py test_state_override`
- [ ] Under an override selfgate.approved ignores a planted approval_granted event, risk ignores a planted risk_off.json, a planted pause-stamp, vetoes.json, profile autonomy and plugin-trust.json grant nothing, and a PANIC in the real state counts as paused — verify with `python3 plugin/tests/run.py test_state_override`
- [ ] The guard asks before a Bash command that sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME (inline prefix, export, env, declare) and runs sampo, fm or plugin code; the test runner's own runs are unaffected — verify with `python3 plugin/tests/run.py test_guard_sampo test_guard`
- [ ] The existing guard, selfgate, risk, prove, profile and plugin suites still pass — verify with `python3 plugin/tests/run.py test_guard test_guard_sampo test_selfgate test_risk test_prove test_profile test_profile_autonomy test_plugins`
## Non-goals
## Approach (options → choice → why)
1. use what exists: a guard rule only: the guard asks before a Bash command that sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME (inline prefix, export, env, declare) and runs sampo, fm or plugin code. Likely outcome: closes the agent's direct path in one place. Fails if: a script file, a Makefile or a child process sets the variable where the guard can't read it.
2. do less: route each consent reader through core.state_overridden() and fail closed (no trust, no standing yes, no autonomy above standard, no ledger approval, no risk_off, the real PANIC counts), with an in-process test seam the suite sets; no guard change. Likely outcome: a planted file grants nothing however the variable got set. Fails if: a legitimate override (bench, demo, selfgate's child gate) relied on consent; it then asks, the safe side.
3. Sign consent files with an HMAC keyed by a user-only secret in the real home. Likely outcome: robust under any relocation. Fails if: the session can read the key (same user), so it adds a secret to manage for no real gain.
Choice 2 (75%): the readers are where the decision is made, so failing closed there holds whatever set the variable; option 1's guard ask is added as a cheap second layer (step 3), not relied on.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests first: a new test_state_override module plants each consent file under a tmp FOREMAN_STATE or FOREMAN_HOME and asserts it grants nothing; a real-state PANIC counts  <- CURRENT
2. [ ] Route each consent reader through core.state_overridden() (T-2282) and fail closed, with an in-process test seam; settle SAMPO_HOME between core and the guard
3. [ ] Guard rule: ask before a Bash command sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME for sampo, fm or plugin code, with test_guard_sampo cases
4. [ ] Docs (MASTER.md, the files map), then the criteria modules
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T14:25:14Z created
- 2026-11-19T14:29:58Z set tier=L, depends_on=['T-2282'], scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/risk.py', 'plugin/lib/sampo/profile.py', 'plugin/lib/sampo/plugins.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/edit.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/settings.py', 'plugin/lib/fmguard.py', 'plugin/tests', 'docs/map', 'MASTER.md', 'CHANGELOG.md']
- 2026-11-19T14:30:41Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_state_override`
- 2026-11-19T14:30:42Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_state_override`
- 2026-11-19T14:30:43Z criterion 3 verify: `placeholder` → `python3 plugin/tests/run.py test_guard_sampo test_guard`
- 2026-11-19T14:30:44Z criterion 4 verify: `placeholder` → `python3 plugin/tests/run.py test_guard test_guard_sampo test_selfgate test_risk test_prove test_profile test_profile_autonomy test_plugins`
- 2026-11-19T14:30:44Z planned: it has criteria and steps
- 2026-11-19T14:30:46Z set status=planned
- 2026-11-19T15:41:28Z self-critique before approval: list every legitimate setter of FOREMAN_STATE / FOREMAN_HOME / SAMPO_HOME (grep plugin/ and scripts: bench, genesis/kalevala sandboxes, exams, selfgate's child gate, sampo run, tests' helpers) and show each either needs no consent or now asks on the safe side without stalling a headless run; a headless child that would stall must get its consent passed explicitly (an argument or a process-level seam), never by reading the moved state dir. Build on T-2282's lane (core.state_overridden, prove._state_is_real) by merging branch worktree-agent-a4f95aa7a08ccbdc6 first.
- 2026-11-19T16:28:40Z set approved=True
- 2026-11-19T16:30:00Z slice: T-5378 Consent readers fail closed under a state override (A)
- 2026-11-19T16:30:01Z slice: T-5379 Guard asks before state env set (B)
- 2026-11-19T16:30:02Z set depends_on=['T-5378', 'T-5379']
- 2026-11-26T01:50:00Z batched into T-6645
- 2026-12-03T12:48:03Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
- [ ] FIX: SECURITY: selfgate.py replay writes its tmp file without O_NOFOLLOW (line ~584), so a planted symlink at that path can redirect the write; pre-existing, found in the T-7047 review. @plugin/lib/sampo/selfgate.py (f-90c1a862 discovered)
- [ ] FEATURE: FEATURE: Build the standing-direction checks: plugin/tests/test_standing_directions.py with one runnable check per direction recorded from T-6611 (GIL design constraint T-3136; direction from all user messages T-3838; no 5-hour window for … (f-d075c9ae followup) — whole text: audits/T-5372.finding-d075c9ae.md
- [ ] FIX: edit.py _write writes its first argument, but SINK_FUNCS indexes the second, so the walk checks the pre-edit text (T-5033 maintainer, low) (f-f3e5e764 discovered)
- [ ] FIX: FIX: the T-6925 host-kill guard breaks 35 test_guard cases that passed before it (141 failing at HEAD, 53 before the first host-kill commit f3ab7b645): eval "$(command echo ls)" is refused as system, and cd, heredoc, credential-read, write… (f-edf60090 discovered) — whole text: audits/T-5372.finding-edf60090.md
- [ ] FIX: T-3767 follow-up: map every e2e script in plugin/tests/e2e/ to the files it exercises from recorded reads, not by hand (T-6676 step 3 hand-maps only roundtrip.py) (f-8e5c021f discovered)
- [ ] FIX: FIX: plugin/tests/e2e/roundtrip.py has no test_ functions, so pytest collects nothing and exits 5; give it a wrapper test (f-b4f11209 discovered)
- [ ] FIX: FIX: plugin/tests/test_lane_sync.py Land::test_land_syncs_a_docs_only_conflict_and_trains_it is flaky: its brief is not 'done' (active) in about 2 of 5 full-file runs, on the committed HEAD too, and passes alone (T-4349 review) (f-064a054b discovered)
- [ ] CLEAN: CLEAN: T-6670 review: _brace_alts duplicates the brace expander in _first_brace and _braces (fmguard.py:854, 3801); keep one (f-67943be4 followup)
- [ ] CLEAN: plugin/lib/fmguard.py:10224 has a second _mask_quotes with a different quoting reading; merge it with hooks._mask_quotes (one helper) or cross-reference (f-0f7c62ff discovered)
- [ ] CLEAN: Split the foreman/T-5379 lane so each guard task (T-5379, T-7540, T-7914, T-7852) lands alone: its commits edit one fmguard.py (f-0dd2fe4f followup)
## Recon
fm-recon 2026-11-19 (read-only; verify each line before relying on it):
HIGH
- core.trusted() reads trust.json (core.py:752-762); feeds ctx.trusted, so fmguard.check skips a core block when _trust_covers holds (fmguard.py:253-254). CLI-built Ctx: cli.py:1497 guard_stored, edit.py:69, lanes.py:3211 land_holds (every trunk move), settings.py:642. Hooks (hooks.py:3803) read the hook's own env: safe.
- project meta.json via core.read_meta (core.py:3030), p.dir under state_dir()/projects (core.py:541, find_project core.py:3157): standing (fmguard.py:253; cli.py:1497, edit.py:68, lanes.py:3210), autonomy (needs_approval core.py:5776-5809), approve_reads (hooks.py:4358), posture (hooks.py:91), paused (hooks.py:1860), risk_cap (risk.py:33). A planted project dir under an override is found by find_project through all_projects().
- selfgate.approved (selfgate.py:516-532) reads approval_granted ledger events (allow core counts as the user's yes); ledger_events (core.py:3850) chain check not verified.
- code.toml / models.json / tui.toml under foreman_home() (smith.py:5951, models.py:328): code.toml runner templates are shell commands sampo code runs (smith.py:404); guard protects them only under the real homes (fmguard.py:130-131). Not traced: the sampo code execution path.
MEDIUM
- risk_off.json (risk.py:39-47, 71): turns the risk-budget brake off; user-only (risk.py:4).
- PANIC (core.panicked core.py:782-793): under an override a real pause reads as not paused (serve.py:287, night.py:446); also forces autonomy standard (core.py:5798).
- pause-stamp.json (core.py:803-836): a planted stamp makes a user pause read as the session's own.
- vetoes.json (core.py:6587-6598): a planted file removes vetoes; sampo vetoes rm is user-only (fmguard.py:59).
- profile/settings.json standing autonomy (profile.py:48, 397-406) feeds project_autonomy (core.py:5793).
- plugin-trust.json (plugins.py:510-540).
Notes: legitimate overrides: bench.py:105, demo.py:181, selfgate.py:114, smithbench.py:102, the test suite; the sandbox fallback (core.py:489-493) moves state with no env var and must stay allowed. fmguard.py:9399 lists SAMPO_HOME as a state mark but core.foreman_home() ignores SAMPO_HOME (only py.py:17 honours it). core.trusted() has no override test.
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a code audit plus a hardening change. Enumerate every caller of `state_dir()` (in `plugin/lib/fmguard.py`, `fmhooks.py`, `fmcore.py`, and the standing-grants reader) and classify each as consent/trust/allowlist or plain state. The consent ones must refuse to honor files under a `FOREMAN_…
- Audit only: produce the reader list with classifications and findings, change no code. The "make the consent ones fail closed" clause argues against this, but it is the smaller scope if the user wants a report first.
- Root-cause fix at the resolver: change `state_dir()` itself, or add a second `trusted_state_dir()` that ignores env overrides for consent. This could be read as the whole task, with the per-reader list as supporting evidence.
- Broader threat model: the env override is one vector. Symlinked state dirs, a writable parent directory, or `.sampo/` content inside the repo under audit could also plant consent files. This reading widens the audit beyond the env variables named in T-2282.
Approaches:
- Add a `consent_dir()` helper next to `state_dir()` in `fmcore.py`. It resolves from the real user home (`pwd`/`~` for the uid, not env). Switch only the consent/trust/allowlist readers (guard decisions, hook allowlists, standing grants) to it, and leave ordinary state on `state_dir()`.
- Keep a single `state_dir()` and add an `overridden()` check. Each consent reader calls it and returns deny or empty when it is true, unless the override is explicitly trusted (for example, the file is owned by the uid, mode 0600, and the dir is outside the session's writable roots). This is a small…
- Make the audit mechanical first: grep for `state_dir(` across `plugin/lib/` and `plugin/lib/sampo/`, plus indirect uses such as `os.environ["FOREMAN_STATE"]` and `FOREMAN_HOME`, and write the classified table into the T-2282 task file under `.sampo/tasks/`. Then patch, so the fix is checked against…
- Enforce it structurally: a test in `plugin/tests/` that sets `FOREMAN_STATE` to a temp dir containing a forged grant or allowlist file and asserts the guard still denies. Parametrize it over every consent reader found, so a new reader that skips the helper fails the suite.
Failure modes:
- Missed readers: consent paths built from `FOREMAN_HOME` directly, cached at import time in `fmhooks.py`, or read by the native `plugin/native/crates/sampo-fast/src/main.rs` and the `fm` and `sampo` shell wrappers, which a Python-only grep for `state_dir()` won't find. The fast hook path could still…
- Fail-open on error: a consent reader that catches an exception or a missing file and returns "allowed" or the default grant. Ignoring the override must produce deny, not a fallback to a different readable path.
- Misclassification: treating a file as plain state when it affects trust (for example a session-written approvals cache that later feeds a standing grant). Legitimate uses of the override (`plugin/tests/run.py`, `bench_hooks.py`, `roundtrip.py` fixtures, `fm replay`) would then break, or be silently…
- A hardened resolver that checks the env var at call time but not at write time: a session can still write a grant into the real state dir through a different tool, so the fix only moves the hole, and `fm doctor` still reports clean.
## Dissent
- [x] rival reading: Likeliest: a code audit plus a hardening change. Enumerate every caller of `state_dir()` (in `plugin/lib/fmguard.py`, `fmhooks.py`, `fmcore.py`, and the standing-grants reader) and classify each as consent/trust/allowlist or plain state. The consent ones must refuse to honor files under a `FOREMAN_… — answered: adopted: the plan is the audit (Recon section) plus the fail-closed change and the guard layer
- [x] rival reading: Audit only: produce the reader list with classifications and findings, change no code. The "make the consent ones fail closed" clause argues against this, but it is the smaller scope if the user wants a report first. — answered: rejected: the request says make the consent readers fail closed, not only list them
- [x] rival reading: Root-cause fix at the resolver: change `state_dir()` itself, or add a second `trusted_state_dir()` that ignores env overrides for consent. This could be read as the whole task, with the per-reader list as supporting evidence. — answered: rejected: a resolver that ignores env makes tests and bench write or read the user's real consent files; failing closed under state_overridden keeps them apart
- [x] rival reading: Broader threat model: the env override is one vector. Symlinked state dirs, a writable parent directory, or `.sampo/` content inside the repo under audit could also plant consent files. This reading widens the audit beyond the env variables named in T-2282. — answered: rejected for this task: the env override is the named vector; symlinked parents and repo-held task files are captured as T-5373
- [x] rival approach: Add a `consent_dir()` helper next to `state_dir()` in `fmcore.py`. It resolves from the real user home (`pwd`/`~` for the uid, not env). Switch only the consent/trust/allowlist readers (guard decisions, hook allowlists, standing grants) to it, and leave ordinary state on `state_dir()`. — answered: rejected: same as the resolver reading: a consent_dir from the real home makes tests touch the user's real files, and HOME is an env var too
- [x] rival approach: Keep a single `state_dir()` and add an `overridden()` check. Each consent reader calls it and returns deny or empty when it is true, unless the override is explicitly trusted (for example, the file is owned by the uid, mode 0600, and the dir is outside the session's writable roots). This is a small… — answered: adopted in part: the overridden check in each consent reader; the owned-by-uid and 0600 exception is rejected, since the agent runs as the same uid and can write such a file
- [x] rival approach: Make the audit mechanical first: grep for `state_dir(` across `plugin/lib/` and `plugin/lib/sampo/`, plus indirect uses such as `os.environ["FOREMAN_STATE"]` and `FOREMAN_HOME`, and write the classified table into the T-2282 task file under `.sampo/tasks/`. Then patch, so the fix is checked against… — answered: adopted: step 1 starts with a grep inventory of state_dir and foreman_home readers, checked against the Recon list and logged on the brief
- [x] rival approach: Enforce it structurally: a test in `plugin/tests/` that sets `FOREMAN_STATE` to a temp dir containing a forged grant or allowlist file and asserts the guard still denies. Parametrize it over every consent reader found, so a new reader that skips the helper fails the suite. — answered: adopted: test_state_override is parametrized over every consent reader, and a reader of a consent file name that skips the helper fails the suite (the shape of test_private_terms' reader classificati…
- [ ] HIGH: Fail-closed is keyed on `core.state_overridden()`, but legitimate overrides (bench, demo, selfgate's child gate, smithbench, tests) are indistinguishable from a hostile one, and the plan's "in-process test seam the suite sets" is an in-process flag. If it's a plain env var or a module global …
- [ ] HIGH: The audit is the deliverable ("list each reader"), but the plan has no enumerated list. It relies on a recon log and file:line numbers that will drift, and the plan starts with tests for readers it assumes. Readers added later, or ones the recon missed (plugin-trust.json, vetoes.json, profile…
- [ ] HIGH: "Hooks are safe (their env comes from Claude Code)" is an unchecked assumption. A hook inherits the environment of the Claude Code process, but the session can influence it indirectly (a `.envrc`, settings `env`, shell rc, a project `.claude/settings.json` env block). Excluding hooks from the…
- [ ] MEDIUM: Failing closed on "approval_granted ledger events" and "standing yes" under an override breaks any flow that legitimately relocates state, and "it then asks" may mean prompts in non-interactive runs (selfgate child gate, smithbench, bench), which may hang or fail. The plan says this is acce…
- [ ] MEDIUM: Settling SAMPO_HOME is stated but not decided: "core ignores it, the guard treats it as a state mark". That is a behaviour change if anything relies on SAMPO_HOME relocating state, and an inconsistency is itself a bypass (guard thinks the state is real, core reads elsewhere, or vice versa).…
- [ ] MEDIUM: The guard rule (step 3) matches inline prefix, export, env and declare, but the plan itself concedes scripts, Makefiles and child processes evade it, and it also misses `os.environ[...]=`, `python -c`, `sudo env`, `cd`+`HOME` tricks, and `HOME=` overrides if state derives from `~`. Treat it…
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: Fail-closed is keyed on `core.state_overridden()`, but legitimate overrides (bench, demo, selfgate's child gate, smithbench, tests) are indistinguishable from a hostile one, and the plan's "in-process test seam the suite sets" is an in-process flag. If it's a plain env var or a module global …
- HIGH: The audit is the deliverable ("list each reader"), but the plan has no enumerated list. It relies on a recon log and file:line numbers that will drift, and the plan starts with tests for readers it assumes. Readers added later, or ones the recon missed (plugin-trust.json, vetoes.json, profile…
- HIGH: "Hooks are safe (their env comes from Claude Code)" is an unchecked assumption. A hook inherits the environment of the Claude Code process, but the session can influence it indirectly (a `.envrc`, settings `env`, shell rc, a project `.claude/settings.json` env block). Excluding hooks from the…
- MEDIUM: Failing closed on "approval_granted ledger events" and "standing yes" under an override breaks any flow that legitimately relocates state, and "it then asks" may mean prompts in non-interactive runs (selfgate child gate, smithbench, bench), which may hang or fail. The plan says this is acce…
- MEDIUM: Settling SAMPO_HOME is stated but not decided: "core ignores it, the guard treats it as a state mark". That is a behaviour change if anything relies on SAMPO_HOME relocating state, and an inconsistency is itself a bypass (guard thinks the state is real, core reads elsewhere, or vice versa).…
- MEDIUM: The guard rule (step 3) matches inline prefix, export, env and declare, but the plan itself concedes scripts, Makefiles and child processes evade it, and it also misses `os.environ[...]=`, `python -c`, `sudo env`, `cd`+`HOME` tricks, and `HOME=` overrides if state derives from `~`. Treat it…
Verdict: revise — the reader-level approach is right, but the test seam must be unreachable from the agent, the reader inventory must be explicit and enforced, and hooks shouldn't be assumed safe.
