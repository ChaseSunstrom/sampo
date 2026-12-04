T-9977 review (sampo:fm-reviewer, intent + adversary + edge), round 1 on c68bc5681f + working tree.
Verdict: changes needed. Verified and handled:
- edge HIGH: folded drops count as closed-not-done for the trunk-red trigger (triggers._status/noisy/settle_routes): CONFIRMED by reading; triggers.py is leased by another session, so the fix is captured as T-10011 (the lane cannot edit it now).
- adversary MEDIUM: the fold could drop a user brief quoting a Trunk red line: FIXED (trunk_red_set requires source trunk-red); test_a_user_brief_quoting_a_trunk_red_line_is_never_folded.
- edge LOW (plausible, promoted): a longer class set whose key starts with an open shorter one was absorbed as its repeat: FIXED (capture_trunk_red files its own FIX); test_a_set_that_extends_an_open_shorter_one_files_its_own_fix.
- nit: trunk_red_key docstring said the key is never cut (each name fits 100 chars): FIXED.
Decided, not changed: 29 cut-line ("N left out") open captures stay open (full set cannot be proved equal); privacy ratchet cap stays 240 with 10 REVIEWED_PLACED sites (the 250 in the comment is the measured number, by design).
Not changed, pre-existing: capture_once's key match ignores the source (a user brief quoting the key line absorbs a repeat); the fold is now source-limited.
Not run: the fm-reviewer did not run tests; the postmerge class PmShapeFirst (4 tests) fails on the untouched HEAD too (captured as T-10007).
