Reviewer (sampo:fm-reviewer, read-only) on T-6594 (console errors in fm shot, T-3759; --full already covered by T-6029).
Verdict: changes needed (2 MEDIUM, 2 LOW). Findings and what was done:
- MEDIUM intent: ConsoleErrors had @skipUnless(tmux); shot needs no tmux, so -k ConsoleErrors could pass with nothing run. FIXED: decorator removed.
- MEDIUM intent/edge: --diff exited 1 on any logged error with no baseline comparison (a permanent third-party error fails every diff gate). FIXED: console errors are a report only; --diff exit unchanged; cli.py help edit reverted.
- LOW adversary: page-logged text reaches tool output unlabelled. FIXED: quoted, labelled "note: console:" with the kind.
- LOW edge: the 50-error cap dropped silently. FIXED: console_more count; terminal line shows the total; test added (55 errors → 50 kept, 5 more).
- Noted, not changed: str(null) renders as "None" in logged args (cosmetic); cross-origin iframe/worker errors not collected (not in scope).
Performance: none; adds Runtime.enable and Log.enable once per session and one drain call per page, not on a hook path.
