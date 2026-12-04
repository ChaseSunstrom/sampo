# T-5001 review, round 1 (fm-reviewer, on 11f979cdc + audit fixes)

Verdict: changes needed. One MEDIUM adversary finding.

- intent: nothing found; every acceptance criterion met by reading (not executed).
- adversary: MEDIUM. `fm board panel add x --kind tanks --title t --user --cmd 'date'` was allowed; the
  user-scope command then runs on every cadence while the Board is open. Fixed: the guard now refuses a
  board panel add stored with --user --cmd (commits 67b5b13e8, 2e8b761e2, fac0693e3; tests in test_guard.py).
  Destructive sinks cleared: killpg targets a real Popen child (pgid == pid); Popen errors raise before the try.
- edge: nothing found in the paths read.
- operator: LOW. DEFAULT_CADENCE floor 5 s with MAX_PANELS 64: up to ~13 command spawns per second while the
  Board is open. Plausible, not measured. Captured as a follow-up.
- maintainer: LOW. (a) plugin/lib/fmcustompanels.py is a shim with no importer: dismissed, it is the
  documented two-release old import path (T-2742, rename convention). (b) fetch(force=False) has no production
  caller: captured as a follow-up.

Follow-ups captured for T-5001 (folded into its follow list): _file_data intermediate-symlink walk (LOW),
_edit lock-None unlocked RMW (LOW).
