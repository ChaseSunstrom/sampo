---
id: T-10525
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/secscan.py, plugin/lib/sampo/cli.py, plugin/tests/test_secscan_engines.py]
depends_on: [T-10524]
source: discovered
created: 2026-12-03T19:05:19Z
updated: 2026-12-03T19:05:47Z
asked: derived
---
# Security scan engine registry: pinned optional engines run on a trusted tree, changed-files and nightly modes (part 2 of T-6956)
## Raw request
> Security scan engine registry: pinned optional engines run on a trusted tree, changed-files and nightly modes (part 2 of T-6956)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] The registry lists opengrep/semgrep, osv-scanner, gitleaks, trivy, bandit, gosec and brakeman as pinned and optional; a missing engine is one note, never a failure — verify with `python3 plugin/tests/run.py test_secscan_engines -k registry`
- [ ] Engines run only on a trusted tree or in the sandbox with Sampo's minimal env (reusing find._run_tool, _tool_env, prove.trusted), and an untrusted tree runs none — verify with `python3 plugin/tests/run.py test_secscan_engines -k trust`
- [ ] sampo scan --changed limits a run to changed files and sampo scan --full runs the whole tree, both feeding the ledger, proven with a fake engine script that emits SARIF — verify with `python3 plugin/tests/run.py test_secscan_engines -k modes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_secscan_engines.py using a fake engine script on PATH  <- CURRENT
2. [ ] Add the engine registry rows and runner to secscan.py reusing find's runner and trust gate; ingest each engine's SARIF into the ledger
3. [ ] Add --changed and --full to sampo scan and a nightly entry; run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:05:19Z created
- 2026-12-03T19:05:47Z set depends_on=['T-10524']
## Follow-ups captured
