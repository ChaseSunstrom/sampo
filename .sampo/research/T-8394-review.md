T-8394 review (sampo:fm-reviewer, first pass, cold read of the diff; lanes have no shell so tests were not run by the reviewer).

Verdict on the first pass: changes needed.
- intent MEDIUM: literal future dates in test_foresight_dates.py; fixed: dates and replacements now read from models.RETIRING.
- intent MEDIUM: tests only covered the explicit today= path; fixed: each row also checks the $FOREMAN_TODAY default path.
- intent MEDIUM: criteria use `python3 -m unittest plugin.tests.X`, which cannot import here (no __init__.py, helpers is top-level); evidence recorded with the working form `cd plugin/tests && python3 -m unittest <mod> -k <id>`.
- intent LOW: import order in test_doctor.py; fixed.
- adversary: ok. No destructive sink in the diff (test-only). Pre-existing, out of scope: py.py:250 os.open(O_TRUNC) follows a symlink at <file>.heal.tmp; doctor.py:2269 open(probe, "a") same class. Not fixed here.

Second pass after the fixes: test_foresight_dates 5/5 OK; test_doctor OK; test_retired_models OK; test_breakage_probe OK; test_ahead OK (plugin/tests/run.py).
