**Verdict:** changes needed. The code reading found two acceptance-criterion gaps and several smaller issues. No test was run (no Bash), so all findings are code-reading only.

## lens: intent: changes needed
- MEDIUM — repeats.py:1090-1096; night.py:112 — Plain `sampo repeats` lists families and files nothing. Nightly runs `--all-projects --file`, not `--scripts`, so the second-version or 3-session FEATURE only fires on a manual `repeats --scripts` — fix: file from the plain run, or add `--scripts` to night.py:112, or state in the AC that capture is manual — confidence: high — siblings: none found (grepped `--scripts`, `file_scripts(`)
- MEDIUM — repeats.py:763-774 — AC1 seeded outcomes not met: sync_jarvis.sh→T-3932 and restart_ops.sh→T-3928 are not coded; test_repeats.py:737-746 fakes them with tasks the test creates — fix: code the mapping, or mark the AC not met and assert the real ids — confidence: high — siblings: none found
- LOW — core.py `all_projects` (diff hunk, line unconfirmed) — serves no step in Files vs steps — fix: tie it to step 1 or drop it — confidence: medium — siblings: none

## lens: adversary: changes needed
- LOW — hooks.py:6035 — `os.path.basename(path)` enters the note unsanitised — fix: `c.defang` it — siblings: hooks.py:6032 (`uniq[:3]` fallback)
- Destructive sinks cleared: callcards.py:1165, 1171, 1548 hit only generator keys or cache-dir entries, reached from tests; test cleanups test_repeats.py:131 and :664 are temp paths; :164 depends on state-dir isolation (helpers.py:390-391, 440 suggest it is per test; not confirmed)

## lens: edge: changes needed
- LOW — hooks.py:6028 — `_first_time` marker is consumed before the note is emitted, so a note dropped at the `_notes_within` deadline or by `_said_once` is never re-issued this session — fix: create the marker after emit — confidence: plausible — siblings: none

## lens: operator: changes needed
- LOW — hooks.py:6013 — `from sampo import repeats` runs on every Edit/Write/Bash PreToolUse in a project (each hook is a fresh process), before the cheap extension and prefilter tests; the logged timing covers plain repeats only, not the hook — fix: move the import below the cheap tests, or measure with bench_hooks — siblings: none
- LOW — repeats.py:497-505 — `is_verb` imports sampo.cli and builds the full parser on the first hand-made script in each hook process; unmeasured — fix: cache a static verb set — siblings: none

## lens: maintainer: changes needed
- LOW — repeats.py:7 — docstring says a plain run files FEATUREs; code at 1090-1096 only lists — fix: reword — siblings: none

## Acceptance criteria
- AC1: not met as written. Scan and capture on `--scripts` (repeats.py:792-900, 1049-1051) is met in code; run_land→`lane land --keep` (763-774, test 589) is code-read only; train_after_land/switch_train is not verifiable; sync_jarvis and restart_ops are not met; plain run does not capture.
- AC2: met in code (hooks.py:6005-6039; test 1042-1047 names `lane land`); not run.

## Implicit decisions
- Daily budget 20 (not 3); 30-day window; top 20 families; threshold 2 versions or 3 sessions; sensitive projects skipped; tripwire is advisory and never blocks; `~/` expanded only for the tripwire; a 5 s git timeout counts as tracked (script hidden); GIT_* env dropped and GIT_LITERAL_PATHSPECS=1 set; plain JSON shape unchanged when no family exists.

## Not checked
- Test run; git status; checklists file; triggers.over_budget (triggers.py:258) and eco.capture_once (eco.py:38) bodies; pre-audit "secret-looking value" lines in repeats.py and test_repeats.py (neither confirmed nor dismissed); cli.py and triggers.py hunks; hook timing; threat surfaces beyond `_tracked`.

**Noticed:** the CHANGELOG entry serves no plan step (recurring nit); the decision log's nightly premise is wrong (night.py:112 runs `--file`, not plain repeats).
