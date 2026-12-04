---
id: T-9872
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T03:01:45Z
updated: 2026-12-03T08:18:04Z
asked: derived
inferred_deps: [T-8288]
inferred_why: T-8288: named in its request
---
# SECURITY: control.py _write_pin (and py.py, live.py, lanepilot.py, core.py writers)…
## Raw request
> SECURITY: control.py _write_pin (and py.py, live.py, lanepilot.py, core.py writers) opens a predictable <name>.<pid>.tmp with O_CREAT|O_TRUNC and no O_NOFOLLOW: a same-uid process that plants a link there redirects the write (pin JSON into e.g. ~/.bashrc). Add O_NOFOLLOW as selfgate.py:283 does. Pre-existing; found by T-8288's second audit.
## Interpretation
Reading 1 (chosen): every os.open in plugin/lib/sampo that creates-and-truncates a file (O_CREAT|O_TRUNC) gets O_NOFOLLOW, so a planted link at the predictable tmp name makes the write fail instead of redirecting it: control.py _write_pin:83, py.py _save:167 and heal tmp:250, core.py _spool_turn_waste:5198, lanepilot.py:716, live.py:1275, hooks.py:5131 (same pattern, same class). Reading 2 (ruled out): switch all to O_EXCL with random names. Wider than asked, and selfgate.py:415 and redfirst.py:325 already show the O_NOFOLLOW convention the request names.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A link planted at the pin's tmp name makes _write_pin raise and leaves the link target untouched — verify with `python3 plugin/tests/run.py test_nofollow_writers -k PinTmpLink`
- [ ] No os.open in plugin/lib/sampo combines O_CREAT and O_TRUNC without O_NOFOLLOW — verify with `python3 plugin/tests/run.py test_nofollow_writers -k NoFollowInventory`
- [ ] Existing control and pin behaviour still green — verify with `python3 plugin/tests/run.py test_control`
## Non-goals
## Approach (options → choice → why)
Option 1: add O_NOFOLLOW to each open, plus an AST inventory test that fails on any O_CREAT|O_TRUNC os.open lacking O_NOFOLLOW; likely outcome: closes the class and stops regressions. Option 2: use-what-exists: reuse a shared helper (landlock.py:216 style atomic write) for all; likely outcome: bigger diff across 7 call sites, more behaviour risk. Option 3: do-less: fix only _write_pin; fails if: the other named writers (py, live, lanepilot, core) stay open to the same redirect. Option 4: O_EXCL with unguessable names; fails if: the fixed-name salt/secret files (lanepilot, live, hooks) need to open an existing file, so O_EXCL breaks them. Choice 1 (85%): smallest change matching the request, with a class-wide test.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_nofollow_writers.py: class PinTmpLink (plant a symlink at f'{state}/control/pin.{os.getpid()}.tmp' to a victim file, call control._write_pin, assert it raises OSError and the victim is unchanged) and class NoFollowInventory (ast walk over plugin/lib/sampo/*.py finding os.open calls whose flag expression names O_CREAT and O_TRUNC, fail unless it also names O_NOFOLLOW); run both red  <- CURRENT
2. [ ] Add `| os.O_NOFOLLOW` to the flags at control.py:83, py.py:167 and :250, core.py:5198, lanepilot.py:716, live.py:1275, hooks.py:5131 (use getattr(os, 'O_NOFOLLOW', 0) only if the file already does)
3. [ ] Run test_nofollow_writers and test_control green, then sampo check --affected
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-02T03:01:45Z created
## Follow-ups captured
