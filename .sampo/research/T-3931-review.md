**Verdict:** changes needed. The chains are mostly a per-cause template, "built" has no threshold of its own, and remote text is not fully treated as data.

## lens: intent

- HIGH — plugin/lib/sampo/selfaware.py:264-267,336-348 — Only the first chain link is built from the miss's evidence. Links 2 to 4 are constants per cause: `WHY_NOT[cause]`, `ROOT_OF[cause]`, and a catcher looked up from the regex class (`CATCHER_OF[cls]`). For example, every "known" miss ends "it ranked below the session's current work… root: wrong-way default", whatever the ask. The ROOT_OF mapping is one-to-one with cause (line 249), so "clustering by root" only relabels the cause counts, and 4 roots is the ceiling for local misses. `valid_chain` (285-291) checks only length, a matching last link, and that the root is not a surface class. A template passes it, and the test asserts only `len >= 3`. This is the "surface why" the user rejected. Fix: derive links 2 and 3 from the evidence (which brief or event, its age, what its rank or status was, which hook saw the event but did not read it). Derive the root from a discriminator such as "ask held by an open capture" versus "closed or dropped". Have the test assert that two different misses in the same cause class get different chains. — confidence high.
- MEDIUM — selfaware.py:320-333 — The `_match` thresholds are loose: 2 shared words for asks of 4 words or fewer, and shared 5-letter stems. Every event in the last 44 days is a "signal" candidate, so "signal" and "known" likely absorb most asks. "built" and "blind-spot" are then reached rarely, and "nobody in the user's seat" almost never. No test shows a miss that should be blind-spot against a populated project. Fix: report the match score, require a minimum, and test a negative case. — confidence medium (not run on real data).
- MEDIUM — selfaware.py:327-330 — On question 2: yes, "built" has no threshold. It takes `hit[0]` from `which.rank` for skills, commands or playbooks with no score floor, and the playbook shelf alone is hundreds of docs. `rank` only demands that half the ask's words are covered, so short or generic asks ("improve performance", "measure models") hit some playbook. A hit is labelled "already covers it" and root "lesson without tripwire". The test replaces `which.rank` with a stub (test_misses_why.py:33), so the real ranker never runs. Fix: use only `commands` and `skills`, require the matched words to include the ask's head noun or a score floor, and add a test with the real ranker where an unrelated ask must not be "built". — confidence medium-high.

## lens: adversary

- MEDIUM — selfaware.py:367-374 — Remote values are cut only if they are strings. `valid_chain` and the code after it hash `x["root"]`, `x["catcher"]` and `x["cause"]`. A remote answering `{"records":[{"chain":["a","b","root: ['x y z']"],"root":["x y z"],"catcher":["verb:next"],"cause":"signal"}]}` raises `TypeError: unhashable` at `r.get("catcher") in have`. A list `root` fails the same way at line 395 (`roots[r["root"]]`), and a list `cause` at `in ROOT_OF` (line 373). The exception is outside the `try` at line 359, so the whole `misses --why` run crashes. Fix: in `_remote`, require `isinstance(v, str)` for text, cls, ts, cause, evidence, catcher, root and detector, and drop the row otherwise. — confidence high.
- MEDIUM — selfaware.py:406-410,370 — Remote `text` and `detector` flow into a captured FEATURE brief that a later session acts on, without `c.defang` (core.py:6227). They pass `plain`, so newlines are stripped, but the instruction-like text is not marked as data. Fix: recompute `detector` locally from `DETECTOR[cause]` and wrap `text` in `c.defang`. — confidence high.
- MEDIUM — selfaware.py:373,404-411 — A remote root is accepted if it has 3 or more words (`valid_chain`). It is not tied to the remote's cause, so a remote can mint up to 200 distinct roots per run. Each root would be captured locally, and there is no cap. Fix: for remote rows require `root == ROOT_OF[cause]`, or cap captures per run (for example 4) and ignore roots outside `ROOTS`. — confidence high.

## lens: edge

- MEDIUM — selfaware.py:410 with eco.py:43 — This answers question 3. The idempotence key `why-root: {root}` is matched as a line prefix (`re.escape(key)` with no end anchor, eco.py:43). A brief captured for root "missing feedback loop extended" blocks the seeded "missing feedback loop". Locally the cap is at most 4 captures, and a closed or archived one is not re-filed (include_archive is on), so a local flood is unlikely. The prefix collision and the remote-root issue above are the real exposure. Fix: end the key with a newline or `$`, or include a delimiter, e.g. `why-root: {root} ::`. — confidence high.
- MEDIUM — selfaware.py:410-411 with eco.py:47-58 — When the `discovered` trigger has a user budget, burst window or mute, `capture_once` joins the firing into an unrelated open capture and returns that brief. `detectors[root]` then names a task that is not the detector. Fix: pass a dedicated `trigger="why-root"`, or check that the returned brief holds the key. — confidence medium.

## lens: operator

- MEDIUM — selfaware.py:302-317,323-326 — Cost is unmeasured. Each of up to 30 asks scans every brief including the archive, plus 200 research files, plus every event in the last 44 days. Each row costs two `which.words` stemming calls. At about 50k events that is roughly 30 × 50k × 2 tokenizations, likely tens of seconds. Also, `which.rank` reloads all skills, playbooks and commands per ask (line 328). Fix: precompute each row's word set once in `_corpus`, and call `rank` with a shared `found`. — confidence medium (not benchmarked).

## lens: maintainer

- LOW — plugin/tests/test_misses_why.py:83-97 — The test does not cover the idempotence prefix collision or a malformed remote record (a list in a field). The remote test uses one well-formed record. Fix: add a case for each.

## Acceptance criteria
- Cause classes with evidence and detector: partly met. The shape exists but the cause is chosen by loose matching and "built" has no floor.
- Captured fix per cause, trend visible: met for local. The returned task can be an unrelated brief under a budget or mute.
- Remote project: met on the happy path, with the type and injection gaps above.
- Seven asks detected: met (`test_all_seven_asks_are_detected`).
- Chain of 3 or more links ending at a structural root: not met in the sense the user asked for. The links are templated, and the check validates shape only.

## Implicit decisions
- The last 30 misses are analysed per run, and remote rows are capped at 200.
- Evidence is taken from the first matching row, with briefs before events before skills.
- The shared `discovered` trigger is used for captures.
- Undated research counts as held before any ask.

## Not checked
MASTER.md and docs map edits, the full cli.py diff, and live ranker behaviour on the real shelf (nothing was run).

Noticed: none
