Review of T-8475 (sampo:fm-reviewer, intent / adversary / edge / performance), as returned before fixes.

intent
- MEDIUM split() drops budget when all units are small (0.25 core each). Decided: kept; the PCT is a ceiling, the 0.25-core small-unit rule is recorded as a decision.
- MEDIUM steer mentions sched_setaffinity pinning; diff only sets CPUWeight=idle. Decided: pinning not in step 1 of the brief; captured.

adversary
- HIGH when off during app_tick overwritten by the tick's stale save. FIXED: tick re-reads override before saving, lifts its caps, keeps unlimited. Test: test_when_off_during_a_tick_is_not_undone_by_that_tick.
- MEDIUM blank name " " gives match "" that matches every process. FIXED: refused. Test: test_a_blank_app_name_is_refused_not_saved.
- MEDIUM argv[:6] substring match marks any process containing foreman/sampo (e.g. vim on a foreman path) as Sampo's. NOT FIXED: captured as a follow-up.

edge
- MEDIUM watcher unit lacks FOREMAN_STATE/FOREMAN_HOME, so a rule saved under a custom state folder is never read. FIXED: unit carries Environment=. Test: test_the_watcher_unit_keeps_the_state_folder_it_was_installed_with.
- LOW ExecStart unquoted (paths with spaces or %). NOT FIXED: captured.

performance
- MEDIUM watcher scans /proc every 4 s forever and fsyncs cpu.json every tick. FIXED: with no rules and nothing applied the tick returns before any scan or write; a save happens only when state changed. Test: test_with_no_rules_the_watcher_does_not_scan_or_write. Remaining fsync cost per write_atomic is a core.py matter: captured.

Verify after fixes: python3 plugin/tests/run.py test_cpu → Ran 91 tests, OK.
