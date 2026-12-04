# T-7853 review (sampo:fm-reviewer, intent + adversary)

Verdict: changes needed (one MEDIUM, now fixed with a test).

intent: MEDIUM, plugin/lib/sampo/shadow.py run(): the home mkdtemp sat outside the BaseException guard, so a non-OSError there left the throwaway folder. FIXED: the home step moved inside the guard; test_a_non_os_error_while_the_temp_home_is_made_drops_the_tree (red before, green after).
intent: AC1 (non-OSError drops home and worktree) met for Popen, env and home steps after the fix. AC2 (no shadow-home-* left) verified by running the module: 15 before, 15 after.

adversary: ok. Destructive sinks checked (rmtree targets are folders mkdtemp made; _kill_group refuses non-int or pid <= 1). No Mock pid reaches a kill.

Noticed, not in this change: shadow.py ~170 dict(e.get("data") or {}) crashes on a malformed row (T-7026 nit, still open); _drop's rmtree of dirname(wt) is safe only because throwaway is the sole source; a failed git worktree add leaves a registration that git worktree prune clears.
Fixed in review: two tests read tempfile.mkdtemp after setUp patched it; they now use _REAL_MKDTEMP captured at module import.
