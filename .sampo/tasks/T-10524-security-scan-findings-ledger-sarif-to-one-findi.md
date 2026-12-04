---
id: T-10524
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/secscan.py, plugin/lib/sampo/cli.py, plugin/tests/test_secscan_ledger.py]
depends_on: []
source: discovered
created: 2026-12-03T19:05:09Z
updated: 2026-12-04T01:08:20Z
asked: derived
builder: 2026-12-04T00:45:59Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-124
lane_branch: worktree-wf_6d4234eb-e87-124
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-04T01:01:39Z
plan0_scope: [plugin/lib/sampo/secscan.py, plugin/lib/sampo/cli.py, plugin/tests/test_secscan_ledger.py]
lane_started: 2026-12-04T01:01:57Z
---
# Security scan findings ledger: SARIF to one Finding record, dedupe, baseline, reasoned suppressions (part 1 of T-6956)
## Raw request
> Security scan findings ledger: SARIF to one Finding record, dedupe, baseline, reasoned suppressions (part 1 of T-6956)
## Interpretation
Reading 1 (chosen): the foundation of the T-6956 scanner is a new plugin/lib/sampo/secscan.py holding one Finding record, a SARIF parser that fills CWE ids and a normalized severity, a fingerprint for dedupe, a ledger file under project state, a baseline (new vs existing) and suppressions that require a reason, reachable through a new `sampo scan --ingest FILE.sarif`. Reading 2 (ruled out): extend find._parse_sarif in place, because it returns only (file, line, text) tuples for leads and has no severity, CWE, fingerprint or persistence, and find's output is for ranking, not a ledger.
## Assumptions (confidence)
## Acceptance criteria
- [ ] SARIF from any engine parses into one Finding record (engine, rule id, CWE ids, severity normalized to critical/high/medium/low/info, file:line, message, fingerprint) and re-ingesting the same findings dedupes by fingerprint — verify with `python3 plugin/tests/run.py test_secscan_ledger -k ledger`
- [ ] A baseline marks each finding new or existing, and a suppression with a reason hides one finding while a suppression without a reason is refused — verify with `python3 plugin/tests/run.py test_secscan_ledger -k baseline_suppress`
- [ ] sampo scan --ingest FILE.sarif prints the findings (new or existing, suppressed counted) and exits 0, and a hostile SARIF (bad json, absolute or .. paths, huge file) is a note not a crash — verify with `python3 plugin/tests/run.py test_secscan_ledger -k ingest_cli`
## Non-goals
## Approach (options → choice → why)
Option 1: new secscan.py owning the schema and ledger, importing only find._rel for safe paths. likely outcome: later children (engines, gate, autofix, report) all build on one schema. Option 2: use-what-exists: reuse find._parse_sarif and add fields to its tuples. likely outcome: breaks find's callers and tests, and still has no store. Option 3: do-less: parse and print without a ledger. fails if: the gate, trend and fix rate need history across scans. Option 4: store findings in the Sampo event log. fails if: the ledger needs rewrite for suppressions and baseline, and the event log is append-only and hash chained. Choice 1 (80%): one small module with a plain JSON ledger written atomically via core.write_atomic.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_audit.py, plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6845.
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_secscan_ledger.py with fixture SARIF shaped like semgrep, osv-scanner, gitleaks and gosec output
2. [x] Add plugin/lib/sampo/secscan.py: Finding schema, SARIF parser (CWE from rule tags and properties, severity map from level and security-severity), fingerprint, ledger file under project state, baseline and suppressions
3. [ ] Add the sampo scan verb with --ingest in cli.py (later children add more flags), reusing find._rel for paths; run the tests in the foreground  <- CURRENT
## Resume here
<!-- auto -->
- 2026-12-04T01:06:40Z step 2/3: Add plugin/lib/sampo/secscan.py: Finding schema, SARIF parser (CWE from rule tags and properties, severity map from level and security-severity), fingerprint, ledger file under project state, baseline and suppressions
- git: worktree-wf_6d4234eb-e87-124; 4 uncommitted: docs/map/files-lib-4.md, plugin/lib/fmsecscan.py, plugin/lib/sampo/secscan.py, plugin/tests/test_secscan_ledger.py
- touched since last checkpoint: plugin/tests/test_secscan_ledger.py, plugin/lib/sampo/secscan.py, plugin/lib/fmsecscan.py, docs/map/files-lib-4.md
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_secscan_ledger -k ledger` → ✗ exit 1 · run.py: no test matches test_secscan_ledger with -k ledger [ran] [world c30dcdb9a4] (2026-12-03T19:06:23Z)
- (ac 2) `python3 plugin/tests/run.py test_secscan_ledger -k baseline_suppress` → ✗ exit 1 · run.py: no test matches test_secscan_ledger with -k baseline_suppress [ran] [world c30dcdb9a4] (2026-12-03T19:06:23Z)
- (ac 3) `python3 plugin/tests/run.py test_secscan_ledger -k ingest_cli` → ✗ exit 1 · run.py: no test matches test_secscan_ledger with -k ingest_cli [ran] [world c30dcdb9a4] (2026-12-03T19:06:23Z)
- (ac 1) `python3 plugin/tests/run.py test_secscan_ledger -k ledger` → ✗ exit 1 · run.py: no test matches test_secscan_ledger with -k ledger [ran] [world c30dcdb9a4] (2026-12-04T00:45:28Z)
- (ac 2) `python3 plugin/tests/run.py test_secscan_ledger -k baseline_suppress` → ✗ exit 1 · run.py: no test matches test_secscan_ledger with -k baseline_suppress [ran] [world c30dcdb9a4] (2026-12-04T00:45:28Z)
- (ac 3) `python3 plugin/tests/run.py test_secscan_ledger -k ingest_cli` → ✗ exit 1 · run.py: no test matches test_secscan_ledger with -k ingest_cli [ran] [world c30dcdb9a4] (2026-12-04T00:45:28Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_secscan_ledger -k baseline_suppress` → ✗ exit 1 · Ran 5 tests in 14.0s (1 jobs, 16 at a time; slowest: BaselineSuppress 0s; cpu 6.1 s; waited 6 s of 14 s wall for a slot (41%), 6 s summed over jobs) / FAILED (1 classes: test_secscan_ledger.BaselineSuppress) [ran] [tree ecdc06edd6b4] [world c30dcdb9a4] (2026-12-04T01:08:05Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_secscan_ledger -k baseline_suppress` → exit 0 · Ran 5 tests in 4.0s (1 jobs, 16 at a time; slowest: BaselineSuppress 0s; cpu 1.4 s) / OK [ran] [tree 35693acf2c99] [world c30dcdb9a4] (2026-12-04T01:08:20Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_secscan_ledger -k baseline_suppress` → exit 0 · Ran 5 tests in 4.0s (1 jobs, 16 at a time; slowest: BaselineSuppress 0s; cpu 1.4 s) / OK [ran] [tree 35693acf2c99] [world c30dcdb9a4] (2026-12-04T01:08:20Z)
## Log
- 2026-12-03T19:05:09Z created
- 2026-12-03T19:05:47Z set scope=['plugin/lib/sampo/secscan.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_secscan_ledger.py']
- 2026-12-04T00:45:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10524.builder.md
- 2026-12-04T01:01:39Z focused
- 2026-12-04T01:01:39Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-04T01:01:52Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6956 [FEATURE L, blocked, 3 steps] A Veracode-style security scanner built on open-source engines, with auto-fixes. The…
- T-8232 [FIX M, planned, 2 steps] Sampo task audit --from-review records a lens clean when its findings are bullets like…
- T-6841 [SECURITY M, done, 2 steps] Batch: core._git returns an empty string on fa…; sensitive() string stripping (core.py _… — lesson: A string-literal scanner needs a t…
- decision 2026-11-30: T-6694 (batch T-3891 + T-3898): built the T-3891 obligation ledger core as plugin/lib/sampo/genledger.py (gen-0 atomised into G0 IDs with typed anch…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-12-03): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
