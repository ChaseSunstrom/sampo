**Verdict: changes needed.** The Destructive-sink lines are cleared, but the context-tax budget was raised against AC3, and several hunks serve no step in the brief. I worked from notes taken before compaction plus the git history, and did not re-run any test.

## lens: intent
- HIGH — plugin/tests/test_context_tax.py:12-17 — SessionStart BUDGET raised from 1200 to 1450; AC3 says at most 1200 (1506 today). The test now passes at a bound the brief rejects. — Restore 1200 and show the startup and compaction totals (the log says 1187 bytes for startup) under it. — confidence: high — siblings: none found (grepped BUDGET)
- MEDIUM — plugin/lib/sampo/lanes.py:9446 — FOREMAN_CPU_GATE added to the child env strip; no step serves it (only test_run_orphan.py:42 mentions it). — Drop it, or move it to its own task with a test. — confidence: high — siblings: none found (grepped FOREMAN_CPU_GATE)
- MEDIUM — plugin/lib/sampo/cli.py:14479; plugin/lib/sampo/lanepilot.py:2992; plugin/tests/test_parallel.py:284-291; plugin/tests/test_push_scope.py:9-10 — hunks outside the five classes (OutcomeError usage suppression, merge stand-in, import reorder). — Split into their own task or revert. — confidence: high — siblings: none found
- MEDIUM — plugin/tests/test_guard.py:1918-1921 — BASH_ENV expectation "system" to "pipe-shell", citing 046b6b0f55, which I could not find in the logs I searched. — Confirm the commit and the rule-table row; if the category is a rule change, say so in the commit. — confidence: medium — siblings: none found
- LOW — plugin/lib/sampo/hooks.py ~1313 — model-facing Resume text reworded; not in the brief. — Revert the wording or log why. — confidence: medium — siblings: none found

Dismissed as weakening: test_guard.py:3303-3306 ("system" to "plugin") has a matching rationale in the T-6869 commit log; test_serve.py:678 (2 to 1) matches the one-fill-call rule that T-8474 and T-8848 land on trunk.

## lens: adversary
ok. No findings above LOW. Destructive sinks cleared, all ten:
- custompanels.py:359: `killsafe.killpg(p.pid)` on a Popen pid; killsafe.py:98-104 refuses pids ≤1 and pids it did not start, and core.py:2094-2102 falls back to proc.kill(). A Mock pid is refused, not sent as 1.
- lanepilot.py:2180 `_retry` and :2217 `_unstamp`: tid regex, islink refused, dirname check.
- lanepilot.py:2865/2870/2887 via pilotsig to core.kill_group.
- louhi.py:3152, 3389: fresh mkdtemp.
- migrate.py:411: guarded by `if self.sock`.
- models.py:1431, 1447: core.kill_group.

## lens: edge
ok, not run in full. No verified findings.

## lens: operator
- MEDIUM — plugin/lib/fmguard.py:39, :5273, :5276, :5375; ~5463 — the `lazy` wraps are unmeasured, and the isdir reorder is the only claimed latency fix; no before/after numbers. — Run test_guard_latency before and after and record both. — confidence: high — siblings: none found
- LOW — plugin/lib/sampo/hooks.py ~1313 — SessionStart grows about 250 bytes per start and per compaction at BUDGET 1450; at 50 starts a day that is roughly 3k tokens a day. — Hold to 1200 (see intent). — confidence: medium — siblings: none found

## lens: maintainer
ok, no verified findings. Install/uninstall round-trip not checked.

## Acceptance criteria
- PluginChanges: not verifiable (not run); expectation now "plugin", matching the T-6869 rationale.
- DataPythonAfter: not verifiable (not run); the citation is unverified.
- ContextTax: not met (BUDGET 1450 in test).
- TheShape: met by reading (custompanels.py:359 uses killsafe; import at :33); not run.
- BatchSteers: not verifiable.
- PlanGate: met by reading (test_serve.py:678); not run.
- Latency: not met; no measurement.
- Whole modules green: not verifiable.

## Implicit decisions
- Latency fixed by reordering the isdir check (fmguard.py ~5463), not by the lazy wraps.
- Compaction start drops the Cards and routines lines; startup keeps them (hooks.py ~1313).
- Guard test expectations follow the code, not the reverse.
- FOREMAN_CPU_GATE stripped from child env (lanes.py:9446).
- OutcomeError suppresses the usage line (cli.py:14479).
- Card purpose cut at 57 characters plus "..." (callcards.py `_brief`).

## Not checked
No tests run (no Bash). Edge and operator lenses not run in full; install/uninstall not checked. The 14 pre-audit lines were not confirmed one by one. The builder's lens pass is missing, so this is a gap. Past findings not compared. Threat model applied to the kill and path sinks only.

**Noticed:**
- T-8474 and T-8848 already land the one-fill-call PlanGate fix on trunk; check for overlap at land time.
- About 60 open duplicate trunk-red tasks name the same classes; close them against T-8773 once it lands.
