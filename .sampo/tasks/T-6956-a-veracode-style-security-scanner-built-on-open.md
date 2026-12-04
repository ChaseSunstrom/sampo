---
id: T-6956
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-10524, T-10525, T-10526, T-10527, T-10528]
source: user
created: 2026-11-26T21:18:16Z
updated: 2026-12-04T00:57:39Z
asked: verbatim
---
# A Veracode-style security scanner built on open-source engines, with auto-fixes. The…
## Raw request
> A Veracode-style security scanner built on open-source engines, with auto-fixes. The user, 2026-11-26: 'something like veracode, an open source version, we can auto fixes for and stuff'. Exists: sampo find's built-in finders (secrets, deps, sql) and its tool rung of 3 analyzers (ruff, go-vet, gosec; a SARIF parser) behind the trust gate; none of those tools are installed here. Build: (1) engines, each pinned and optional: Opengrep/Semgrep CE rules for SAST (OWASP Top 10, CWE ids, many languages), OSV-Scanner for known-vulnerable dependencies with fixed versions, Gitleaks for secrets, Trivy for IaC and containers, Bandit/gosec/Brakeman per stack; (2) all SARIF into one findings ledger: severity, CWE, file:line, dedupe, a baseline (new vs existing), suppressions with a reason; (3) an autofix ladder: deterministic fixes first (rule fix: patches, OSV fixed-version bumps) applied in a lane and proven by tests plus a rescan; the rest become SECURITY tasks that builders fix test-first, with a rescan proving each gone; (4) a policy gate: no ship with a new HIGH or CRITICAL; (5) a report page: findings by severity, trend, fix rate. Any repo and language, CC plugin and headless both. Tools run only on a trusted tree or in the sandbox (they read repo config); offline rules, no vendor login, no code sent out. Cheap: changed files at lane check, a full scan nightly.
## Interpretation
Reading 1 (chosen): T-6956 is the umbrella for the whole open-source Veracode-style scanner, split into five M children (T-10524 ledger, T-10525 engines, T-10526 gate, T-10527 autofix, T-10528 report) that each land on their own and close this task when all are green. Reading 2 (ruled out): one L task built in the main thread, because the lane brief refuses L tasks for builders and the five parts share only the Finding schema in T-10524.
## Assumptions (confidence)
## Acceptance criteria
- [ ] The ledger child passes its tests — verify with `python3 plugin/tests/run.py test_secscan_ledger`
- [ ] The engine registry child passes its tests — verify with `python3 plugin/tests/run.py test_secscan_engines`
- [ ] The policy gate child passes its tests — verify with `python3 plugin/tests/run.py test_secscan_gate`
- [ ] The autofix child passes its tests — verify with `python3 plugin/tests/run.py test_secscan_autofix`
- [ ] The report child passes its tests — verify with `python3 plugin/tests/run.py test_secscan_report`
## Non-goals
## Approach (options → choice → why)
Option 1: five dependent M children, ledger first. likely outcome: each lands alone with its own fixture tests. Option 2: use-what-exists: extend find's tool rung only. likely outcome: no ledger, baseline, autofix, gate or report. Option 3: do-less: ledger and gate only. fails if: auto fixes are wanted, which the request names. Option 4: sampo big plan. fails if: big plan is for XL and above and refuses an L task. Choice 1 (85%): children give builders a small, testable slice each.
## Risks and rollback
Risks: an engine reads repo config, so it runs only on a trusted tree or in the sandbox with minimal env; autofix runs only in a lane copy and is proven by tests plus a rescan; the ship gate counts only new HIGH or CRITICAL against a baseline and honors reasoned suppressions. Rollback: the verb and module are additive; remove the ship-gate call to stop blocking, delete secscan.py to remove the rest.
## Execution prompt
## Steps
1. [ ] Land T-10524, the ledger and sampo scan --ingest  <- CURRENT
2. [ ] Land T-10525 engines, T-10526 gate and T-10528 report once the ledger is on trunk
3. [ ] Land T-10527 autofix after the engines, then confirm all five test modules pass and close this task
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T21:18:16Z created
- 2026-12-03T19:04:49Z set scope=['plugin/lib/sampo/secscan.py', 'plugin/lib/sampo/find.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_secscan.py']
- 2026-12-03T19:06:26Z set depends_on=['T-10524', 'T-10525', 'T-10526', 'T-10527', 'T-10528'], scope=[]
- 2026-12-04T00:57:39Z blocked: split into M children T-10524..T-10528; T-10524 is building in the user wave; the parent closes when its children land
## Follow-ups captured
