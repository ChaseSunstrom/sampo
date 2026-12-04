fm-reviewer T-3330 round 3 (cold review, 5 lenses), verdict: changes needed.
intent: AC command does not name test_fleet_focus (test_claims_remote imports it); Bash writes not gated (logged decision).
adversary: stale-cache window 10 min (brief choice 2, now pinned by test); non-dict cache entry raise (FIXED).
edge: fleet-off release leaves remote claim to lapse at 30 min (accepted); hostname change holds own claim until expiry (accepted).
operator: CHANGELOG from close field at finish (no hand edit); hook cost cache-only.
maintainer: lose_b_claim hid the window (FIXED with a window test); env comment (FIXED).
