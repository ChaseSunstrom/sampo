# T-5282 review (sampo:fm-reviewer, one pass, intent + adversary)

Verdict: changes needed, then fixed.

- adversary MEDIUM, plugin/tests/test_site_commands.py: SiteCommands was a plain unittest.TestCase, so its planted bad
  commands (sampo bogusverb, sampo code --no-such-flag) logged unknown_word friction votes into the real
  state events.jsonl. FIXED: the class now subclasses SampoTestCase (own FOREMAN_HOME). Re-run: the real log's
  unknown_word count stayed at 18 before and after.
- intent LOW: fnmatch's * crossed "/", so gallery/sub/x.html passed as a gallery kind. FIXED: the kind's folder must
  equal the page's folder exactly; the seeded-fault test now plants gallery/sub/planted.html and expects a finding.
- adversary LOW: only the first command of a line was checked (cd demo && sampo bogus, env X=1 sampo bogus passed).
  FIXED for &&, || and ; separators and env X=1 prefixes; a ./sampo or python3 -m sampo path form is NOT handled (none
  in site/*.py).
- Criteria: met by the code; the reviewer did not run the test. The test was run: 4 tests OK; neighbouring
  test_docexamples, test_site_claims, test_site_shell, test_site: 133 tests OK.
- Noted, not fixed: the file adds a third full site build per run (~1 s); sharing one build (BuiltOnce, helpers.py)
  would cut suite time; cost unmeasured.
