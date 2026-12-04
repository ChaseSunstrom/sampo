**Verdict:** approve with nits. No HIGH or CRITICAL findings. Two MEDIUM findings concern the kept-arm record and are worth fixing before relying on it. I verified everything by reading the code. I had no command tool, so no test was run.

## lens: intent
- MEDIUM — plugin/lib/sampo/louhi.py:5029-5058 (`think_arm_pick`, `keep_think_arm`) — Any pair of runs with equal fixable counts overwrites the kept record. There is no minimum sample and no comparison with the existing record. A small `--limit` pair that ties or comes out fewer overwrites a larger "native" record with "off". The grade text does not say that native was replaced. — Store `fixable` in the record. Do not let a smaller sample replace a larger native record. Name the replaced record in the grade text. — high
- MEDIUM-LOW — plugin/lib/sampo/louhi.py:4716 with 5029 — Old no-`--reason` lines (native) and new no-`--reason` lines (off) carry no stamp, so neither is paired. A "default vs native" run gives no pair and a silent grade. — Stamp the effective arm in `_run_agent`, or print why no pair formed. — medium
- LOW-MEDIUM — plugin/lib/sampo/louhi.py:5036-5044 — The pick ignores the planner, small and request stamps. Arms that differ in more than thinking can be paired. — Require equal stamps. — medium

## lens: edge
- LOW — plugin/lib/sampo/smith.py `_think_update`/`_think_read` — The write is atomic (`write_atomic`), so the file cannot be torn. There is no lock, so updates can be lost. Any OSError on read returns `{}`, and the next write then wipes every model's record, including `arm`. — Use `core.lock`. Refuse to write after a read failure other than a missing file. — high
- LOW — plugin/lib/sampo/smith.py `_think_size`/`think_kept` — Old-shape entries have no timestamp and never lapse. Applied entries start with thinking off, so `think_forget` never fires and they are permanent. This does not match criterion 3 for those entries. — Use the file mtime as the age. — medium
- LOW — plugin/lib/sampo/louhi.py:4713 vs smith.py:866 — The name matches only for profile names of 60 characters or fewer that `c.plain` leaves unchanged. A longer name never reads its arm, with no warning. — Key by an exact name, or refuse to write a truncated one. — medium

## lens: operator
- LOW — CHANGELOG.md:16 — There is no T-4297 entry, although the default start for local profiles has changed. — Add one line. — high

## lens: maintainer
Clean. The `test_code_retry.py` stand-in `Run` hides nothing: every real caller uses `smith.Run`, which has `reason`.

## lens: adversary
Clean. I found no path where a local profile still starts with thinking on by accident:
- Every code model call goes through `complete_retrying`.
- Cloud and CLI profiles, explicit `--reason` arms and a caller's `think` or `think_budget` keep their behaviour.
- The note is printed once per run, guarded by `think_noted`.
- No test writes the real state dir.

## Acceptance criteria
1. Met by reading. `think_start` returns thinking off for local profiles with no `--reason`. `DefaultOff` tests cover it.
2. Met by reading. `grade` writes the record on an equal-fixable pair with both counts. A tie keeps off. See the MEDIUM finding on overwrites.
3. Mostly met. Lapse after 14 days and removal after a thought-and-answered call work. Old-shape files are read but never lapse.
4. Not verifiable here, because I could not run the suites.

## Implicit decisions
- Pairing is by raw fixed count, with no significance test.
- The kept record is keyed by profile name, not model id.
- Equal fixable and split are the only comparability checks.
- Old-shape entries apply indefinitely.
- The exam writes a record for any profile, including cloud ones.

## Not checked
- Test suites (not run).
- Docs and map files.
- The `_smith_findings` call, which predates this change.

**Noticed:** plugin/lib/sampo/louhi.py:4211 `_smith_findings` still calls `smodels.complete` at 1024 tokens with thinking on. It bypasses `think_start`.
