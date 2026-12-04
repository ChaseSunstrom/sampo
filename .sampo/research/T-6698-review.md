T-6698 review (sampo:fm-reviewer, one pass on audits/T-6698.review.md). Verdict: changes needed (intent items).

intent: MEDIUM smith.py retry note says "trying again with thinking off" even when the caller sent think=False -> fixed (own wording). MEDIUM retry journal lacks model -> fixed (model= added). LOW tests lacked asserts for both -> fixed.
adversary: LOW run.py marker check misses temp-dir fallbacks (core.py ~558, fastbuild.py ~267) -> captured. LOW os._exit (run.py ~3351) skips the check -> captured. Destructive sinks cleared: kill_group takes an int Popen pid.
edge: LOW a live Sampo session writing its marker during a test run fails the run -> accepted (markers are written only when the state folder is unwritable); noted.
operator: LOW retry applies to every profile, a paid think-off all-reasoning reply costs one extra call at full max_tokens -> kept: the retry already applied to every profile before this change for calls not sent with think=False; bounded to one call.
maintainer: LOW test_core.py FOREMAN_STATE_FALLBACK "" is a dead setting (core checks only "0") -> fixed (removed).
