# T-6357 review (sampo:fm-reviewer, one pass, read-only)

## lens: adversary
What I tried: checked the fix-session deny rules (lanepilot fix_rules), the write paths of the exclude and ledger, and the destructive sinks (rm, killpg, unlink) in the diff.
Findings:
- MEDIUM (PLAUSIBLE) lanepilot.py:958 — ledger not in digest; forgery needs a symlink write-through into .git; accepted residual, decided, follow-up T-7260.
- LOW (CONFIRMED, pre-existing) core.py:7408 — writes follow a symlinked info/exclude; follow-up appended to T-7096.
Destructive sinks cleared: lanepilot.py:1416, :1474, :1885; pilotsig.py:260, :263.

## lens: edge
What I tried: unreadable exclude (EISDIR, ELOOP, EACCES), CRLF, missing file, claimed line moved, root-run tests.
Findings:
- LOW (PLAUSIBLE, pre-existing) core.py:7405 — blind append repeats each call on an unreadable exclude; follow-up T-7261.
- nit (CONFIRMED) test_lanepilot_fix.py:812 — unreadable-ledger test skipped under root; FIXED in this lane (read patched, no skip).

## lens: intent
What I tried: compared the exemption rule (claimed lines only) to the criterion.
Result: ok. Only claimed lines are exempt; unclaimed appends and config/hook/attribute changes still trip. Criterion 1 is digest equality, a fair proxy.
