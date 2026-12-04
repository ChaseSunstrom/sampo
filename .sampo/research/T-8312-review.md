Verdict: changes needed (round 1, before fixes). Findings and their fixes:
- intent MEDIUM place.py: uncleared model answer at or below the rule's 0.7 dropped by decide's take(). FIXED: rule rides only the no-backend call; backend calls use rule=None; test_the_real_decide asserts the model is kept.
- intent MEDIUM bench_swe.py: allowlist dropped .tsx/.jsx/Makefile silently. FIXED: denylist NOT_SOURCE; test adds web/app.tsx and pkg/build/gen.py.
- intent LOW CHANGELOG bullets: work-log wording, false uncleared claim. FIXED: user-effect wording.
- edge LOW place.py: a non-ModelError from a later backend discarded an earlier answer. FIXED: per-call try/continue; one backend's failure keeps earlier answers; the rule's answer never replaces a model answer.
- edge LEAD bench_swe.py SCRATCH matched build/ dist/ tmp/ at any depth. FIXED: anchored at repo root.
- maintainer MEDIUM test_place.py: Stub hid the drop. FIXED: real-decide assertion added.
- operator LOW: one extra run and one checkout per instance. ACCEPTED: recorded in the scope log and CHANGELOG cost note; no tokens.
- adversary: ok (model file names pass through shlex.quote in the container).
