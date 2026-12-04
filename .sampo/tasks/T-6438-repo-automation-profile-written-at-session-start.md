---
id: T-6438
type: FEATURE
tier: L
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T16:02:44Z
updated: 2026-12-04T00:54:38Z
asked: verbatim
inferred_deps: [T-6197]
inferred_why: T-6197: named in its request
rival_at: 2026-12-04T00:54:38Z
rival_split: true
---
# Repo automation profile written at session start, like /init: for each extension point…
## Raw request
> Repo automation profile written at session start, like /init: for each extension point where Sampo can't know the right answer for a repo (test command and affected-test map, build/cache dirs, lane setup/teardown, runner pre/post steps, gate commands, merge drivers, health probes, ambiguous hooks), the orchestrator (Haiku card) fills one small declarative template (.sampo/automations.toml) from the repo once, each entry with a dry-run check. Sampo runs the entries automatically, falls back to built-in defaults when one fails, records each failure, and a failure re-drafts only that entry. General for any repo or language; zero per-turn context (agents see at most one line); entries cached and only re-checked when their input files change. Part of T-6197 (adapters). User 2026-11-25: 'the ability to insert a template that the orchestrator or something can make at the start of a session (similar to claude init), to have things run automatically, etc. so we don't need to know every possible solution to every possible problem'
## Interpretation
Reading 1 (chosen): a per-repo declarative file .sampo/automations.toml, drafted once at session start by a Sampo card (any orchestrator or model can fill it), one entry per extension point (test command, affected-test map, build and cache dirs, lane setup and teardown, runner pre and post steps, gate commands, merge drivers, health probes), each entry carrying a dry-run check; Sampo runs the entries itself, falls back to its built-in default when an entry fails, records the failure, and re-drafts only that entry; entries are cached by a hash of their input files and re-checked only when those change; agents see at most one line. Reading 2 (ruled out): a hand-written adapter per language (T-6197's original shape), because the user asked for a template Sampo fills so it need not know every answer in advance. Reading 3 (ruled out): a Claude Code feature like /init, because the steer says it is harness-agnostic and read by headless runs too.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the template parses and validates: an entry has a point from the known list, a command, a dry-run command and input globs; an unknown point, a missing dry-run, an absolute path outside the repo or a duplicate name is refused with a message naming the entry — verify with `python3 plugin/tests/run.py test_automations -k Template`
- [ ] an entry runs only after its dry-run passed; a failing entry or failing dry-run falls back to the built-in default, records the failure (entry, command, exit, first output lines) and marks only that entry for re-draft; the other entries keep running — verify with `python3 plugin/tests/run.py test_automations -k Fallback`
- [ ] an entry's check result is cached against a hash of its input files and the command text, and is re-run only when one of them changes; an unchanged repo spends no subprocess on a second resolve — verify with `python3 plugin/tests/run.py test_automations -k InputCache`
- [ ] sampo automations draft fills one entry or all of them from the repo through the model card automations-draft (any model or orchestrator, no Claude-only call), validates and dry-runs the result before writing, and re-drafts only a failed entry while leaving good ones byte for byte — verify with `python3 plugin/tests/run.py test_automations -k Draft`
- [ ] the existing consumers read the file: sampo check gates, the affected-test map, lane setup and teardown and build and cache dirs each call automations.resolve(point) and keep today's behaviour when no file or entry exists — verify with `python3 plugin/tests/run.py test_automations -k Wired`
- [ ] a fixture matrix of Python, Rust, JS/TS and Go repos, each with no Sampo-specific files, drafts a valid profile (canned model output) and runs its gate and lane-setup entries to a pass, with no foreman path assumed — verify with `python3 plugin/tests/run.py test_automations -k FixtureMatrix`
- [ ] agents see at most one line: SessionStart carries one line of at most 160 characters (entry count, failing count, or the single draft nudge when no file exists), nothing per turn, and no line when the file is absent and drafting is switched off — verify with `python3 plugin/tests/run.py test_automations -k SessionLine`
- [ ] general for any repo or language and the adapter mechanism for T-6197: a repo of an unlisted language (an invented toolchain whose files match no built-in detector) gets a working gate and lane-setup entry from the same template with no code change, and a coverage table maps each lane-chain assumption T-6197 lists (test runner, dependents map, build and bytecode caches, merge drivers, known-red records) to an automations point or a named gap — verify with `python3 plugin/tests/run.py test_automations -k General`
- [ ] part of T-6197 (adapters): a coverage table in sampo automations show --coverage maps each lane-chain assumption T-6197 lists (test runner, dependents map, build and bytecode caches, merge drivers, known-red records, lane setup and teardown, health probes) to an automations point, and a point with no consumer yet is printed as a named gap, never silently missing — verify with `python3 plugin/tests/run.py test_automations -k Coverage`
- [ ] so we do not need to know every possible solution to every possible problem (no case list to maintain): when a built-in default fails on a repo that has no entry for that point, Sampo records the failure and queues exactly one entry to draft for that point; the re-draft prompt carries the recorded failure text, and an entry whose redraft also fails stays on the built-in default after three attempts and is reported once, never looped — verify with `python3 plugin/tests/run.py test_automations -k SelfRepair`
## Non-goals
## Approach (options → choice → why)
Option 1: new module sampo/automations.py (parse, validate, input-hash cache, dry-run, run with fallback, failure ledger, per-entry re-draft) plus a `sampo automations` verb (show, draft, check, run, set) plus a model card `automations-draft` that fills one entry, then wire the consumers that already exist (gates, affected map, lane setup and teardown, cache dirs) through one `automations.resolve(point)` call; likely outcome: one clear seam, every consumer keeps its built-in default as the fallback, the draft is any model's job. Option 2: use-what-exists: extend project meta (checks, check_paths, affected_by, ambient) with a few new keys and a drafter that writes them via `sampo check add`; likely outcome: no new file, but no dry-run per entry, no input-hash cache, no per-entry failure record, and nothing shared with another clone or headless run since meta is machine-local state. Option 3: do-less: only a drafter that writes .sampo/automations.toml with nothing reading it; fails if: the file is dead (exists, not used, not effective) and the user's ask that Sampo runs the entries automatically is unmet. Option 4: generate a different config per language and ship hand-made adapters; fails if: any language or repo outside the matrix (the very problem) has no adapter, and every new case costs a code change. Choice 1 (80%): one module with a generic resolve(point) seam gives the declarative file, safe fallback and one-entry re-draft, and reuses the card runner, the project meta and sync mirror; the consumers not yet in the code (merge drivers, health probes, runner pre and post) get the same resolve() API and a captured follow-up each, so no extension point needs the file format to change.
## Risks and rollback
Risks: a drafted command is wrong or unsafe (mitigated by the per-entry dry-run, the confined runner for the draft card, and the fallback to the built-in default on any failure); a stale cache hides a changed repo (the key is the entry text plus a hash of its input files); a profile committed in the repo runs a command from a clone nobody reviewed (entries run only after the profile was shown once, and the guard rules still apply; no entry may write outside the repo or lane). Rollback: delete .sampo/automations.toml or run sampo automations off, and every consumer returns to its built-in default, since resolve() falls back whenever no entry exists; the module is additive and no consumer changes behaviour without an entry.
## Execution prompt
## Steps
1. [ ] RED first: plugin/tests/test_automations.py with the seven test classes (Template, Fallback, InputCache, Draft, Wired, FixtureMatrix, SessionLine) all failing; write the plan's design into the module docstring after the tests exist  <- CURRENT
2. [ ] plugin/lib/sampo/automations.py: TOML template (stdlib tomllib read, a small writer that keeps one entry's text separate), validation, point registry, input-hash cache in project state, dry-run, resolve(point) with fallback to the caller's built-in default, failure record and per-entry re-draft mark; sync mirrors the file but never the cache or failure records
3. [ ] `sampo automations` verb in cli.py (show, check, run POINT, draft [--entry NAME], set NAME with the entry from stdin or --file so any orchestrator can fill it) and plugin/cards/automations-draft (model card with prompt, output schema and check.py that dry-runs the entry in the confined runner)
4. [ ] wire the existing consumers through resolve(): sampo check gates and the affected map, lane setup and teardown, build and cache dirs; each keeps its built-in default as the fallback and is unchanged with no file
5. [ ] SessionStart one-line summary and the draft nudge; the fixture matrix for Python, Rust, JS/TS and Go
6. [ ] docs: SAMPO.md section and the plugin README line; capture one follow-up task each for the points with no consumer yet (merge drivers, health probes, runner pre and post steps) with sampo capture --source discovered
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T16:02:44Z created
- 2026-11-25T16:03:57Z steer: harness-agnostic, not Claude-specific: the drafter is any orchestrator or model (Claude Code, Codex, Gemini CLI, opencode, sampo smith, a local model), driven by Sampo's own card, not a Claude feature; the file and runner are plain Sampo, read by headless runs too.
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Turns on a Sampo session-start bootstrap in `plugin/lib/sampo/cli.py`/`core.py`: when `.sampo/automations.toml` is missing or stale, a Haiku card drafts it from repo markers, then `lanes.py`/`hooks.py` execute entries automatically and agents receive one line.
- Turns on a declarative profile consumed by existing machinery: `.sampo/automations.toml` is only a config file read by `plugin/lib/sampo/lanes.py`, `plugin/lib/fmguard.py`, and `plugin/lib/sampo/workflowlint.py`, while the orchestrator fills it once but does not own execution.
- Turns on a T-6197 adapter command in `plugin/bin/fm`/`plugin/lib/fmcli.py`: `fm init-automations` writes the profile and registers `fm doctor`-style gate/probe/merge commands, with Sampo merely invoking those commands.
- Turns on a prompt-only `/init` injection: the Haiku card writes a one-line instruction into agent context saying what to run, with no persistent `.sampo/automations.toml` cache or dry-run entries; least likely because it contradicts the cached-file requirement.
Approaches:
- Turns on `load_automations(repo_root)` in new `plugin/lib/sampo/automations.py`: parse `.sampo/automations.toml`, hash every `inputs` path into `.sampo/automations.cache.json`, return only entries whose cache is fresh, and expose a one-line summary to `plugin/lib/sampo/core.py`.
- Turns on `draft_automations(repo_root)` in `plugin/lib/sampo/automations.py`: detect `pyproject.toml`, `package.json`, `Makefile`, `justfile`, `Cargo.toml`, `.sampo/tasks`, `.github/workflows`, and emit entries with `id`, `kind` (`test`, `affected-test-map`, `build-cache`, `lane-setup`, `lane-teard…
- Turns on `bootstrap_automations()` in `plugin/lib/sampo/cli.py` or `plugin/lib/sampo/hooks.py`: on session start, call Haiku via `core.py` to write the template when absent, record failed entries in `.sampo/automations.failures.json`, re-draft only that entry `id`, and fall back to defaults in `plu…
- Turns on `run_automations(entries)` in `plugin/lib/sampo/lanes.py`/`hooks.py`: order entries as pre-session, setup, test, gate, post-session, record status in `.sampo/automations.state.json`, and run `gate` commands through `plugin/lib/fmguard.py` or `plugin/lib/sampo/cli.py` so only required gates…
Failure modes:
- Goes wrong in `load_automations` when `.sampo/automations.cache.json` hashes only the TOML file and misses `inputs` files: every session re-drafts `.sampo/automations.toml`, and the one-line summary in `core.py` changes.
- Goes wrong in `validate_entry` when dry-run exit 0 is enough: `hooks.py` executes mutating `build-cache`, `merge-driver`, or `health-probe` commands from `.sampo/automations.toml`.
- Goes wrong in `bootstrap_automations` when re-draft is not keyed by entry `id`: a failed gate causes `core.py` to rewrite the whole `.sampo/automations.toml` and `.sampo/automations.failures.json` loses per-entry scope.
- Goes wrong in `run_automations` when fallback silently replaces a failed `gate` or `health-probe`: `fm doctor` passes while the required command is absent from `.sampo/automations.state.json`, and the one-line summary hides the failure.
## Dissent
- [ ] rival approach: Turns on `draft_automations(repo_root)` in `plugin/lib/sampo/automations.py`: detect `pyproject.toml`, `package.json`, `Makefile`, `justfile`, `Cargo.toml`, `.sampo/tasks`, `.github/workflows`, and emit entries with `id`, `kind` (`test`, `affected-test-map`, `build-cache`, `lane-setup`, `lane-teard…
