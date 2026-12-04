# T-5758 review round 2 (sampo:fm-reviewer, intent + adversary + edge), verbatim summary

Verdict: changes needed (AC1 and AC2 hold; AC3 file-clear half not verified by the named check; embed path skips no shared mark).

## intent
- MEDIUM test_moons_scale.py complete() stub raised ModelError("timed out") with transient False, so the shared file is never written and the file-clear assert passes vacuously. Fix: transient=True and assert the file existed at the wait.
- MEDIUM moonscale.py _embedder: _usable had no _is_down check, so a dead embedding server is re-probed per process. Fix: _is_down before _usable at both sites.
- LOW plan gap: smallcards.py retry-clear not named in the plan (a note in the brief suffices).
- LOW no before/after numbers.

## adversary
- MEDIUM models.py: a read timeout raises transient=True, moonscale._ask shares the mark, so a slow live model is skipped by every process for 600 s. Suggested: share only connect-phase failures.
- No destructive sinks found.

## edge
- MEDIUM _up returns False on HTTPError too, so a live server answering 401/503 to /models is shared for 600 s, contradicting the logged decision. Fix: pass shared=transient from _usable.
- LOW lanes.py:8222 calls _usable, which now marks shared for 600 s; state it or use a non-marking probe.
