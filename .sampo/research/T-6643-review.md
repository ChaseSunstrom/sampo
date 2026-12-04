**Verdict:** approve with nits. The one-line change is correct, but don't close the batch until the other five acceptance commands have been run on this head.

## lens: intent
- MEDIUM — plugin/tests/test_bench_tbench.py:125, plugin/tests/test_recover.py:48, plugin/tests/test_run_cache.py:595, plugin/tests/test_speed_promises.py:243, plugin/tests/test_exam.py:1816 — five of six ACs have no hunk in this diff; only the test_private_terms fix is here — run their commands on this head; if red, fix them here; if green only on trunk, record that rather than credit this diff — medium — siblings: none found (grepped the five class names)

**Acceptance criteria**
- test_private_terms Unreadable: met by reading, not run. On base, test_a_new_reader_of_the_list_must_be_classified (test_private_terms.py:426-428) fails: custompanels.py:194 and :556 call `c.redact_local`, and the file is absent from STRICT|LENIENT. With the hunk, all 28 lib files that touch the list are classified.
- test_bench_tbench, test_recover, test_run_cache, test_speed_promises, test_exam: not verifiable from the code; no hunk touches them.
- Pre-audit "no step names test_private_terms.py": dismissed, the hunk serves the Unreadable AC.

## lens: adversary: ok
Destructive sinks, cleared:
- profile.py:306 `os.remove(path())`: path() is join(state_dir()/profile, "profile.md") (profile.py:47-52), and state_dir is absolute (core.py:641-642). A None or Mock raises TypeError in os.path.join before any removal; only FileNotFoundError is swallowed. Tests use a temp FOREMAN_HOME (helpers.py:440, 684).
- rune.py:1382 `os.remove(path)`: requires rel == gen-0.md or a SHAPE match ending in .md (rune.py:18-20, 1380), isfile, and realpath equal to the in-dir path (rune.py:1381), which refuses symlinks. "..", absolute, empty and stub targets cannot match. The check-then-remove race needs a writer in the export dir; not a finding.
- No finding in the hunk: it adds a string to a set, so it only tightens classification and changes no runtime code.

## Implicit decisions
- custompanels.py is classed strict (refuses on an unreadable list), not lenient.
- The fix reclassifies the test; custompanels.py's refusal is unchanged.

## Not checked
- No tests were run (read-only); the five other ACs are unverified.
- Test-file removals at test_private_terms.py:136-396 were checked only for the temp-home isolation.

**Noticed:**
- custompanels.py:231 puts the matched private value (`hit[:40]`) into a ValueError the CLI prints. Check that against the never-print rule (test_private_terms.py:25). Separate task.
